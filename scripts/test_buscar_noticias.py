import unittest
from datetime import datetime, timezone
from urllib.parse import parse_qs, urlsplit

from buscar_noticias import buscar, fontes, ler_rss

AGORA = datetime(2026, 12, 20, 13, 0, tzinfo=timezone.utc)
FEED = b"""<rss version="2.0"><channel>
<item><title>Coelho Neto abre novo servico - Jornal</title><pubDate>Sun, 20 Dec 2026 12:10:00 GMT</pubDate><link>https://news.google.com/rss/articles/abc</link><source url="https://jornal.example">Jornal</source></item>
<item><title>Noticia de ontem</title><pubDate>Sat, 19 Dec 2026 12:10:00 GMT</pubDate><link>https://jornal.example/ontem</link></item>
<item><title>Noticia no futuro</title><pubDate>Sun, 20 Dec 2026 14:10:00 GMT</pubDate><link>https://jornal.example/futuro</link></item>
<item><title>Sem horario</title><pubDate>sem data</pubDate><link>https://jornal.example/sem-data</link></item>
<item><title>Link incorreto</title><pubDate>Sun, 20 Dec 2026 12:10:00 GMT</pubDate><link>data:abc</link></item>
</channel></rss>"""

class TesteBusca(unittest.TestCase):
    def test_janela_fonte_e_dedup(self):
        r = buscar("todos", "", 1, 6, lambda _: FEED, AGORA)
        self.assertEqual(len(r["consultas"]), 6)
        self.assertEqual(len(r["pautas"]), 1)
        item = r["pautas"][0]
        self.assertEqual(item["escopo"], "coelho-neto")
        self.assertEqual(item["titulo"], "Coelho Neto abre novo servico")
        self.assertEqual(item["site_da_fonte"], "https://jornal.example")
        self.assertGreater(len(r["fontes_locais_para_revisao_manual"]), 0)

    def test_termo_e_escopo(self):
        lista = list(fontes("maranhao", "chuvas", 24))
        self.assertEqual(len(lista), 1)
        query = parse_qs(urlsplit(lista[0][2]).query)
        self.assertEqual(query["q"], ["Maranhão chuvas when:24h"])

    def test_falha_de_rede_separada_de_zero_resultados(self):
        def download(url):
            if "portaldacidade" in url:
                raise TimeoutError("tempo esgotado")
            return b"<rss><channel /></rss>"
        r = buscar("coelho-neto", "", 24, 2, download, AGORA)
        self.assertEqual(r["pautas"], [])
        self.assertEqual([c["status"] for c in r["consultas"]], ["indisponivel", "ok", "ok"])

    def test_rejeita_resposta_invalida(self):
        with self.assertRaises(ValueError):
            list(ler_rss(b"<html/>", "mundo", AGORA, AGORA))

    def test_cota_por_escopo(self):
        r = buscar("mundo", "", 1, 1, lambda _: FEED, AGORA)
        self.assertEqual(len(r["pautas"]), 1)
        self.assertEqual(r["pautas"][0]["escopo"], "mundo")
        self.assertFalse(r["fontes_locais_para_revisao_manual"])

if __name__ == "__main__":
    unittest.main()
