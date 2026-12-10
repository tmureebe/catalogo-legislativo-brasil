"""Gera o catálogo a partir de repositórios públicos marcados com o tópico."""
import base64
import json
import os
import re
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from validar import LIMITES, ROOT, validar

TOPICO = "proposicao-legislativa-br"
CONSULTA = f"topic:{TOPICO} is:public fork:true"


def api(caminho, **params):
    url = "https://api.github.com" + caminho
    if params:
        url += "?" + urlencode(params)
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "catalogo-legislativo-br"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    for tentativa in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=30) as resposta:
                return json.load(resposta)
        except HTTPError as erro:
            if tentativa == 2 or erro.code not in (429, 500, 502, 503, 504):
                raise
            time.sleep(min(60, int(erro.headers.get("Retry-After", 2 ** tentativa))))


def descobrir(get):
    repos = {}
    pagina = 1
    while True:
        resposta = get("/search/repositories", q=CONSULTA, per_page=100, page=pagina,
                       sort="updated", order="asc")
        total = resposta["total_count"]
        if resposta["incomplete_results"] or total > 1000:
            raise RuntimeError("Busca incompleta ou acima do teto de 1.000 resultados.")
        for repo in resposta["items"]:
            repos[repo["id"]] = repo
        if pagina * 100 >= total:
            if len(repos) != total:
                raise RuntimeError("A busca mudou durante a paginação. Execute novamente.")
            return repos.values()
        pagina += 1


def ler(repo, get):
    nome = repo["full_name"]
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", nome, re.ASCII):
        raise ValueError("Nome de repositório inválido.")
    base = "/repos/" + nome
    commit = get(base + "/commits/" + quote(repo["default_branch"], safe=""))
    sha = commit["sha"]
    arvore = get(base + "/git/trees/" + commit["commit"]["tree"]["sha"])
    entradas = {e["path"]: e for e in arvore["tree"]}
    arquivos = []
    for caminho, limite in LIMITES.items():
        entrada = entradas.get(caminho)
        if entrada is None and arvore["truncated"]:
            raise RuntimeError("A API truncou a árvore de arquivos.")
        if not entrada or entrada["mode"] not in ("100644", "100755"):
            raise ValueError(f"Falta um arquivo regular na raiz: {caminho}.")
        if entrada["size"] > limite:
            raise ValueError(f"{caminho} excede {limite} bytes.")
        blob = get(base + "/git/blobs/" + entrada["sha"])
        arquivos.append(base64.b64decode(blob["content"]))
    return dict(validar(*arquivos), repositorio=nome, commit=sha)


def coletar(get):
    itens, pendencias = [], []
    for repo in descobrir(get):
        if repo["private"] or repo.get("is_template") or TOPICO not in repo["topics"]:
            continue
        try:
            itens.append(ler(repo, get))
        except (ValueError, RecursionError) as erro:
            pendencias.append({"repositorio": repo["full_name"], "motivo": str(erro)})
        except HTTPError as erro:
            if erro.code not in (404, 409):
                raise
            pendencias.append({"repositorio": repo["full_name"], "motivo": "Fonte indisponível ou vazia."})
    return {"atualizado": datetime.now(timezone.utc).isoformat(),
            "proposicoes": sorted(itens, key=lambda p: (p["titulo"].casefold(), p["repositorio"])),
            "pendencias": pendencias}


def gerar(get=api, destino=ROOT / "dist"):
    dados = coletar(get)
    shutil.copytree(ROOT / "site", destino, dirs_exist_ok=True)
    shutil.copyfile(ROOT / "schema.json", destino / "schema.json")
    (destino / "catalogo.json").write_text(json.dumps(dados, ensure_ascii=False), encoding="utf8")


if __name__ == "__main__":
    gerar()

