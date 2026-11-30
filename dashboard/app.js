/*
 * Interfaz interactiva de la auditoría.
 * No calcula resultados: dibuja los datos de data.js, generados por
 * scripts/export_dashboard_data.py con el código probado del proyecto.
 */
"use strict";

const DATA = window.DASHBOARD_DATA;
const SVG_NS = "http://www.w3.org/2000/svg";
const PASS = DATA.meta.passing_grade;

// Sin animaciones si el sistema pide reducir movimiento (accesibilidad) o la URL incluye anim=0.
const NO_ANIMATION =
  window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
  new URLSearchParams(window.location.hash.slice(1)).get("anim") === "0";

/* ---------- Utilidades ---------- */

/** Crea un elemento SVG con atributos. */
function svgEl(tag, attrs = {}, parent = null) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
  if (parent) parent.appendChild(el);
  return el;
}

const easeInOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

/**
 * Anima un valor de `from` a `to` llamando a `onFrame(valor)` en cada fotograma.
 * Devuelve una función para cancelar la animación.
 */
function tween(from, to, duration, onFrame, delay = 0) {
  if (NO_ANIMATION) {
    onFrame(to);
    return () => {};
  }
  let frame = null;
  const start = performance.now() + delay;
  const step = (now) => {
    const t = Math.min(1, Math.max(0, (now - start) / duration));
    onFrame(from + (to - from) * easeInOut(t));
    if (t < 1) frame = requestAnimationFrame(step);
  };
  frame = requestAnimationFrame(step);
  return () => cancelAnimationFrame(frame);
}

const formatNumber = (value, decimals = 1) =>
  value.toLocaleString("es-ES", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });

/** Botones de selección única. Llama a onChange(valor) al pulsar. */
function setupSegmented(container, options, initial, onChange) {
  container.innerHTML = "";
  for (const { value, label } of options) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.dataset.value = String(value);
    if (String(value) === String(initial)) button.classList.add("is-active");
    button.addEventListener("click", () => {
      container.querySelectorAll("button").forEach((b) => b.classList.remove("is-active"));
      button.classList.add("is-active");
      onChange(value);
    });
    container.appendChild(button);
  }
}

/* ---------- Pestañas ---------- */

function showTab(name) {
  document.querySelectorAll(".tab").forEach((t) => {
    const active = t.dataset.tab === name;
    t.classList.toggle("is-active", active);
    t.setAttribute("aria-selected", String(active));
  });
  document.querySelectorAll(".panel").forEach((panel) => {
    panel.hidden = panel.id !== `tab-${name}`;
  });
}

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => showTab(tab.dataset.tab));
});

/**
 * Lee opciones de la URL, por ejemplo: index.html#tab=classroom&school=MS&step=4
 * Útil para abrir la presentación directamente en un paso concreto.
 */
const URL_OPTIONS = new URLSearchParams(window.location.hash.slice(1));

/* =====================================================================
 * 1. UNA CLASE PASO A PASO
 * ===================================================================== */

const COLORS = {
  neutral: "#5f7fa6",
  same: "#8a94a6",
  up: "#2e8b57",
  down1: "#e08e0b",
  down2: "#c0392b",
};

const STEPS = [
  {
    title: "La nota del profesor",
    text: "Cada punto es un estudiante de una clase de 30. El profesor propone la nota que cree " +
      "que habría sacado en el examen. Los profesores suelen ser optimistas: en la simulación, " +
      "de media, +1 punto.",
  },
  {
    title: "El ranking y el historial del colegio",
    text: "El algoritmo ordena a los estudiantes según el profesor (mejor a la izquierda) y mira " +
      "las notas que sacó el colegio en años anteriores (barras de la derecha). " +
      "Nadie podrá superar la nota máxima histórica del colegio.",
  },
  {
    title: "El algoritmo asigna la nota",
    text: "Cada estudiante recibe la nota histórica que corresponde a su puesto en el ranking. " +
      "El círculo gris marca la nota del profesor; la línea muestra cuánto cambió. " +
      "En clases de más de 15 alumnos, la nota del profesor no cuenta.",
  },
  {
    title: "¿Qué habría sacado de verdad?",
    text: "El rombo es la nota final real (G3). Un anillo rojo marca un suspenso injusto: " +
      "aprobaba en la realidad, pero el algoritmo lo suspende. Es el daño más grave: " +
      "puede costar un curso o una plaza universitaria.",
  },
  {
    title: "Supervisión humana: la apelación",
    text: "Política D: quien pierde 2 puntos o más respecto al profesor puede apelar, y una " +
      "revisión humana le devuelve la nota del profesor. Aquí apelan todos los que pueden. " +
      "En la realidad, no todas las familias saben o pueden apelar (ver el explorador).",
  },
];

const classroom = {
  svg: document.getElementById("classroom-svg"),
  school: "GP",
  step: 0,
  students: [], // { data, circle, ghost, line, diamond, ring, y }
  cancels: [],
};

const PLOT = { left: 56, right: 690, top: 28, bottom: 410 };
const yScale = (grade) => PLOT.bottom - (grade / 20) * (PLOT.bottom - PLOT.top);

function changeColor(student) {
  const diff = student.assigned - student.teacher;
  if (diff <= -2) return COLORS.down2;
  if (diff === -1) return COLORS.down1;
  if (diff > 0) return COLORS.up;
  return COLORS.same;
}

function finalGrade(student, step) {
  if (step < 2) return student.teacher;
  if (step === 4 && student.teacher - student.assigned >= 2) return student.teacher;
  return student.assigned;
}

function drawClassroomBase() {
  const svg = classroom.svg;
  svg.innerHTML = "";
  const info = DATA.classrooms[classroom.school];
  const n = info.students.length;
  const xStep = (PLOT.right - PLOT.left) / n;

  // Ejes y cuadrícula.
  const axis = svgEl("g", { class: "axis" }, svg);
  for (let g = 0; g <= 20; g += 2) {
    svgEl("line", { x1: PLOT.left, x2: PLOT.right, y1: yScale(g), y2: yScale(g), class: "gridline" }, axis);
    svgEl("text", { x: PLOT.left - 10, y: yScale(g) + 4, "text-anchor": "end" }, axis).textContent = g;
  }
  const yTitle = svgEl("text", { x: 14, y: (PLOT.top + PLOT.bottom) / 2, transform: `rotate(-90 14 ${(PLOT.top + PLOT.bottom) / 2})`, "text-anchor": "middle" }, axis);
  yTitle.textContent = "Nota (0-20)";
  svgEl("text", { x: PLOT.left, y: PLOT.bottom + 26 }, axis).textContent = "← mejor según el profesor";
  svgEl("text", { x: PLOT.right, y: PLOT.bottom + 26, "text-anchor": "end" }, axis).textContent = "peor según el profesor →";

  // Línea de aprobado.
  svgEl("line", { x1: PLOT.left, x2: PLOT.right, y1: yScale(PASS), y2: yScale(PASS), class: "pass-line" }, svg);
  svgEl("text", { x: PLOT.right - 4, y: yScale(PASS) - 6, "text-anchor": "end", class: "pass-label" }, svg)
    .textContent = "Aprobado (10)";

  // Historial del colegio (histograma horizontal a la derecha).
  const hist = svgEl("g", { id: "history", opacity: 0 }, svg);
  const maxCount = Math.max(...info.history_counts);
  const histLeft = 730;
  const histWidth = 140;
  svgEl("text", { x: histLeft, y: PLOT.top - 10, class: "pass-label", fill: "#1d2433", style: "fill:#1d2433" }, hist)
    .textContent = "Historial del colegio";
  info.history_counts.forEach((count, grade) => {
    if (!count) return;
    const barH = Math.max(3, ((PLOT.bottom - PLOT.top) / 20) * 0.7);
    svgEl("rect", {
      x: histLeft, y: yScale(grade) - barH / 2, height: barH,
      width: (count / maxCount) * histWidth, rx: 2, fill: "#b8c4d6",
    }, hist);
  });
  svgEl("line", {
    x1: PLOT.left, x2: histLeft + histWidth, y1: yScale(info.history_max), y2: yScale(info.history_max),
    stroke: "#1f4e79", "stroke-width": 1.5, "stroke-dasharray": "2 3",
  }, hist);
  svgEl("text", { x: histLeft, y: yScale(info.history_max) - 6, style: "font-size:12px;fill:#1f4e79;font-weight:600" }, hist)
    .textContent = `Máximo histórico: ${info.history_max}`;

  // Estudiantes.
  classroom.students = info.students.map((student, i) => {
    const x = PLOT.left + xStep * (i + 0.5);
    const y = yScale(student.teacher);
    const group = svgEl("g", {}, svg);
    const line = svgEl("line", { x1: x, x2: x, y1: y, y2: y, stroke: "#c9c6bc", "stroke-width": 2 }, group);
    const ghost = svgEl("circle", { cx: x, cy: y, r: 6, fill: "none", stroke: "#a9a39a", "stroke-width": 1.5, opacity: 0 }, group);
    const ring = svgEl("circle", { cx: x, cy: y, r: 12, fill: "none", stroke: COLORS.down2, "stroke-width": 2.5, opacity: 0 }, group);
    const circle = svgEl("circle", { cx: x, cy: y, r: 7, fill: COLORS.neutral }, group);
    const ry = yScale(student.real);
    const diamond = svgEl("rect", {
      x: x - 5, y: ry - 5, width: 10, height: 10, fill: "#1d2433",
      transform: `rotate(45 ${x} ${ry})`, opacity: 0,
    }, group);
    const title = svgEl("title", {}, circle);
    title.textContent = `Puesto ${student.rank}: profesor ${student.teacher}, ` +
      `algoritmo ${student.assigned}, real ${student.real}` +
      `${student.rural ? " · rural" : ""}${student.low_parent_education ? " · padres sin secundaria" : ""}`;
    return { data: student, circle, ghost, line, ring, diamond, y };
  });
}

function renderClassroom(animate = true) {
  const step = classroom.step;
  classroom.cancels.forEach((cancel) => cancel());
  classroom.cancels = [];

  document.getElementById("history").setAttribute("opacity", step >= 1 ? 1 : 0);

  classroom.students.forEach((s, i) => {
    const target = yScale(finalGrade(s.data, step));
    const recoveredByAppeal = step === 4 && s.data.teacher - s.data.assigned >= 2;
    let color = changeColor(s.data);
    if (step < 2) color = COLORS.neutral;
    if (recoveredByAppeal) color = COLORS.up;
    s.circle.setAttribute("fill", color);
    s.ghost.setAttribute("opacity", step >= 2 ? 1 : 0);
    s.diamond.setAttribute("opacity", step >= 3 ? 1 : 0);

    const final = finalGrade(s.data, step);
    const unfair = step >= 3 && s.data.real >= PASS && final < PASS;
    s.ring.setAttribute("opacity", unfair ? 1 : 0);

    const apply = (y) => {
      s.y = y;
      s.circle.setAttribute("cy", y);
      s.ring.setAttribute("cy", y);
      s.line.setAttribute("y2", y);
    };
    if (animate && Math.abs(s.y - target) > 0.5) {
      classroom.cancels.push(tween(s.y, target, 900, apply, i * 25));
    } else {
      apply(target);
    }
  });

  // Texto del paso.
  const info = STEPS[step];
  document.getElementById("step-number").textContent = `Paso ${step + 1} de ${STEPS.length}`;
  document.getElementById("step-title").textContent = info.title;
  document.getElementById("step-text").textContent = info.text;
  document.getElementById("step-prev").disabled = step === 0;
  const next = document.getElementById("step-next");
  next.textContent = step === STEPS.length - 1 ? "Volver a empezar ↺" : "Siguiente →";
  document.getElementById("step-indicator").innerHTML = STEPS
    .map((_, i) => `<span class="step-dot${i === step ? " is-active" : ""}"></span>`).join("");

  renderCounters(step);
  renderClassroomLegend(step);
}

function renderCounters(step) {
  const students = DATA.classrooms[classroom.school].students;
  const n = students.length;
  const counters = [];
  const mean = (values) => values.reduce((a, b) => a + b, 0) / values.length;

  if (step < 2) {
    counters.push({ value: formatNumber(mean(students.map((s) => s.teacher))), label: "nota media propuesta por el profesor" });
    counters.push({ value: students.filter((s) => s.teacher >= PASS).length + ` de ${n}`, label: "aprueban según el profesor", cls: "ok" });
  }
  if (step >= 2) {
    const down = students.filter((s) => s.assigned < s.teacher).length;
    const down2 = students.filter((s) => s.teacher - s.assigned >= 2).length;
    counters.push({ value: `${down} de ${n}`, label: "rebajados respecto al profesor", cls: "warn" });
    counters.push({ value: `${down2}`, label: "rebajados 2 puntos o más (pueden apelar)", cls: "danger" });
  }
  if (step >= 3) {
    const unfair = students.filter((s) => s.real >= PASS && finalGrade(s, step) < PASS).length;
    counters.push({
      value: `${unfair}`, cls: "danger",
      label: step === 4 ? "suspensos injustos tras la apelación" : "suspensos injustos (aprobaban y se les suspende)",
    });
  }
  document.getElementById("counters").innerHTML = counters.map((c) =>
    `<div class="counter ${c.cls || ""}"><div class="value">${c.value}</div><div class="label">${c.label}</div></div>`,
  ).join("");
}

function renderClassroomLegend(step) {
  const items = step < 2
    ? [["round", COLORS.neutral, "Nota del profesor"]]
    : [
      ["round", COLORS.down2, "Rebajado 2+ puntos"],
      ["round", COLORS.down1, "Rebajado 1 punto"],
      ["round", COLORS.same, "Sin cambio"],
      ["round", COLORS.up, step === 4 ? "Subido / recuperado por apelación" : "Subido"],
    ];
  if (step >= 2) items.push(["ghost", "#a9a39a", "Nota del profesor"]);
  if (step >= 3) items.push(["diamond", "#1d2433", "Nota real (G3)"], ["ring", COLORS.down2, "Suspenso injusto"]);
  document.getElementById("classroom-legend").innerHTML = items.map(([shape, color, label]) => {
    const style = shape === "ghost" || shape === "ring"
      ? `border:2px solid ${color};background:transparent`
      : `background:${color}${shape === "diamond" ? ";transform:rotate(45deg) scale(.8)" : ""}`;
    const cls = shape === "diamond" ? "swatch" : "swatch round";
    return `<span class="legend-item"><span class="${cls}" style="${style}"></span>${label}</span>`;
  }).join("");
}

function setupClassroom() {
  setupSegmented(document.getElementById("school-select"),
    [{ value: "GP", label: "Gabriel Pereira (GP)" }, { value: "MS", label: "Mousinho da Silveira (MS)" }],
    classroom.school,
    (school) => {
      classroom.school = school;
      drawClassroomBase();
      renderClassroom(false);
      updateClassroomNote();
    });
  document.getElementById("step-next").addEventListener("click", () => {
    classroom.step = (classroom.step + 1) % STEPS.length;
    renderClassroom(true);
  });
  document.getElementById("step-prev").addEventListener("click", () => {
    classroom.step = Math.max(0, classroom.step - 1);
    renderClassroom(true);
  });
  drawClassroomBase();
  renderClassroom(false);
  updateClassroomNote();
}

function updateClassroomNote() {
  const info = DATA.classrooms[classroom.school];
  document.getElementById("classroom-note").textContent =
    `Clase simulada ${info.class_id} (${info.class_size} estudiantes, semilla ${DATA.classrooms.seed}). ` +
    "Es un ejemplo ilustrativo de una sola clase; las conclusiones se basan en 30 simulaciones completas " +
    "(ver el explorador). Pasa el ratón sobre un punto para ver sus notas.";
}

/* =====================================================================
 * 2. EXPLORADOR DE ESCENARIOS
 * ===================================================================== */

const POLICIES = [
  { key: "A_ofqual", label: "A: Ofqual", color: "#c0392b" },
  { key: "B_blend", label: "B: Mezcla 50/50", color: "#e08e0b" },
  { key: "C_teacher", label: "C: Solo profesor", color: "#2a9d8f" },
  { key: "D_appeal_equal", label: "D: Apelación igual", color: "#1f4e79" },
  { key: "D_appeal_unequal", label: "D: Apelación desigual", color: "#7b5ea7" },
];

const METRICS = {
  unfair_fail_rate: { label: "Suspensos injustos", unit: "%", scale: 100, decimals: 1,
    description: "% de estudiantes que aprobaban (según G3) y la política suspende." },
  downgrade_rate: { label: "Rebajados respecto al profesor", unit: "%", scale: 100, decimals: 1,
    description: "% de estudiantes cuya nota final es menor que la propuesta por el profesor." },
  bias: { label: "Sesgo medio (asignada − real)", unit: " pts", scale: 1, decimals: 2,
    description: "Positivo: la política da más nota de la real; negativo: da menos." },
  mae: { label: "Error medio (MAE)", unit: " pts", scale: 1, decimals: 2,
    description: "Diferencia media, en puntos, entre la nota asignada y la real." },
};

const VARIABLES = {
  school: { label: "Colegio", groups: { GP: "Gabriel Pereira", MS: "Mousinho da Silveira" } },
  address: { label: "Zona", groups: { U: "Urbana", R: "Rural" } },
  parent_education: { label: "Educación de los padres", groups: { high: "Secundaria o más", low: "Sin secundaria" } },
  sex: { label: "Sexo", groups: { F: "Mujeres", M: "Hombres" } },
  class_size_group: { label: "Tamaño de clase", groups: { small: "Clase ≤ 15", large: "Clase > 15" } },
};

const CLASS_LABELS = { small: "Pequeñas", mixed: "Mixtas", large: "Grandes" };

const explorer = {
  svg: document.getElementById("explorer-svg"),
  optimism: 1,
  classes: "mixed",
  appeal: 0.4,
  metric: "unfair_fail_rate",
  variable: "school",
  bars: new Map(), // clave "grupo|política" -> { rect, label, value }
};

const EX = { left: 60, right: 880, top: 20, bottom: 360 };

function scenarioTable() {
  const key = `opt${explorer.optimism}|${explorer.classes}|app${explorer.appeal}`;
  return DATA.scenarios[key];
}

/** Escala fija por métrica (máximo entre todos los escenarios) para comparar al cambiar supuestos. */
function metricDomain(metric) {
  let min = 0;
  let max = 0;
  for (const table of Object.values(DATA.scenarios)) {
    for (const byVariable of Object.values(table)) {
      for (const byGroup of Object.values(byVariable)) {
        for (const values of Object.values(byGroup)) {
          const v = values[metric];
          if (v === null || Number.isNaN(v)) continue;
          min = Math.min(min, v);
          max = Math.max(max, v);
        }
      }
    }
  }
  return [min, max * 1.08];
}

function drawExplorer() {
  const svg = explorer.svg;
  svg.innerHTML = "";
  explorer.bars.clear();
  const metric = METRICS[explorer.metric];
  const variable = VARIABLES[explorer.variable];
  const groups = [["all", "Todos"], ...Object.entries(variable.groups)];
  const [dMin, dMax] = metricDomain(explorer.metric);
  const y = (v) => EX.bottom - ((v - dMin) / (dMax - dMin)) * (EX.bottom - EX.top);
  explorer.y = y;

  // Cuadrícula y eje.
  const axis = svgEl("g", { class: "axis" }, svg);
  const ticks = 5;
  for (let i = 0; i <= ticks; i++) {
    const v = dMin + ((dMax - dMin) * i) / ticks;
    svgEl("line", { x1: EX.left, x2: EX.right, y1: y(v), y2: y(v), class: "gridline" }, axis);
    svgEl("text", { x: EX.left - 8, y: y(v) + 4, "text-anchor": "end" }, axis)
      .textContent = formatNumber(v * metric.scale, metric.scale === 100 ? 0 : 1) + (metric.unit === "%" ? "%" : "");
  }
  svgEl("line", { x1: EX.left, x2: EX.right, y1: y(0), y2: y(0), stroke: "#8a8a8a" }, svg);

  const groupWidth = (EX.right - EX.left) / groups.length;
  const barWidth = Math.min(30, (groupWidth * 0.8) / POLICIES.length);
  groups.forEach(([groupKey, groupLabel], gi) => {
    const center = EX.left + groupWidth * (gi + 0.5);
    if (gi > 0) {
      svgEl("line", { x1: EX.left + groupWidth * gi, x2: EX.left + groupWidth * gi, y1: EX.top, y2: EX.bottom + 40, stroke: "#eeece5" }, svg);
    }
    svgEl("text", { x: center, y: EX.bottom + 28, "text-anchor": "middle", style: `font-size:14px;font-weight:${gi ? 600 : 400};fill:#1d2433` }, svg)
      .textContent = groupLabel;
    POLICIES.forEach((policy, pi) => {
      const x = center + (pi - (POLICIES.length - 1) / 2) * barWidth - barWidth / 2 + 1;
      const rect = svgEl("rect", { x, width: barWidth - 2, y: y(0), height: 0, fill: policy.color, rx: 3, opacity: gi ? 1 : 0.55 }, svg);
      const label = svgEl("text", { x: x + (barWidth - 2) / 2, y: y(0) - 4, "text-anchor": "middle", style: "font-size:10px;fill:#384152" }, svg);
      const title = svgEl("title", {}, rect);
      explorer.bars.set(`${groupKey}|${policy.key}`, { rect, label, title, value: 0, policy, groupLabel });
    });
  });

  document.getElementById("explorer-legend").innerHTML = POLICIES.map((p) =>
    `<span class="legend-item"><span class="swatch" style="background:${p.color}"></span>${p.label}</span>`,
  ).join("");
}

function updateExplorer() {
  const table = scenarioTable();
  const metric = METRICS[explorer.metric];
  const variable = VARIABLES[explorer.variable];
  const y = explorer.y;

  for (const [key, bar] of explorer.bars) {
    const [groupKey, policyKey] = key.split("|");
    const source = groupKey === "all" ? table[policyKey].all.all : table[policyKey][explorer.variable][groupKey];
    const target = source[explorer.metric] ?? 0;
    // Parte del valor que se ve en pantalla (puede estar a mitad de una animación).
    const from = bar.shown ?? bar.value;
    bar.value = target;
    bar.title.textContent = `${bar.policy.label} · ${bar.groupLabel}: ${formatNumber(target * metric.scale, metric.decimals)}${metric.unit}`;
    if (bar.cancel) bar.cancel(); // Si se cambia rápido, se interrumpe la animación anterior.
    bar.cancel = tween(from, target, 600, (v) => {
      bar.shown = v;
      const top = Math.min(y(v), y(0));
      bar.rect.setAttribute("y", top);
      bar.rect.setAttribute("height", Math.abs(y(v) - y(0)));
      bar.label.setAttribute("y", v >= 0 ? y(v) - 4 : y(v) + 12);
      bar.label.textContent = formatNumber(v * metric.scale, metric.scale === 100 ? 1 : 2);
    });
  }

  document.getElementById("explorer-title").textContent = `${metric.label} por ${variable.label.toLowerCase()}`;
  document.getElementById("explorer-subtitle").textContent =
    `${metric.description} Media de ${DATA.meta.n_seeds} simulaciones. ` +
    `Optimismo +${explorer.optimism} · clases ${CLASS_LABELS[explorer.classes].toLowerCase()} · ` +
    `apelan ${Math.round(explorer.appeal * 100)} % de las familias sin secundaria.`;
  renderGapTable(table, metric, variable);
}

function renderGapTable(table, metric, variable) {
  const [g1, g2] = Object.keys(variable.groups);
  const rows = POLICIES.map((p) => {
    const a = table[p.key][explorer.variable][g1][explorer.metric];
    const b = table[p.key][explorer.variable][g2][explorer.metric];
    return { policy: p, a, b, gap: b - a };
  });
  const maxGap = Math.max(...rows.map((r) => Math.abs(r.gap)), 1e-9);
  const fmt = (v) => formatNumber(v * metric.scale, metric.decimals) + metric.unit;
  document.getElementById("gap-table").innerHTML = `
    <table>
      <thead><tr><th>Política</th><th>${variable.groups[g1]}</th><th>${variable.groups[g2]}</th><th>Brecha (${variable.groups[g2]} − ${variable.groups[g1]})</th></tr></thead>
      <tbody>${rows.map((r) => `
        <tr>
          <td><span class="swatch" style="background:${r.policy.color}"></span> ${r.policy.label}</td>
          <td>${fmt(r.a)}</td><td>${fmt(r.b)}</td>
          <td>${r.gap >= 0 ? "+" : ""}${fmt(r.gap)}<span class="gap-bar" style="width:${(Math.abs(r.gap) / maxGap) * 80}px"></span></td>
        </tr>`).join("")}
      </tbody>
    </table>`;
}

function setupExplorer() {
  const { options } = DATA;
  setupSegmented(document.getElementById("optimism-select"),
    options.optimism.map((v) => ({ value: v, label: v === 0 ? "0" : `+${v}` })), explorer.optimism,
    (v) => { explorer.optimism = v; updateExplorer(); });
  setupSegmented(document.getElementById("classes-select"),
    options.class_sizes.map((v) => ({ value: v, label: CLASS_LABELS[v] })), explorer.classes,
    (v) => { explorer.classes = v; updateExplorer(); });
  setupSegmented(document.getElementById("appeal-select"),
    options.appeal_low.map((v) => ({ value: v, label: `${Math.round(v * 100)} %` })), explorer.appeal,
    (v) => { explorer.appeal = v; updateExplorer(); });
  setupSegmented(document.getElementById("metric-select"),
    Object.entries(METRICS).map(([value, m]) => ({ value, label: m.label })), explorer.metric,
    (v) => { explorer.metric = v; drawExplorer(); updateExplorer(); });
  setupSegmented(document.getElementById("variable-select"),
    Object.entries(VARIABLES).map(([value, v]) => ({ value, label: v.label })), explorer.variable,
    (v) => { explorer.variable = v; drawExplorer(); updateExplorer(); });
  drawExplorer();
  updateExplorer();
}

/* ---------- Inicio ---------- */

if (!DATA) {
  document.querySelector("main").innerHTML =
    "<p class='card'>No se encontró data.js. Ejecuta scripts/export_dashboard_data.py.</p>";
} else {
  if (["GP", "MS"].includes(URL_OPTIONS.get("school"))) classroom.school = URL_OPTIONS.get("school");
  const requestedStep = Number(URL_OPTIONS.get("step"));
  if (requestedStep >= 1 && requestedStep <= STEPS.length) classroom.step = requestedStep - 1;
  setupClassroom();
  setupExplorer();
  if (["classroom", "explorer", "takeaways"].includes(URL_OPTIONS.get("tab"))) showTab(URL_OPTIONS.get("tab"));
  document.getElementById("footer-meta").textContent =
    ` Cada escenario es la media de ${DATA.meta.n_seeds} simulaciones.`;
}
