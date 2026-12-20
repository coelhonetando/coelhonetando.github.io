#!/usr/bin/env python3
"""Descobre pautas via Google News RSS; não verifica nem publica notícias."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
import json
import re
import sys
import unicodedata
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ESCOPOS = {
    "coelho-neto": (
        ("Portal da Cidade Coelho Neto", '"Coelho Neto" site:coelhoneto.portaldacidade.com'),
        ("Coelho Neto 360", "site:coelhoneto360.com.br"),
        ("Busca local", '"Coelho Neto" (Maranhão OR MA)'),
    ),
    "maranhao": (("Busca Maranhão", "Maranhão"),),
    "brasil": (("Brasil", "/headlines/section/topic/NATION"),),
    "mundo": (("Mundo", "/headlines/section/topic/WORLD"),),
}
CONSULTA_DIRETA_LOCAL = [
    "https://coelhoneto.portaldacidade.com/noticias",
    "https://coelhoneto360.com.br/",
    "https://dom.coelhoneto.ma.gov.br/diario",
]
GOOGLE = "https://news.google.com"
EDICAO = {"hl": "pt-BR", "gl": "BR", "ceid": "BR:pt-419"}
MAX_BYTES = 2 * 1024 * 1024

def fontes(escopo, termo, horas):
    for zona in ESCOPOS if escopo == "todos" else (escopo,):
        for nome, busca in ESCOPOS[zona]:
            if busca.startswith("/") and not termo:
                yield zona, nome, GOOGLE + "/rss" + busca + "?" + urlencode(EDICAO), GOOGLE + busca + "?" + urlencode(EDICAO)
            else:
                if busca.startswith("/"):
                    busca = "Brasil" if zona == "brasil" else ""
                # O corte exato é reaplicado sobre pubDate, inclusive em feeds de seção.
                q = " ".join(t for t in (busca, termo, f"when:{horas}h") if t)
                parametros = urlencode({**EDICAO, "q": q})
                yield zona, nome, GOOGLE + "/rss/search?" + parametros, GOOGLE + "/search?" + parametros

def http_url(url):
    try:
        p = urlsplit(url)
        return p.scheme in {"http", "https"} and bool(p.hostname) and p.username is None
    except ValueError:
        return False

def chave(texto):
    txt = unicodedata.normalize("NFKD", texto.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in txt if not unicodedata.combining(c))))

def ler_rss(xml, zona, inicio, agora):
    if len(xml) > MAX_BYTES:
        raise ValueError("Feed acima do limite de tamanho")
    if b"<!DOCTYPE" in xml.upper() or b"<!ENTITY" in xml.upper():
        raise ValueError("Declaração XML não suportada")
    root = ET.fromstring(xml)
    channel = root.find("./channel")
    if root.tag != "rss" or channel is None:
        raise ValueError("A resposta não é um feed RSS")
    for item in channel.findall("item"):
        try:
            data = parsedate_to_datetime(item.findtext("pubDate", ""))
            if data.tzinfo is None or not inicio <= data <= agora:
                continue
        except (TypeError, ValueError, OverflowError):
            continue
        titulo = " ".join(unescape(item.findtext("title", "")).split())
        fonte = item.find("source")
        veiculo = (fonte.text or "").strip() if fonte is not None else ""
        site = fonte.get("url", "") if fonte is not None else ""
        link = item.findtext("link", "").strip()
        if veiculo and titulo.endswith(" - " + veiculo):
            titulo = titulo[:-(len(veiculo) + 3)].strip()
        if not titulo or not http_url(link):
            continue
        yield {
            "escopo": zona, "titulo": titulo, "veiculo": veiculo or None,
            "site_da_fonte": site if http_url(site) else None,
            "link": link, "publicado_em_utc": data.astimezone(timezone.utc).isoformat(),
        }

def baixar(url):
    req = Request(url, headers={"User-Agent": "Coelhonetando-RSS/1.0", "Accept": "application/rss+xml, application/xml"})
    with urlopen(req, timeout=6) as resposta:
        return resposta.read(MAX_BYTES + 1)

def buscar(escopo, termo, horas, limite, download=baixar, agora=None):
    agora = agora or datetime.now(timezone.utc)
    inicio = agora - timedelta(hours=horas)

    def consultar(fonte):
        zona, nome, rss, navegador = fonte
        info = {"escopo": zona, "fonte": nome, "consulta_web": navegador, "rss": rss}
        try:
            itens = list(ler_rss(download(rss), zona, inicio, agora))
            return itens, dict(info, status="ok", encontrados=len(itens))
        except (OSError, ValueError, ET.ParseError) as err:
            return [], dict(info, status="indisponivel", motivo=str(err))

    lista = list(fontes(escopo, termo, horas))
    grupos = {zona: [] for zona, *_ in lista}
    status = []
    with ThreadPoolExecutor(max_workers=min(6, len(lista))) as pool:
        for itens, info in pool.map(consultar, lista):
            status.append(info)
            grupos[info["escopo"]].extend(itens)
    pautas = []
    vistos = set()
    for itens in grupos.values():
        n = 0
        for item in sorted(itens, key=lambda d: d["publicado_em_utc"], reverse=True):
            k = chave(item["titulo"])
            if not k or k in vistos:
                continue
            vistos.add(k)
            pautas.append(item)
            n += 1
            if n >= limite:
                break

    return {
        "janela_horas": horas, "buscado_em_utc": agora.isoformat(),
        "pautas": pautas, "consultas": status,
        "fontes_locais_para_revisao_manual": CONSULTA_DIRETA_LOCAL if "coelho-neto" in grupos else [],
        "aviso": "O horário é da publicação indexada, não do acontecimento. Abra a matéria original, confira local, data do fato e impacto em Coelho Neto antes de recomendar ou publicar.",
    }

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--escopo", choices=[*ESCOPOS, "todos"], default="todos")
    p.add_argument("--horas", type=int, default=24)
    p.add_argument("--termo", default="", help="Palavra ou assunto para refinar a busca.")
    p.add_argument("--limite", type=int, default=6, help="Quantidade por escopo.")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if not 1 <= a.horas <= 168 or not 1 <= a.limite <= 50 or len(a.termo) > 200:
        p.error("Use 1–168 horas, limite 1–50 e termo de até 200 caracteres.")
    r = buscar(a.escopo, a.termo.strip(), a.horas, a.limite)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        for item in r["pautas"]:
            print(f'[{item["escopo"]}] {item["titulo"]} | {item["veiculo"] or "veículo não informado"} | {item["publicado_em_utc"]}\n{item["link"]}')
        if not r["pautas"]:
            print("Nenhuma pista na janela nas consultas disponíveis. Isso não significa ausência de notícias.")
        for consulta in r["consultas"]:
            if consulta["status"] != "ok":
                print(f'Indisponível: {consulta["fonte"]}. Busca no navegador: {consulta["consulta_web"]}', file=sys.stderr)
        for link in r["fontes_locais_para_revisao_manual"]:
            print("Fonte local (revisão manual): " + link)
        print(r["aviso"])
    return 2 if all(c["status"] != "ok" for c in r["consultas"]) else 0

if __name__ == "__main__":
    raise SystemExit(main())
