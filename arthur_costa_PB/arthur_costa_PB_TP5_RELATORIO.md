# Arthur Costa · Projeto de Bloco · TP5

## Aprimoramentos por agente

### Agente 1 — Planejador de estudos

O TP2 registrou uma falha de citação da fonte do catálogo mesmo quando o plano era JSON válido. Também houve confusão entre trechos do guia e memória pessoal. No TP5, os prompts de diagnóstico e planejamento explicitam que os campos estruturados definem assunto, nível, dias e tempo, enquanto a mensagem livre orienta preferências de atividade compatíveis com o pedido. A variante A passa a exigir IDs e fontes comprovados e prática diária. A variante B conserva as regras que distinguem guia e interações. O modo de consulta prévia também prioriza preferências atuais compatíveis com os tópicos.

A ferramenta de catálogo fazia busca por substring. Essa regra permitia que a consulta por `IronPython` retornasse material de `Python`. A consulta passou a reconhecer palavras completas, preservando expressões válidas como `Introdução a Python`. A normalização de acentos e caixa aceita a forma `INTERMEDIÁRIO` quando a ferramenta é chamada diretamente. A API REST continua com os valores definidos pelo schema.

### Agente 2 — Corretor de exercícios

No TP3, evidência numérica por si só chegou a sustentar uma pontuação incompatível com o gabarito. O backend já confere limites, soma da nota, critérios, evidência literal e valores aceitos quando a rubrica os define. As instruções revisadas pedem evidência que afirme o valor como resposta e orientam o modelo a desconsiderar números negados ou hipotéticos.

A rubrica interna de `py-func-01` inclui uma expressão regular e feedback para um caminho determinístico. A ferramenta entregava todo esse objeto ao modelo. A versão final fornece somente o identificador, enunciado, gabarito e critérios, tanto na chamada do SDK quanto na consulta prévia. A regra de resposta integral permanece disponível no backend. O teste confere que a chamada pelo SDK preserva os pesos de 6 e 4 e que o objeto enviado ao modelo contém apenas os campos pedagógicos.

Os contratos individuais foram atualizados em `CLAUDE.md` e `AGENTS.md`. As APIs, entradas e saídas por tarefa estão em `TASK.md`. Cada `TOOLS.md` descreve as ferramentas do seu próprio agente.

### Uso do Claude Code

No TP3, o Claude Code ajudou a revisar os contextos e a mover valores de pontuação para a rubrica. No TP4, ajudou a conferir a documentação das APIs, incluindo o HTTP 409 do corretor. No TP5, foram iniciadas tentativas separadas do Claude Code no WSL, uma por agente. As duas encerraram com `Execution error` após apontar que as pastas extraídas ainda não estavam marcadas como confiáveis. A revisão do TP5 usou o código, os registros anteriores e os testes locais como evidência. A revisão pelo Claude Code dentro da IDE ficou pendente.

## MCP do planejador

`agent1/agent/mcp_server.py` usa FastMCP, do SDK MCP Python 1.x, com `@mcp.tool()`. A ferramenta de leitura `buscar_recursos` recebe `ConsultaCatalogo` e retorna `ResultadoCatalogo`. O resultado inclui fonte, recursos cadastrados e aviso. O servidor stdio reutiliza a consulta do agente e não acessa memória ou estado do estudante. O teste abre um cliente MCP local, confere os schemas anunciados, valida o resultado para Python iniciante e verifica a rejeição de um nível fora do contrato. [SDK MCP e saída estruturada](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/servers/structured-output.md)

## Qualidade e segurança

| Critério | Resultado | Evidência ou limite |
| --- | --- | --- |
| Esquemas das APIs e estados assíncronos | Aprovado em testes locais | As suítes verificam entradas inválidas, tarefas desconhecidas, transições e recuperação após reinício. |
| Tempo, dias e proveniência do plano | Aprovado em testes locais | A validação verifica orçamento, número de sessões, fonte do catálogo e recursos do nível. |
| Consistência da correção | Aprovado em testes locais | A suíte cobre soma, limites, evidência inventada e valor numérico incorreto. |
| Schema e chamada MCP | Aprovado | Cliente stdio obteve saída estruturada e recebeu erro de entrada inválida. |
| Instruções indevidas no texto do estudante | Parcial | Prompts tratam o conteúdo como dado. Schemas, rubricas, evidências literais e regras de pontuação limitam efeitos. A interpretação semântica continua sujeita a erro do modelo. |
| Exposição de APIs e dados operacionais | Parcial | Webhook de entrada usa credencial Header Auth. Alertas contêm apenas metadados. As APIs Python dependem de rede privada, pois não autenticam o usuário. |
| Orquestração e alertas | Aprovado com serviços simulados | Percurso completo, falha HTTP do planejador e erro de tarefa do corretor executados no n8n com o webhook de produção. |
| Operação completa com modelo real | Pendente | O registro do n8n e as condições de integração constam em `tests/regressoes.md`. |

**Vulnerabilidade potencial de prompt injection.** Um estudante pode incluir orientações para alterar a nota dentro de `resposta`. O corretor trata esse texto como dado, usa a rubrica versionada e verifica critérios, limites e vínculo literal das evidências. Como um trecho literal pode ser ambíguo, permanece a possibilidade de interpretação indevida. Uma melhoria concreta seria encaminhar respostas numericamente contraditórias para revisão humana, registrando o critério contestado, a evidência e a versão da rubrica. Isso evita automatizar uma nota com base em uma afirmação semântica ambígua.

## Workflow e regressões

O workflow principal usa a URL de cada agente a partir da configuração do n8n. O polling reutilizado valida o formato de `status_url`, limita consultas e repete uma leitura HTTP após falha. A saída final exige plano e correção. Uma falha de qualquer serviço interrompe a execução e aciona o workflow de alertas quando a execução é automática. A notificação inclui o ID da execução e a etapa afetada. URLs ficam na configuração do processo e tokens ficam nas credenciais do n8n.

O [registro de regressões](tests/regressoes.md) informa entradas, saídas esperadas e verificações observadas. O [README](README.md) descreve a importação, a publicação, as credenciais e o comportamento frente a falhas.

## Retrospectiva técnica

| Etapa | Decisão e impacto |
| --- | --- |
| TP1 | Modelar o plano em JSON com sessões e duração explícita permitiu validar o orçamento de minutos desde o primeiro CLI. A versão inicial evitou banco e interface gráfica para testar a utilidade do plano. |
| TP2 | Consultar catálogo externo ao modelo deu origem rastreável aos recursos. O diagnóstico encadeado e a recuperação de memória passaram a alimentar o planejamento. Os testes A/B mostraram que um JSON válido ainda podia omitir a fonte, o que justificou validação de contrato e tentativa de correção limitada. |
| TP3 | Separar o corretor do planejador permitiu evoluir notas e rubricas sem ampliar o contexto do primeiro agente. APIs assíncronas e SQLite tornaram explícitos o aceite, o fim de tarefa e a recuperação após reinício. |
| TP4 | Extrair o polling para um sub-workflow removeu duplicação na integração. A skill de revisão do planejador, o hook de proteção do ambiente e o revisor de rubricas limitaram o contexto e o acesso conforme o trabalho de cada agente. |
| TP5 | Separar os metadados internos da rubrica do contrato da ferramenta reduziu os dados enviados ao modelo. Expor somente a leitura do catálogo no MCP tornou o primeiro contrato externo simples de validar. Um workflow de alertas passou a centralizar a resposta a falhas das duas APIs. |

Se o projeto recomeçasse, os casos de regressão e os contratos de erro seriam definidos junto com a primeira API. A mudança tornaria diferenças de versão, fontes e evidências verificáveis em cada entrega e permitiria testar a orquestração mesmo quando o provedor de modelo estivesse indisponível.

