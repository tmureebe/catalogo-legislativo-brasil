"""Validação do perfil v1 (somente a biblioteca padrão)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf8"))
LIMITES = {"proposicao.json": 16384, "texto.md": 262144}


def objeto(pares):
    if len(dict(pares)) != len(pares):
        raise ValueError("O JSON contém chaves repetidas.")
    return dict(pares)


def validar(meta, texto):
    for nome, dados in (("proposicao.json", meta), ("texto.md", texto)):
        if len(dados) > LIMITES[nome]:
            raise ValueError(f"{nome} excede {LIMITES[nome]} bytes.")
    item = json.loads(meta.decode("utf8"), object_pairs_hook=objeto)
    if not isinstance(item, dict) or set(item) != set(SCHEMA["required"]):
        raise ValueError("Confira os campos obrigatórios e remova os campos extras.")
    for campo, regra in SCHEMA["properties"].items():
        valor = item[campo]
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{campo} precisa conter texto.")
        valor.encode("utf8")
        if len(valor) > regra.get("maxLength", len(valor)):
            raise ValueError(f"{campo} excede o limite de caracteres.")
        if valor not in regra.get("enum", [valor]) or valor != regra.get("const", valor):
            raise ValueError(f"Valor de {campo} fora do esquema.")
    if not texto.decode("utf8").strip():
        raise ValueError("texto.md está vazio.")
    return item


if __name__ == "__main__":
    try:
        validar(*[(ROOT / nome).read_bytes() for nome in LIMITES])
    except (ValueError, OSError, RecursionError) as erro:
        sys.exit(str(erro))
    print("Proposição válida.")

