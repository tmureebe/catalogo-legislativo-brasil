import base64
import json
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import Mock

from catalogar import TOPICO, coletar, descobrir, gerar
from validar import validar

ITEM = dict(versao="1", titulo="Acesso à cultura", ementa="Divulgação do acervo", autor="Ana",
            tema="Cultura", tipo="Projeto de lei", esfera="Municipal", situacao="Em consulta")


class Fonte:
    def __init__(self):
        self.repo = dict(id=1, full_name="ana/acervo", default_branch="ramo/novo",
                         private=False, topics=[TOPICO], is_template=False)
        self.meta = json.dumps(ITEM).encode()
        self.texto = b"Art. 1."
        self.arvore = [{"path": nome, "mode": "100644", "size": 100, "sha": sha}
                       for nome, sha in [("texto.md", "t"), ("proposicao.json", "p")]]

    def get(self, caminho, **params):
        if caminho == "/search/repositories":
            assert params["q"] == "topic:proposicao-legislativa-br is:public fork:true"
            return dict(items=[self.repo], incomplete_results=False, total_count=1)
        base = "/repos/ana/acervo/"
        return {base+"commits/ramo%2Fnovo": {"sha": "a"*40, "commit": {"tree": {"sha": "arvore"}}},
                base+"git/trees/arvore": {"tree": self.arvore, "truncated": False},
                base+"git/blobs/p": {"content": base64.b64encode(self.meta).decode()},
                base+"git/blobs/t": {"content": base64.b64encode(self.texto).decode()}}[caminho]


class Catalogo(unittest.TestCase):
    def setUp(self):
        self.f = Fonte()

    def test_fluxo_ate_portal(self):
        with tempfile.TemporaryDirectory() as tmp:
            gerar(self.f.get, Path(tmp))
            data = json.loads((Path(tmp) / "catalogo.json").read_text())
            self.assertEqual(data["proposicoes"], [dict(ITEM, repositorio="ana/acervo", commit="a"*40)])
            for nome in ["index.html", "consulta.js", "portal.js", "estilo.css", "criterios.html"]:
                self.assertTrue((Path(tmp) / nome).is_file())

    def test_sem_topico_privado_ou_modelo(self):
        for mudanca in [dict(private=True), dict(is_template=True), dict(topics=[])]:
            fonte = Fonte()
            fonte.repo.update(mudanca)
            self.assertFalse(coletar(fonte.get)["proposicoes"])

    def test_pendencia_corrigivel(self):
        for alteracao in ["ausente", "grande", "link"]:
            fonte = Fonte()
            if alteracao == "ausente":
                fonte.arvore.pop()
            elif alteracao == "grande":
                fonte.arvore[0]["size"] = 262145
            else:
                fonte.arvore[0]["mode"] = "120000"
            dados = coletar(fonte.get)
            self.assertFalse(dados["proposicoes"])
            self.assertEqual(dados["pendencias"][0]["repositorio"], "ana/acervo")

    def test_regras_de_conteudo(self):
        for campo, valor in [("tema", "  "), ("esfera", "Local"), ("titulo", "a"*181),
                             ("versao", 1), ("extra", 1), ("autor", None)]:
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                validar(json.dumps(dict(ITEM, **{campo: valor})).encode(), b"ok")
        for meta, texto in [(b'{"a":1,"a":2}', b"ok"), (b"x", b"ok"), (self.f.meta, b"\xff"),
                            (self.f.meta, b" "), (self.f.meta, b"x"*262145)]:
            with self.assertRaises(ValueError):
                validar(meta, texto)

    def test_paginacao(self):
        def pagina(_, page, **params):
            ids = range(100) if page == 1 else [100]
            return dict(items=[{"id": i} for i in ids], total_count=101, incomplete_results=False)
        self.assertEqual(len(descobrir(pagina)), 101)

    def test_coleta_parcial_preserva_indice(self):
        for total, incompleto in [(0, True), (1001, False), (1, False)]:
            get = Mock(return_value=dict(items=[], total_count=total, incomplete_results=incompleto))
            with tempfile.TemporaryDirectory() as tmp:
                indice = Path(tmp) / "catalogo.json"
                indice.write_text("anterior")
                with self.assertRaises(RuntimeError):
                    gerar(get, Path(tmp))
                self.assertEqual(indice.read_text(), "anterior")

    def test_cota_interrompe_coleta(self):
        def get(path, **params):
            if path.startswith("/repos"):
                raise HTTPError(path, 403, "rate limit", {}, None)
            return self.f.get(path, **params)
        with self.assertRaises(HTTPError):
            coletar(get)

