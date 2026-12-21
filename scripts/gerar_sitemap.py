"""Gera o sitemap apenas das páginas públicas e canônicas do portal."""
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://coelhonetando.com.br"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
SECTIONS = ("noticias", "postes", "expediente")


class PageMeta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = None
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and "canonical" in (attrs.get("rel") or "").lower().split():
            self.canonical = attrs.get("href")
        if tag == "meta" and (attrs.get("name") or "").lower() in {"robots", "googlebot"}:
            rules = (attrs.get("content") or "").lower().replace(",", " ").split()
            self.noindex |= bool({"noindex", "none"}.intersection(rules))


def urls(root):
    sections = [root / section / "index.html" for section in SECTIONS]
    articles = sorted((root / "noticias" / "materia").glob("*/index.html"))
    for page in sections + articles:
        if not page.is_file():
            continue
        url = f"{ORIGIN}/{page.parent.relative_to(root).as_posix()}/"
        metadata = PageMeta()
        metadata.feed(page.read_text(encoding="utf-8"))
        if metadata.noindex or (metadata.canonical and metadata.canonical != url):
            continue
        if page in articles and metadata.canonical != url:
            continue
        yield url


def main():
    ET.register_namespace("", NS)
    tree = ET.Element(f"{{{NS}}}urlset")
    for url in urls(ROOT):
        ET.SubElement(ET.SubElement(tree, f"{{{NS}}}url"), f"{{{NS}}}loc").text = url
    ET.indent(tree, space="  ")
    data = ET.tostring(tree, encoding="utf-8", xml_declaration=True) + b"\n"
    (ROOT / "sitemap.xml").write_bytes(data)
    print(f"Sitemap: {len(tree)} URLs públicas")


if __name__ == "__main__":
    main()
