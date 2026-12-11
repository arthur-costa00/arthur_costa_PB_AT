# Tarefas do planejador

| Tarefa | Entrada | Saída |
| --- | --- | --- |
| Aceitar pedido | `POST /run` com `Pedido`. Campos `usuario`, `sessao`, `assunto`, `nivel`, `minutos`, `dias` e `mensagem`. | HTTP 202 com `task_id`, `status: pending` e `status_url`. HTTP 422 para pedido inválido e 409 para sessão ocupada. |
| Gerar plano | Pedido validado, catálogo e contexto recuperado do guia e da memória do usuário. | `PlanoEstudos` com objetivo, sessões sequenciais, recursos cadastrados, duração total, fontes, contexto anterior utilizado e justificativa. |
| Consultar tarefa | `GET /status/{task_id}`. | HTTP 200 com `pending`, `done` com plano, ou `error` com código e mensagem. HTTP 404 para ID desconhecido. |

`minutos` fica entre 1 e 10080, `dias` entre 1 e 90 e há pelo menos um minuto por dia. O nível é `iniciante`, `intermediario` ou `avancado`. Em caso de dúvida, os schemas de referência estão em `agent/models.py` e `agent/api_models.py`.

Exemplo de pedido mínimo para uma sessão de 30 minutos.

```json
{"assunto":"Introdução a Python","nivel":"iniciante","dias":1,"minutos":30}
```
