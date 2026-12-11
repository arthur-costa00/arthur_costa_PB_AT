import json
import re
import unicodedata
from pathlib import Path
from agents import function_tool

ROOT = Path(__file__).resolve().parents[1]

def _palavras(texto: str) -> list[str]:
    normalizado = unicodedata.normalize("NFKD", texto.casefold())
    sem_acentos = "".join(c for c in normalizado if not unicodedata.combining(c))
    return re.findall(r"[^\W_]+", sem_acentos)


def consultar_catalogo(assunto: str, nivel: str) -> dict:
    dados = json.loads((ROOT / "data/catalogo.json").read_text(encoding="utf-8"))
    pedido = " ".join(_palavras(assunto))
    nivel = " ".join(_palavras(nivel))
    recursos = [
        recurso for recurso in dados
        if recurso["nivel"] == nivel
        and f" {' '.join(_palavras(recurso['assunto']))} " in f" {pedido} "
    ]
    return {"fonte": "data/catalogo.json", "recursos": recursos,
            "aviso": "" if recursos else "Assunto/nível sem recursos cadastrados; não invente IDs."}

@function_tool
def buscar_recursos(assunto: str, nivel: str) -> str:
    """Consulta o catálogo JSON externo ao modelo por assunto e nível.

    Args:
        assunto: Conteúdo solicitado pelo estudante.
        nivel: iniciante, intermediario ou avancado.
    """
    return json.dumps(consultar_catalogo(assunto, nivel), ensure_ascii=False)
