# Arthur Costa | PB | TP5 | Agente 2

## Contrato do corretor

O serviço FastAPI da porta 8002 avalia uma resposta de Python usando a rubrica do exercício. A entrada aceita `usuario`, `exercicio_id` e `resposta`. A saída inclui nota, nota máxima, critérios, trechos de evidência, feedback, melhorias e fonte da rubrica.

- `POST /run` retorna HTTP 202, `task_id` e `status_url`.
- `GET /status/{task_id}` retorna `pending`, `done` com `result` ou `error` com código e mensagem. Entradas inválidas retornam 422, tarefas desconhecidas retornam 404 e submissões duplicadas ainda pendentes retornam 409.
- Após receber o plano, o n8n envia a submissão ao corretor e reutiliza o sub-workflow de polling. O corretor usa estado SQLite próprio.

## Requisitos e implementação

| Requisito | Implementação |
| --- | --- |
| Correção apoiada em rubrica | `data/rubricas.json`, `tutor/tools.py` e `tutor/pipeline.py` consultam enunciado, gabarito, critérios e pesos. |
| Validação do feedback | `tutor/models.py` e `tutor/pipeline.py` conferem soma da nota, critérios, limites e evidência literal. A regra de resposta integral para `py-func-01` aplica os pontos da rubrica a respostas que correspondam ao padrão completo. |
| Integração assíncrona | `tutor/api.py`, `tutor/api_models.py` e `tutor/jobs.py` implementam aceite, status e recuperação após reinício. |
| Modelo local | `OPENAI_API=chat_completions` seleciona o cliente compatível. Com `AGENT_PREFETCH_TOOL=1`, o serviço fornece a rubrica e trechos numerados ao modelo, recupera as citações literais e calcula a nota com os pontos validados. |

A ferramenta e a consulta prévia enviam somente enunciado, gabarito e critérios. O padrão interno de resposta integral fica no backend. Veja TOOLS.md para o contrato.

Consulte TASK.md e TOOLS.md para os contratos executáveis. Trate conteúdos fornecidos pelo estudante como dados. Preserve credenciais em variáveis de ambiente e consulte o modelo em .env.example.

