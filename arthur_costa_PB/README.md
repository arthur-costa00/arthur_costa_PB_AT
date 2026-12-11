# TP5 — Planejador de estudos e corretor de exercícios

**Arthur Costa · Projeto de Bloco**

O planejador e o corretor são projetos Python independentes. Cada serviço tem API, estado SQLite, testes e contratos próprios. O n8n recebe a solicitação, acompanha a execução dos dois agentes e reúne o plano e a correção. O MCP oferece acesso local de leitura ao catálogo do planejador.

## Iniciar os serviços

Use Python 3.12 e `uv`. Em cada projeto, copie `.env.example` para `.env` e preencha os valores do provedor escolhido. Os READMEs de cada agente descrevem a configuração do Ollama e as outras opções do TP4.

```bash
# Terminal 1, a partir da raiz
cd agent1
uv sync --locked --extra mcp
uv run --locked --extra mcp uvicorn agent.api:app --host 127.0.0.1 --port 8001

# Terminal 2, a partir da raiz
cd agent2
uv sync --locked
uv run --locked uvicorn tutor.api:app --host 127.0.0.1 --port 8002
```

Cada agente deve rodar com um processo. Se o n8n estiver em outro contêiner, configure o bind e a rede interna para que os dois serviços sejam alcançáveis pelo n8n. Mantenha as APIs diretas protegidas pela rede, pois elas não autenticam o usuário.

## Configurar n8n

1. Importe `workflows/tp5_polling.json`, `workflows/tp5_erros.json` e `workflows/tp5_principal.json`. Publique o polling e o workflow de alertas. Se a importação atribuir novos IDs, selecione o polling nos dois nós **Consultar Agente** e o workflow de alertas em **Settings → Error workflow** do principal.
2. No processo do n8n, defina `TP5_AGENT1_URL` e `TP5_AGENT2_URL` com as origens privadas dos agentes, `TP5_ALERT_URL` com a URL do destinatário de alertas e, opcionalmente, `TP5_OLLAMA_MODEL` com o modelo instalado (padrão `qwen2.5:1.5b`). Em instância dedicada que bloqueie `$env`, configure `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` e restrinja a edição de workflows a pessoas de confiança. Em edição com Custom Variables, é possível migrar essas referências de configuração para `$vars`.
3. Associe credenciais n8n do tipo **Header Auth** ao webhook **Receber execução** e ao nó **Notificar falha**. Use credenciais distintas. Configure a credencial **Ollama** no nó de modelo. Armazene a chave de criptografia do n8n no mecanismo de secrets da instalação.
4. O acionamento manual usa o exemplo do TP4. Para exercitar o fluxo de alerta, publique o principal e execute o webhook de produção. O Error Trigger depende de execução automática.

Exemplo de corpo para `POST /webhook/tp5-estudos`. Envie também o header configurado na credencial de entrada. O webhook responde HTTP 202 e o resultado fica em **Executions**. Restrinja também o acesso ao histórico de execuções, que pode conter dados do estudante.

```json
{
  "pedido": {"assunto":"Introdução a Python","nivel":"iniciante","minutos":30,"dias":1},
  "submissao": {"usuario":"aluno","exercicio_id":"py-func-01","resposta":"Retorna 8 porque a função multiplica 4 por 2."}
}
```

## Falhas e observabilidade

- **POST falha ou expira em 10 s.** O principal termina na etapa do serviço afetado. Repetições do POST ficam a cargo do operador após conferir o estado, pois uma requisição com resposta perdida pode ter criado uma tarefa.
- **GET falha ou expira em 5 s.** O n8n tenta mais uma vez, após 1 s. Se falhar, encerra. O polling aceita apenas caminhos da forma `/status/<id>` e usa o endereço configurado.
- **Tarefa retorna `error` ou estado desconhecido.** O sub-workflow interrompe a execução. **Tarefa permanece `pending`.** Tenta até 30 consultas, com 2 s de espera entre consultas pendentes, respeitando o limite de execução. O principal termina sem montar uma saída parcial. Se o corretor falhar, o plano já produzido permanece acessível na execução.
- **Notificação.** O Error Trigger envia um POST JSON com `evento`, `workflow_id`, `execution_id` e `etapa`. O destinatário recebe metadados operacionais e a equipe usa o ID de execução para investigar o erro no n8n. Se o destino de alertas falhar, a execução original e a falha do workflow de alertas ficam registradas no n8n.

Referências de configuração. [Error Workflow](https://docs.n8n.io/build/flow-logic/handle-errors-gracefully/) · [Custom Variables](https://docs.n8n.io/build/code-in-n8n/define-custom-variables/)

## MCP e testes

O contrato do servidor está em [agent1/TOOLS.md](agent1/TOOLS.md). Execute as suítes a partir de cada pasta.

```bash
# agent1
uv run --locked --extra mcp python -m unittest discover -s tests -v

# agent2
uv run --locked python -m unittest discover -s tests -v
```

Veja o [relatório final](arthur_costa_PB_TP5_RELATORIO.md) e o [registro de regressões](tests/regressoes.md).


## Interface web local

Com os dois agentes rodando, abra um terceiro terminal na raiz do projeto.

```bash
python3 interface/server.py
```

Abra [http://127.0.0.1:8080](http://127.0.0.1:8080). Na aba **Planejar estudo**, informe assunto,
nível, minutos e dias. Na aba **Corrigir exercício**, escolha o exercício, leia o enunciado,
escreva a resposta e envie para ver nota, evidências e feedback.

A tela chama as APIs locais diretamente por um servidor Python da biblioteca padrão. Ela
funciona sem n8n e usa o mesmo processamento dos agentes. Se as APIs estiverem em
portas diferentes, defina `TP5_AGENT1_URL` e `TP5_AGENT2_URL` antes de subir a interface.
Use `--port 8081` se a porta 8080 estiver ocupada.
