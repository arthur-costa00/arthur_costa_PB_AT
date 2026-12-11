# Tarefas do corretor

| Tarefa | Entrada | Saída |
| --- | --- | --- |
| Aceitar submissão | `POST /run` com `Submission`. Campos `usuario`, `exercicio_id` e `resposta`. | HTTP 202 com `task_id`, `status: pending` e `status_url`. HTTP 422 para entrada inválida e 409 para submissão duplicada pendente. |
| Corrigir exercício | Submissão validada e rubrica do exercício. | `Correction` com `exercicio_id`, `nota`, `nota_maxima` (10), `criterios`, `pontos_fortes`, `melhorias`, `proximo_passo` e `fonte_rubrica`. A nota soma os pontos dos critérios. |
| Consultar tarefa | `GET /status/{task_id}`. | HTTP 200 com `pending`, `done` com correção, ou `error` com código e mensagem. HTTP 404 para ID de tarefa desconhecido. |

`exercicio_id` tem de 1 a 80 caracteres e `resposta`, de 1 a 6000. Os schemas de referência estão em `tutor/models.py` e `tutor/api_models.py`. Exercício inexistente produz estado `error`. A avaliação usa evidência literal e o código escrito pelo estudante é tratado como texto.

```json
{"usuario":"aluno","exercicio_id":"py-func-01","resposta":"Retorna 8 porque a função multiplica 4 por 2."}
```
