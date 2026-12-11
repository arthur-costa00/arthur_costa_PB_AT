# Ferramentas do corretor

| Interface | Entrada | Saída |
| --- | --- | --- |
| `lookup` em `tutor/tools.py` | `exercicio_id: str` com ID exato no catálogo local. | Dicionário interno com `fonte` e `rubrica` integral, incluindo metadados opcionais da correção determinística. ID desconhecido gera `ValueError`. |
| `consultar_rubrica` no OpenAI Agents SDK | `exercicio_id: str` com ID exato. | String JSON com `fonte` no formato `rubricas.json#<id>` e `rubrica` com `id`, `enunciado`, `gabarito` e `criterios`. |
| Consulta prévia do pipeline | Dicionário interno de `lookup`. | `rubrica_para_avaliacao` produz o mesmo objeto pedagógico que a ferramenta, antes da serialização JSON. |

Cada critério tem `id: str`, `descricao: str`, `maximo: int` e, quando aplicável, `valores_esperados: list[str]`. Os critérios de `py-func-01` têm máximos 6 e 4. A expressão regular e o feedback da regra de resposta integral são metadados internos da correção determinística.

Fonte de referência: `data/rubricas.json`.
