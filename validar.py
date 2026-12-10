"""Validação do perfil v1 (somente a biblioteca padrão)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf8"))
LIMITES = {"proposicao.json": SCHEMA["x-maxBytes"], "texto.md": 262144}


def objeto(pares):
    if len(dict(pares)) != len(pares):
        raise ValueError("O JSON contém chaves repetidas.")
    return dict(pares)


def validar(meta, texto):
    for nome, dados in (("proposicao.json", meta), ("texto.md", texto)):
        if len(dados) > LIMITES[nome]:
            raise ValueError(f"{nome} excede {LIMITES[nome]} bytes.")
    item = json.loads(meta.decode("utf8"), object_pairs_hook=objeto)
    if not isinstance(item, dict) or not set(SCHEMA["required"]).issubset(item) or (
        not SCHEMA["additionalProperties"] and set(item) - SCHEMA["properties"].keys()
    ):
        raise ValueError("Confira os campos obrigatórios e remova os campos extras.")
    for campo, regra in SCHEMA["properties"].items():
        if campo not in item:
            continue
        valor = item[campo]
        if not isinstance(valor, str) or len(valor) < regra.get("minLength", 0) or (
            "pattern" in regra and not re.search(regra["pattern"], valor)
        ):
            raise ValueError(f"{campo} precisa conter texto.")
        valor.encode("utf8")
        if len(valor) > regra.get("maxLength", len(valor)):
            raise ValueError(f"{campo} excede o limite de caracteres.")
        if valor not in regra.get("enum", [valor]) or valor != regra.get("const", valor):
            raise ValueError(f"Valor de {campo} fora do esquema.")
        item[campo] = regra.get("x-aliases", {}).get(valor, valor)
    if not texto.decode("utf8").strip():
        raise ValueError("texto.md está vazio.")
    return item


if __name__ == "__main__":
    try:
        validar(*[(ROOT / nome).read_bytes() for nome in LIMITES])
    except (ValueError, OSError, RecursionError) as erro:
        sys.exit(str(erro))
    print("Proposição válida.")

