from typing import Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field

from .tools import consultar_catalogo

Nivel = Literal["iniciante", "intermediario", "avancado"]
mcp = FastMCP("tp5-planejador")


class ConsultaCatalogo(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    assunto: str = Field(min_length=1, max_length=200)
    nivel: Nivel


class Recurso(BaseModel):
    id: str
    assunto: str
    nivel: Nivel
    topico: str
    minutos_sugeridos: int = Field(gt=0)
    url: str


class ResultadoCatalogo(BaseModel):
    fonte: Literal["data/catalogo.json"]
    recursos: list[Recurso]
    aviso: str


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def buscar_recursos(consulta: ConsultaCatalogo) -> ResultadoCatalogo:
    """Busca recursos no catálogo local por assunto e nível."""
    return ResultadoCatalogo.model_validate(consultar_catalogo(consulta.assunto, consulta.nivel))


if __name__ == "__main__":
    mcp.run(transport="stdio")
