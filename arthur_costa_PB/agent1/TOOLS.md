# Ferramentas do planejador

| Interface | Entrada | Saída |
| --- | --- | --- |
| `consultar_catalogo` em `agent/tools.py` | `assunto: str`, `nivel: str`. | Dicionário com `fonte`, `recursos` e `aviso`. |
| `buscar_recursos` no OpenAI Agents SDK | Os mesmos dois argumentos nomeados, no nível superior. | String JSON UTF-8 com os mesmos campos. |
| `buscar_recursos` no MCP | Objeto `consulta` com `assunto` de 1 a 200 caracteres após remover espaços externos e `nivel` em `iniciante`, `intermediario`, `avancado`. | Objeto estruturado `ResultadoCatalogo`, validado com Pydantic. |

Cada recurso contém `id`, `assunto`, `nivel`, `topico`, `minutos_sugeridos` (inteiro positivo) e `url` (string). `fonte` é sempre `data/catalogo.json`. Consulta válida sem correspondências retorna `recursos: []` e um aviso. Um argumento que viola o schema MCP gera erro da ferramenta.

## Integração MCP

Execute `uv run --locked --extra mcp python -m agent.mcp_server` na pasta `agent1`. Configure o cliente para lançar esse comando via stdio com a mesma pasta de trabalho. O servidor lê o catálogo local e dispensa API key, chamada a modelo e conexão n8n.

Use `tools/list` para verificar os schemas e `tools/call` com estes parâmetros.

```json
{"name":"buscar_recursos","arguments":{"consulta":{"assunto":"Introdução a Python","nivel":"iniciante"}}}
```

O cliente recebe os IDs `py-01`, `py-02` e `py-03` em `structuredContent.recursos`. Os schemas são definidos em `agent/mcp_server.py`.
