import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from catalogar import coletar, gerar
from test_catalogo import Fonte, ITEM
from validar import ROOT, SCHEMA, validar

PEC = "Proposta de emenda à Constituição (PEC)"


class Metadados(unittest.TestCase):
    def test_gerador_validador_e_coletor(self):
        motor = shutil.which("node") or shutil.which("gjs")
        self.assertTrue(motor, "Instale Node.js ou GJS para testar o gerador.")
        with tempfile.TemporaryDirectory() as pasta:
            programa = Path(pasta) / "teste.js"
            programa.write_text("\n".join([
                f"const esquema = {json.dumps(SCHEMA)};",
                f"const exemplo = {json.dumps(ITEM)};",
                (ROOT / "site/metadados.js").read_text(encoding="utf8"),
                (ROOT / "tests/metadados.js").read_text(encoding="utf8"),
            ]), encoding="utf8")
            saida = subprocess.check_output([motor, str(programa)], encoding="utf8")
        for nome, json_ficha in json.loads(saida).items():
            with self.subTest(ficha=nome):
                fonte = Fonte()
                fonte.meta = json_ficha.encode("utf8")
                ficha = json.loads(json_ficha)
                tipo = PEC if nome in ("antiga", "atual") else "Projeto de decreto legislativo"
                self.assertEqual(validar(fonte.meta, fonte.texto), dict(ficha, tipo=tipo))
                dados = coletar(fonte.get)
                self.assertFalse(dados["pendencias"])
                self.assertEqual(dados["proposicoes"], [dict(
                    ficha, tipo=tipo, repositorio="ana/acervo", commit="a" * 40
                )])

    def test_tipos_anteriores_e_limites_unicode(self):
        for tipo in ("Projeto de lei", "Projeto de lei complementar", "Projeto de resolução", "Outro"):
            with self.subTest(tipo=tipo):
                ficha = dict(ITEM, tipo=tipo, titulo="🗳" * 180)
                self.assertEqual(validar(json.dumps(ficha).encode(), b"Art. 1."), ficha)
        for titulo in ("🗳" * 181, "\u001c\u0085\u00a0", "\ud800"):
            with self.subTest(titulo=titulo), self.assertRaises(ValueError):
                validar(json.dumps(dict(ITEM, titulo=titulo)).encode(), b"Art. 1.")
        ficha = dict(ITEM, titulo="\uFEFF")
        self.assertEqual(validar(json.dumps(ficha).encode(), b"Art. 1."), ficha)

    def test_pages_publica_o_esquema_usado_no_validador(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta)
            gerar(Fonte().get, destino)
            self.assertEqual((destino / "schema.json").read_bytes(), (ROOT / "schema.json").read_bytes())
            self.assertIn('href="gerador.html"', (destino / "index.html").read_text(encoding="utf8"))
            self.assertTrue((destino / "gerador.js").is_file())
