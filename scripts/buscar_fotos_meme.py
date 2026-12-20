#!/usr/bin/env python3
"""Busca fotos candidatas para memes; não baixa, aprova nem publica imagens.

Uso: python3 scripts/buscar_fotos_meme.py "cachorro dormindo na rede"
     python3 scripts/buscar_fotos_meme.py "placa escrita errada" --variante "erro de pintura asfalto" --json

Implementação original baseada na API pública do projeto WordPress/Openverse:
https://github.com/WordPress/openverse
https://api.openverse.org/v1/

O Google Imagens continua sendo o ponto de partida visual. O script gera o link
de busca no Google, sem raspar a página, e faz a busca automática via Openverse.
Não envia fotos, credenciais ou dados de conta; só as palavras da consulta.
"""
import argparse
import json
import re
import sys
import unicodedata
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ENDPOINT = "https://api.openverse.org/v1/images/"
LICENSES = {"by", "by-sa", "cc0", "pdm"}
MAX_BODY = 512_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def clean(value, limit=200):
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())[:limit]


def tokens(value):
    value = unicodedata.normalize("NFKD", value.casefold())
    return set(re.findall(r"[a-z0-9]{3,}", "".join(
        c for c in value if not unicodedata.combining(c)
    ))) - {"como", "uma", "com", "para", "foto", "meme", "nas", "dos", "the"}


def google_link(query):
    return "https://www.google.com/search?" + urlencode({
        "udm": "2", "hl": "pt-BR", "q": query,
    })


def fetch_openverse(query, timeout):
    url = ENDPOINT + "?" + urlencode({
        "q": query, "license": ",".join(sorted(LICENSES)),
        "category": "photograph", "source": "flickr", "page_size": 20,
        "mature": "false",
    })
    request = Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "Coelhonetando-BuscaEditorial/1.0",
    })
    with build_opener(NoRedirect()).open(request, timeout=timeout) as response:
        raw = response.read(MAX_BODY + 1)
    if len(raw) > MAX_BODY:
        raise ValueError("resposta acima do limite")
    obj = json.loads(raw)
    if not isinstance(obj, dict) or not isinstance(obj.get("results"), list):
        raise ValueError("resposta inesperada")
    return obj["results"]


def canonical_flickr(value):
    # Só páginas de foto em perfis de autoria. Sem banco de imagens,
    # redirects, URLs de download, páginas de pesquisa ou credenciais.
    if not isinstance(value, str) or any(c.isspace() for c in value):
        return None
    try:
        url = urlsplit(value)
    except ValueError:
        return None
    if url.scheme != "https" or url.netloc not in {"www.flickr.com", "flickr.com"}:
        return None
    if not re.fullmatch(r"/photos/[\w.%@-]+/[0-9]+/?", url.path, flags=re.ASCII):
        return None
    return urlunsplit(("https", "www.flickr.com", url.path.rstrip("/"), "", ""))


def license_info(entry):
    kind = entry.get("license")
    raw = entry.get("license_url")
    if not isinstance(kind, str) or kind not in LICENSES or not isinstance(raw, str):
        return None
    try:
        url = urlsplit(raw)
    except ValueError:
        return None
    prefixes = {"cc0": "/publicdomain/zero/", "pdm": "/publicdomain/mark/",
                "by": "/licenses/by/", "by-sa": "/licenses/by-sa/"}
    if (url.scheme not in {"http", "https"}
            or url.netloc not in {"creativecommons.org", "www.creativecommons.org"}
            or not url.path.startswith(prefixes[kind])):
        return None
    return {"codigo": kind, "link": urlunsplit(
        ("https", "creativecommons.org", url.path, "", "")
    ), "verificada": False}


def candidate(entry, query):
    if (not isinstance(entry, dict) or entry.get("source") != "flickr"
            or entry.get("provider") != "flickr" or entry.get("mature") is not False
            or entry.get("category") not in (None, "photograph")):
        return None
    url = canonical_flickr(entry.get("foreign_landing_url"))
    license_metadata = license_info(entry)
    creator = clean(entry.get("creator"))
    title = clean(entry.get("title"))
    if not (url and license_metadata and creator and title):
        return None
    w, h = entry.get("width"), entry.get("height")
    if any(type(i) is int and 0 < i < 480 for i in (w, h)):
        return None
    tags = entry.get("tags")
    tags = tags[:30] if isinstance(tags, list) else []
    found = tokens(title + " " + " ".join(
        clean(t.get("name")) for t in tags if isinstance(t, dict)
    ))
    match = len(tokens(query) & found)
    if not match:
        return None
    return {"pagina_da_foto": url, "titulo_informado": title,
            "autor_informado": creator, "licenca_informada": license_metadata,
            "tamanho_informado": [w if type(w) is int else None,
                                   h if type(h) is int else None],
            "consulta": query, "coincidencias_textuais": match,
            "status": "conferir_fonte_e_cena"}


def search(queries, limit, timeout, fetch=fetch_openverse):
    candidates = {}
    attempts = []
    for query in queries:
        try:
            rows = fetch(query, timeout)
        except (URLError, OSError, ValueError) as exc:
            attempts.append({"consulta": query, "status": "erro",
                             "motivo": clean(str(exc))})
            continue
        found = 0
        for item in rows:
            item = candidate(item, query)
            if not item:
                continue
            found += 1
            url = item["pagina_da_foto"]
            if (url not in candidates or item["coincidencias_textuais"]
                    > candidates[url]["coincidencias_textuais"]):
                candidates[url] = item
        attempts.append({"consulta": query, "status": "ok", "candidatas": found})
    ordered = sorted(candidates.values(), key=lambda i: -i["coincidencias_textuais"])
    return {"google_imagens": [{"consulta": q, "link": google_link(q)} for q in queries],
            "busca_automatica_openverse": attempts,
            "candidatas": ordered[:limit],
            "criterios_de_revisao": [
                "Abrir a página da foto e verificar autor, licença, local e se é publicação original.",
                "Checar se foi fotografada no Brasil; priorizar Coelho Neto e região.",
                "Rejeitar bancos, acervos genéricos, republicações e licença incerta.",
                "Olhar a foto sem frase: indicar o detalhe visual que sustenta a piada.",
                "Dar o crédito na legenda, não embaixo da foto. Manter o template oficial.",
            ]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cena", help="o que deve estar visível na foto, não o título do meme")
    parser.add_argument("--variante", action="append", default=[], metavar="BUSCA",
                        help="variação visual; no máximo duas")
    parser.add_argument("--limite", type=int, default=6, choices=range(1, 13), metavar="1..12")
    parser.add_argument("--timeout", type=int, default=8, choices=range(2, 21), metavar="2..20")
    parser.add_argument("--json", action="store_true", help="saída para o assistente ou outro script")
    args = parser.parse_args(argv)
    if len(args.variante) > 2:
        parser.error("use no máximo duas variantes")
    queries = list(dict.fromkeys(clean(q, 120) for q in [args.cena, *args.variante]))
    if any(not tokens(q) for q in queries):
        parser.error("descreva a cena com palavras concretas")
    result = search(queries, args.limite, args.timeout)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for q in result["google_imagens"]:
            print(f'Google Imagens ({q["consulta"]}): {q["link"]}')
        for attempt in result["busca_automatica_openverse"]:
            if attempt["status"] == "erro":
                print(f'Openverse indisponível para "{attempt["consulta"]}": {attempt["motivo"]}',
                      file=sys.stderr)
        for n, row in enumerate(result["candidatas"], 1):
            print(f'{n}. {row["titulo_informado"]} · {row["autor_informado"]}')
            print(f'   {row["pagina_da_foto"]}')
            print(f'   Licença informada: {row["licenca_informada"]["codigo"]}; conferir no original.')
        if not result["candidatas"]:
            print("Nenhuma candidata automática adequada. Confira os links do Google Imagens.")
    return 2 if all(a["status"] == "erro" for a in result["busca_automatica_openverse"]) else 0


if __name__ == "__main__":
    sys.exit(main())
