# Testes regressivos do TP5

**Execução local de 09/12/2026.** Python 3.12, n8n 2.46.6 e servidor MCP executado via stdio.

## Serviços Python e MCP

| Cenário | Entrada | Resultado esperado | Resultado observado |
| --- | --- | --- | --- |
| Busca exata por palavra | `IronPython`, nível `iniciante` | Lista vazia | Lista vazia |
| Consulta normalizada | `Introdução a PYTHON!`, nível ` INTERMEDIÁRIO ` | Apenas `py-04` | Apenas `py-04` |
| Descoberta e chamada MCP | `tools/list`; `buscar_recursos` com Python iniciante; nova chamada com nível `especialista` | Schemas completos, três IDs no resultado e erro na chamada inválida | Schemas anunciados, IDs `py-01`, `py-02`, `py-03` e `isError=true` para nível inválido |
| Projeção de rubrica | Chamada SDK de `consultar_rubrica` para `py-func-01` | Campos pedagógicos e pesos 6 e 4, sem a regra interna | Objeto pedagógico com os dois pesos; regra integral disponível somente em `lookup` |
| Resultado numérico incompatível | Evidência literal contendo o retorno incorreto com pontuação positiva no critério resultado | Correção rejeitada | Teste de contrato passou |

Totais executados: **13 testes aprovados** no agente 1 e **11 no agente 2**. Os comandos completos estão no [README](../README.md).

## Fluxo n8n com serviços simulados

Os três JSONs foram importados no n8n dentro de um contêiner isolado. Foram publicadas as versões de teste com credenciais fictícias configuradas na instância. As APIs dos agentes, o Ollama e o destino HTTP de alerta foram simulados localmente. Os casos usaram o webhook de produção com Header Auth e o corpo de exemplo do README. Os estados foram conferidos no histórico de execução e os alertas no receptor HTTP.

| Cenário | Entrada e resposta simulada | Resultado esperado | Resultado observado |
| --- | --- | --- | --- |
| Percurso completo | Pedido de 30 min e 1 dia. Planejador responde `pending → done`. Corretor responde `done` com nota 10/10. Ollama devolve uma sugestão. | HTTP 202, workflow concluído, nenhum alerta. | HTTP 202, execução 1 em `success`, 0 alertas. |
| Falha HTTP no planejador | Mesmo pedido. `POST /run` do planejador retorna HTTP 503. | Aceite HTTP 202 do webhook. Workflow encerra em `Enviar pedido`, com um alerta para a execução. | HTTP 202, execução 4 em `error`, 1 alerta na etapa `Enviar pedido`. |
| Erro de tarefa no corretor | Mesmo pedido. Planejador conclui. Corretor aceita e devolve `error` no status. | Aceite HTTP 202. Workflow encerra em `Consultar Agente 2`, com alerta sem a mensagem de erro original. | HTTP 202, execução 6 em `error`, 1 alerta na etapa `Consultar Agente 2`. O payload tinha somente os quatro campos operacionais. |

Para repetir a verificação com instância e serviços próprios, configure o destino de alerta de teste, publique os workflows e envie a requisição de exemplo pelo webhook. Repita apontando o Agente 1 para um serviço que retorne 503 no aceite. Restaure esse serviço e repita usando uma tarefa que devolva `error` no Agente 2. Em cada caso, confira o estado final e compare o ID e a etapa do alerta. O HTTP 202 indica apenas o início do workflow.

A suíte não mediu desempenho pedagógico das revisões de prompt com um LLM real. Também não forçou a expiração completa das 30 consultas.
