#!/usr/bin/env python3
"""Busca pistas de notícias do Coelhonetando. Só leitura; não publica."""
import argparse
import json
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

BR = ZoneInfo("America/Fortaleza")
SCOPES = ("local", "regiao", "maranhao", "brasil", "mundo")
GOOGLE = "https://news.google.com/rss/"
GOOGLE_PARAMS = {"hl": "pt-BR", "gl": "BR", "ceid": "BR:pt-419"}
BBC = "https://feeds.bbci.co.uk/"
SOURCES = (
    ("local", "Prefeitura de Coelho Neto", "https://coelhoneto.ma.gov.br/feed/"),
    ("local", "Google Notícias / Coelho Neto", GOOGLE + "search?" + urlencode(
        {"q": '"Coelho Neto" Maranhão when:7d', **GOOGLE_PARAMS})),
    ("regiao", "Leste Maranhense em Foco", "https://lestemaranhenseemfoco.blogspot.com/feeds/posts/default?alt=rss"),
    ("regiao", "Google Notícias / região", GOOGLE + "search?" + urlencode(
        {"q": '("Duque Bacelar" OR "Afonso Cunha" OR "Aldeias Altas" OR "Caxias") Maranhão when:7d', **GOOGLE_PARAMS})),
    ("maranhao", "g1 Maranhão", "https://g1.globo.com/rss/g1/ma/maranhao/"),
    ("maranhao", "Google Notícias / Maranhão", GOOGLE + "search?" + urlencode(
        {"q": "Maranhão when:7d", **GOOGLE_PARAMS})),
    ("brasil", "g1 Brasil", "https://g1.globo.com/rss/g1/"),
    ("brasil", "Agência Brasil", "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml"),
    ("brasil", "Google Notícias / Brasil", GOOGLE + "headlines/section/topic/NATION?" + urlencode(GOOGLE_PARAMS)),
    ("mundo", "BBC News Brasil", BBC + "portuguese/rss.xml"),
    ("mundo", "BBC News / Mundo", BBC + "news/world/rss.xml"),
    ("mundo", "Google Notícias / Mundo", GOOGLE + "headlines/section/topic/WORLD?" + urlencode(GOOGLE_PARAMS)),
)
MANUAL = {
    "local": ["https://coelhoneto.ma.gov.br/", "https://dom.coelhoneto.ma.gov.br/",
              "https://noticiadoestado.com/localizacao/coelho-neto"],
    "maranhao": ["https://www.ma.gov.br/noticias"],
}
LIMIT = 2_000_000


def key_title(title):
    normalized = unicodedata.normalize("NFKD", title.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in normalized if not unicodedata.combining(c))))


def key_url(url):
    parts = urlsplit(url)
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), "", ""))


def parse_feed(body, name):
    if re.search(rb"<!DOCTYPE|<!ENTITY", body, re.I):
        raise ValueError("XML com declaração não aceita")
    root = ET.fromstring(body)
    if root.tag != "rss" or root.find("channel") is None:
        raise ValueError("resposta não é um feed RSS")
    results = []
    for item in root.findall("./channel/item"):
        url = (item.findtext("link") or "").strip()
        title = " ".join((item.findtext("title") or "").split())
        date = item.findtext("pubDate")
        source = (item.findtext("source") or "").strip()
        if not url.startswith(("https://", "http://")) or not title or not date:
            continue
        try:
            when = parsedate_to_datetime(date)
        except (ValueError, OverflowError, TypeError):
            continue
        if when.tzinfo is None:
            # RFC 5322: -0000 reports UTC without the originator’s local zone.
            if date.rstrip().endswith(" -0000"):
                when = when.replace(tzinfo=timezone.utc)
            else:
                continue
        if source and title.endswith(" - " + source):
            title = title[:-(len(source) + 3)]
        results.append((when.astimezone(timezone.utc), title, url, source or name))
    return results


def fetch(feed):
    scope, name, url = feed
    try:
        req = Request(url, headers={"User-Agent": "Coelhonetando-Radar/1.0", "Accept": "application/rss+xml,text/xml,*/*"})
        with urlopen(req, timeout=8) as response:
            body = response.read(LIMIT + 1)
        if len(body) > LIMIT:
            raise ValueError("resposta acima do limite")
        return scope, name, parse_feed(body, name), None
    except HTTPError as error:
        return scope, name, [], f"HTTP {error.code}"
    except (OSError, ValueError, ET.ParseError) as error:
        return scope, name, [], str(error)


def collect(hours, requested, limit):
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=hours)
    feeds = [feed for feed in SOURCES if feed[0] in requested]
    with ThreadPoolExecutor(max_workers=8) as pool:
        fetched = list(pool.map(fetch, feeds))
    seen_urls, seen_titles = set(), set()
    result = {"consultado_em": now.astimezone(BR).isoformat(timespec="seconds"),
              "janela_horas_publicacao": hours,
              "nota": "Pistas não verificadas. O horário do feed é da publicação, não do fato. Ausência de resultados não prova ausência de notícias.",
              "fontes": [], "pistas": {scope: [] for scope in requested},
              "fontes_para_consulta_direta": {scope: MANUAL[scope] for scope in requested if scope in MANUAL}}
    options = {scope: [] for scope in requested}
    for scope, name, entries, error in fetched:
        latest = max((row[0] for row in entries if row[0] <= now), default=None)
        result["fontes"].append({
            "escopo": scope, "fonte": name, "status": "erro" if error else "ok",
            "erro": error, "itens_lidos": len(entries),
            "publicacao_mais_recente": latest.astimezone(BR).isoformat() if latest else None})
        options[scope].extend(row for row in entries if cutoff <= row[0] <= now)
    for scope in requested:
        for when, title, url, source in sorted(options[scope], key=lambda entry: entry[0], reverse=True):
            link_id, title_id = key_url(url), key_title(title)
            if link_id in seen_urls or title_id in seen_titles:
                continue
            if len(result["pistas"][scope]) >= limit:
                break
            if urlsplit(url).hostname != "news.google.com":
                seen_urls.add(link_id)
            seen_titles.add(title_id)
            result["pistas"][scope].append({"titulo": title, "link": url, "fonte": source,
                                          "publicado_em": when.astimezone(BR).isoformat()})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horas", type=float, default=2)
    parser.add_argument("--escopo", choices=SCOPES, action="append")
    parser.add_argument("--limite", type=int, default=8, help="máximo por escopo")
    args = parser.parse_args()
    if not 0 < args.horas <= 168 or not 1 <= args.limite <= 30:
        parser.error("horas deve estar entre 0 (exclusivo) e 168; limite entre 1 e 30")
    result = collect(args.horas, [s for s in SCOPES if not args.escopo or s in args.escopo], args.limite)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if any(row["status"] == "ok" for row in result["fontes"]) else 2


if __name__ == "__main__":
    sys.exit(main())
