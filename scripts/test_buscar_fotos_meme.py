#!/usr/bin/env python3
import contextlib
import io
import json
import unittest
from unittest.mock import patch

import buscar_fotos_meme as app


def row(**changes):
    item = dict(
        source="flickr", provider="flickr", category="photograph", mature=False,
        title="Capivara atravessando a rua", creator="Autor da foto",
        foreign_landing_url="https://www.flickr.com/photos/autor/123/?extra=tracker",
        license="by", license_url="https://creativecommons.org/licenses/by/4.0/",
        width=1200, height=900,
    )
    item.update(changes)
    return item


class BuscaFotosTests(unittest.TestCase):
    def test_canoniza_e_marca_como_pendente(self):
        out = app.candidate(row(), "capivara na rua")
        self.assertEqual(out["pagina_da_foto"], "https://www.flickr.com/photos/autor/123")
        self.assertFalse(out["licenca_informada"]["verificada"])

    def test_filtra_licenca_fonte_miniatura_e_cena_sem_relacao(self):
        items = [
            row(license="by-nc"), row(license="by-nd"), row(source="wikimedia"),
            row(mature=True), row(width=50), row(title="Pato no lago"),
            row(license_url="https://creativecomons.net/licenses/by/4.0/"),
            row(foreign_landing_url="https://flickr.com@exemplo.com/photos/a/123/"),
            row(foreign_landing_url="https://www.flickr.com/photos/a/123/sizes/s/"),
        ]
        for item in items:
            with self.subTest(item=item):
                self.assertIsNone(app.candidate(item, "capivara"))

    def test_agrupa_resultados_por_foto_e_respeita_limite(self):
        results = app.search(["capivara", "capivara na rua"], 1, 4,
                             fetch=lambda *a: [row(), row()])
        self.assertEqual(len(results["candidatas"]), 1)
        self.assertEqual(results["candidatas"][0]["consulta"], "capivara na rua")

    def test_api_indisponivel_nao_perde_google(self):
        def unavailable(*args):
            raise TimeoutError("sem rede")
        result = app.search(["capivara"], 6, 4, fetch=unavailable)
        self.assertFalse(result["candidatas"])
        self.assertIn("udm=2", result["google_imagens"][0]["link"])
        self.assertEqual(result["busca_automatica_openverse"][0]["status"], "erro")

    def test_json_na_linha_de_comando(self):
        out = io.StringIO()
        with patch.object(app, "search", return_value=app.search(
                ["capivara"], 6, 4, fetch=lambda *a: [row()])), contextlib.redirect_stdout(out):
            self.assertEqual(app.main(["capivara", "--json"]), 0)
        self.assertEqual(json.loads(out.getvalue())["candidatas"][0]["autor_informado"],
                         "Autor da foto")


if __name__ == "__main__":
    unittest.main()
