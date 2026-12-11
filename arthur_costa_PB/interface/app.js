const byId = (id) => document.getElementById(id);
const tabKeys = ["plan", "grade"];
const student = "web-" + crypto.randomUUID();
const pending = new Map();

function activateTab(key, focus = false) {
  for (const name of tabKeys) {
    const active = name === key;
    const tab = byId("tab-" + name);
    tab.setAttribute("aria-selected", String(active));
    tab.tabIndex = active ? 0 : -1;
    byId("panel-" + name).hidden = !active;
    if (active && focus) tab.focus();
  }
}

for (const key of tabKeys) {
  const tab = byId("tab-" + key);
  tab.addEventListener("click", () => activateTab(key));
  tab.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    event.preventDefault();
    const next = event.key === "Home" ? "plan" : event.key === "End" ? "grade"
      : tabKeys.find((name) => name !== key);
    activateTab(next, true);
  });
}

function element(tag, content, className) {
  const node = document.createElement(tag);
  node.textContent = content;
  if (className) node.className = className;
  return node;
}

function status(key, message, error = false) {
  const node = byId(key + "-status");
  node.textContent = message;
  node.dataset.error = String(error);
  node.hidden = !message;
}

async function request(path, payload) {
  const response = await fetch(path, {
    method: payload ? "POST" : "GET",
    headers: payload ? {"Content-Type": "application/json"} : {},
    body: payload ? JSON.stringify(payload) : undefined,
    signal: AbortSignal.timeout(12000)
  });
  const data = await response.json();
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : null;
    throw new Error(detail || "Confira os dados enviados e tente novamente.");
  }
  return data;
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function execute(form, key, agent, payload, render) {
  const button = form.querySelector("button");
  const previous = pending.get(key);
  button.disabled = true;
  status(key, previous ? "Retomando a consulta…" : "Enviando solicitação…");
  try {
    if (!previous) {
      const accepted = await request("/api/" + agent + "/run", payload);
      if (!/^[a-f0-9]{32}$/.test(accepted.task_id)) {
        throw new Error("O agente devolveu um identificador inválido.");
      }
      pending.set(key, accepted.task_id);
    }
    const deadline = Date.now() + 250000;
    while (Date.now() < deadline) {
      status(key, "Aguardando o " + agent + "…");
      const task = await request("/api/" + agent + "/status/" + pending.get(key));
      if (task.status === "done") {
        pending.delete(key);
        render(task.result);
        status(key, "Concluído.");
        return;
      }
      if (task.status !== "pending") {
        pending.delete(key);
        throw new Error(task.error?.message || "O agente não concluiu a tarefa.");
      }
      await wait(1400);
    }
    throw new Error("A tarefa continua pendente. Clique em Retomar consulta para acompanhar.");
  } catch (error) {
    status(key, error.message || "Falha ao comunicar com o serviço.", true);
  } finally {
    button.disabled = false;
    button.textContent = pending.has(key) ? "Retomar consulta"
      : key === "plan" ? "Gerar plano" : "Corrigir resposta";
  }
}

function addList(parent, title, values) {
  if (!values?.length) return;
  parent.append(element("h3", title));
  const list = element("ul", "");
  for (const value of values) list.append(element("li", value));
  parent.append(list);
}

function renderPlan(plan) {
  const output = byId("plan-output");
  output.classList.remove("empty");
  output.replaceChildren(
    element("p", plan.sessoes.length + " dia(s) · " + plan.tempo_total_planejado_minutos + " min", "summary"),
    element("p", plan.objetivo)
  );
  for (const session of plan.sessoes) {
    const row = element("article", "", "item");
    row.append(
      element("h3", "Dia " + session.dia + " · " + session.topico),
      element("p", session.atividade),
      element("p", session.duracao_minutos + " min · Recurso " + session.recurso_id, "meta")
    );
    output.append(row);
  }
  addList(output, "Fontes", plan.fontes);
  addList(output, "Contexto utilizado", plan.contexto_anterior_utilizado);
  const next = element("button", "Ir para o exercício", "primary");
  next.type = "button";
  next.addEventListener("click", () => activateTab("grade", true));
  output.append(next);
}

function renderGrade(grade) {
  const output = byId("grade-output");
  output.classList.remove("empty");
  output.replaceChildren(element("p", grade.nota + " / " + grade.nota_maxima, "score"));
  for (const criterion of grade.criterios) {
    const row = element("article", "", "item");
    row.append(
      element("h3", criterion.criterio_id + " · " + criterion.pontos + " ponto(s)"),
      element("p", criterion.feedback)
    );
    if (criterion.evidencia && criterion.evidencia !== "SEM_EVIDENCIA") {
      row.append(element("p", "Evidência: " + criterion.evidencia, "meta"));
    }
    output.append(row);
  }
  addList(output, "Pontos fortes", grade.pontos_fortes);
  addList(output, "O que melhorar", grade.melhorias);
  output.append(
    element("h3", "Próximo passo"),
    element("p", grade.proximo_passo),
    element("p", "Fonte: " + grade.fonte_rubrica, "meta")
  );
}

const planForm = byId("plan-form");
planForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(planForm));
  const minutos = Number(values.minutos);
  const dias = Number(values.dias);
  if (!pending.has("plan") && (!values.assunto.trim() || minutos < dias)) {
    status("plan", "Informe o assunto e reserve pelo menos um minuto por dia.", true);
    return;
  }
  execute(planForm, "plan", "planejador", {
    usuario: student, sessao: "web", assunto: values.assunto.trim(), nivel: values.nivel,
    minutos, dias, mensagem: values.mensagem.trim() || "Crie meu plano de estudos."
  }, renderPlan);
});

const gradeForm = byId("grade-form");
gradeForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(gradeForm));
  if (!pending.has("grade") && !values.resposta.trim()) {
    status("grade", "Escreva uma resposta antes de enviar.", true);
    return;
  }
  execute(gradeForm, "grade", "corretor", {
    usuario: student, exercicio_id: values.exercicio_id, resposta: values.resposta.trim()
  }, renderGrade);
});

async function loadExercises() {
  const select = byId("exercise");
  const prompt = byId("prompt");
  try {
    const exercises = await request("/api/exercicios");
    if (!exercises.length) throw new Error("Nenhum exercício cadastrado.");
    for (const exercise of exercises) {
      const option = element("option", exercise.id);
      option.value = exercise.id;
      select.add(option);
    }
    const showPrompt = () => {
      prompt.textContent = exercises.find((exercise) => exercise.id === select.value).enunciado;
    };
    select.addEventListener("change", showPrompt);
    showPrompt();
    select.disabled = false;
    gradeForm.querySelector("button").disabled = false;
  } catch (error) {
    prompt.textContent = "Não foi possível carregar os exercícios. Recarregue a página para tentar novamente.";
  }
}

loadExercises();
