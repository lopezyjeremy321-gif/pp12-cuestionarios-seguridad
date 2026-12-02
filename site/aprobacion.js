// Demo de aprobación humana por respuesta. Lee las propuestas reales del asistente (cuestionario SQ, 150 preguntas),
// deja aprobar, editar o rechazar cada una, guarda el historial en este navegador (localStorage) y exporta un CSV con las
// respuestas aprobadas y la biblioteca de respuestas aprobadas en JSON. No envía nada a ningún servidor.
// aplicarDecision, resumen y textoComentario repiten cuestionario/aprobacion.py y exportar.py (los tests comparan con node).
"use strict";
const PP12 = {
  RESPUESTAS: ["Yes", "Partial", "No", "N/A"],
  aplicarDecision(prop, accion, cambios) {
    cambios = cambios || {};
    if (!["approve", "edit", "reject"].includes(accion)) throw new Error("acción desconocida");
    const p = Object.assign({}, prop);
    if (accion === "approve") {
      if (!p.respuesta) throw new Error("sin respuesta: hay que editarla antes de aprobar");
      p.estado = "approved";
    } else if (accion === "edit") {
      const r = cambios.respuesta || "";
      if (!PP12.RESPUESTAS.includes(r)) throw new Error("respuesta no válida");
      const expl = (cambios.explicacion || "").trim();
      if (!expl) throw new Error("falta la explicación");
      const nota = (cambios.nota_evidencia || "").trim();
      if (r === "Yes" && !(p.citas && p.citas.length) && !nota) throw new Error("un Yes sin cita necesita una nota de evidencia del dueño");
      p.respuesta = r;
      p.explicacion = expl;
      p.estado = "edited";
      if (nota) p.nota_evidencia = nota;
    } else {
      p.estado = "rejected";
    }
    return p;
  },
  resumen(props) {
    const out = { total: props.length, pending: 0, approved: 0, edited: 0, rejected: 0, listas_para_exportar: 0 };
    for (const p of props) out[p.estado || "pending"] += 1;
    out.listas_para_exportar = out.approved + out.edited;
    return out;
  },
  textoComentario(p) {
    const cita = p.cita_texto ? ` Source: ${p.cita_texto}.` : "";
    const ev = p.evidencias && p.evidencias.length ? " Evidence: " + p.evidencias.map((e) => `${e.id} ${e.title}`).join("; ") + "." : "";
    const nota = p.nota_evidencia ? ` Owner note: ${p.nota_evidencia}.` : "";
    const pref = ["approved", "edited"].includes(p.estado) ? "" : "DRAFT — pending owner approval. ";
    return `${pref}${p.explicacion}${cita}${ev}${nota}`.trim();
  },
};
if (typeof module !== "undefined") module.exports = PP12;

if (typeof document !== "undefined") {
  const raiz = document.getElementById("demo");
  if (raiz) iniciar(raiz);
}

function iniciar(raiz) {
  const T = JSON.parse(document.getElementById("textos-demo").textContent);
  const CLAVE = "pp12-demo-v1";
  let props = [];
  let historial = {};
  let filtro = "todas";
  const lista = document.getElementById("lista");
  const cont = document.getElementById("contadores");
  const leerGuardado = () => {
    try { return JSON.parse(localStorage.getItem(CLAVE) || "{}"); } catch (e) { return {}; }
  };
  const guardar = () => {
    try {
      const estado = {};
      for (const p of props) if (p.estado !== "pending") estado[p.id] = { estado: p.estado, respuesta: p.respuesta, explicacion: p.explicacion, nota_evidencia: p.nota_evidencia || "" };
      localStorage.setItem(CLAVE, JSON.stringify({ estado, historial }));
    } catch (e) { /* sin almacenamiento: la demo sigue funcionando en memoria */ }
  };
  const el = (tag, attrs, ...hijos) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") n.className = v; else if (k.startsWith("data-")) n.setAttribute(k, v); else n[k] = v;
    }
    for (const h of hijos) if (h !== null && h !== undefined) n.append(h);
    return n;
  };
  const pintarContadores = () => {
    const r = PP12.resumen(props);
    cont.textContent = T.contadores.replace("{a}", r.approved).replace("{e}", r.edited).replace("{r}", r.rejected).replace("{p}", r.pending).replace("{t}", r.total);
  };
  const visible = (p) => filtro === "todas" || (filtro === "revision" && p.revision) || (filtro === "dueno" && !p.respuesta) || (filtro === "pendientes" && p.estado === "pending");
  const decidir = (p, accion, cambios) => {
    const nueva = PP12.aplicarDecision(p, accion, cambios);
    const i = props.findIndex((x) => x.id === p.id);
    props[i] = nueva;
    (historial[p.id] = historial[p.id] || []).push({ ts: new Date().toISOString().slice(0, 19).replace("T", " "), accion, antes: p.respuesta || "—", despues: nueva.respuesta || "—" });
    guardar();
    return nueva;
  };
  const tarjeta = (p) => {
    const li = el("li", { class: `item ${p.estado}`, id: `q-${p.id}` });
    const badge = el("span", { class: `badge r-${(p.respuesta || "owner").toLowerCase()}` }, p.respuesta || T.dueno);
    li.append(el("p", { class: "qid" }, `${p.id} · ${p.dominio}`), el("p", { class: "q" }, p.pregunta),
      el("div", { class: "prop" }, badge, el("span", { class: `conf c-${p.confianza}` }, `${T.confianza}: ${T.conf[p.confianza]}`),
        el("span", { class: "est" }, `${T.estado}: ${T.estados[p.estado]}`)));
    li.append(el("p", { class: "expl" }, p.explicacion));
    if (p.cita_texto) li.append(el("p", { class: "cita" }, `${T.cita}: ${p.cita_texto}`));
    if (p.evidencias && p.evidencias.length) li.append(el("p", { class: "evid" }, `${T.evidencia}: ` + p.evidencias.map((e) => `${e.id} ${e.title}`).join(" · ")));
    if (p.nota_evidencia) li.append(el("p", { class: "evid" }, `${T.nota}: ${p.nota_evidencia}`));
    if (p.motivos && p.motivos.length) li.append(el("p", { class: "motivo" }, `${T.revisar}: ` + p.motivos.map((m) => T.motivos[m] || m).join(" · ")));
    const err = el("p", { class: "error", role: "alert" });
    const acciones = el("div", { class: "acciones-item" });
    const bA = el("button", { type: "button", class: "btn ok", textContent: T.aprobar });
    const bE = el("button", { type: "button", class: "btn", textContent: T.editar });
    const bR = el("button", { type: "button", class: "btn no", textContent: T.rechazar });
    bA.setAttribute("aria-label", `${T.aprobar} ${p.id}`);
    bE.setAttribute("aria-label", `${T.editar} ${p.id}`);
    bR.setAttribute("aria-label", `${T.rechazar} ${p.id}`);
    if (!p.respuesta) bA.disabled = true;
    acciones.append(bA, bE, bR);
    li.append(acciones, err);
    const rehacer = (nueva) => { const n = tarjeta(nueva); li.replaceWith(n); pintarContadores(); n.querySelector(".btn").focus(); };
    bA.addEventListener("click", () => { try { rehacer(decidir(p, "approve")); } catch (e) { err.textContent = T.errores[e.message] || e.message; } });
    bR.addEventListener("click", () => rehacer(decidir(p, "reject")));
    bE.addEventListener("click", () => {
      if (li.querySelector("form")) return;
      const f = el("form", { class: "editar" });
      const sel = el("select", { id: `r-${p.id}`, name: "respuesta" }, ...PP12.RESPUESTAS.map((r) => el("option", { value: r, selected: r === p.respuesta }, r)));
      const ta = el("textarea", { id: `e-${p.id}`, name: "explicacion", rows: 4, value: p.respuesta ? p.explicacion : "" });
      const nota = el("input", { id: `n-${p.id}`, name: "nota", type: "text", value: p.nota_evidencia || "" });
      f.append(el("label", { htmlFor: `r-${p.id}` }, T.respuesta), sel, el("label", { htmlFor: `e-${p.id}` }, T.explicacion), ta,
        el("label", { htmlFor: `n-${p.id}` }, T.nota_l), nota, el("button", { type: "submit", class: "btn ok", textContent: T.guardar }));
      f.addEventListener("submit", (ev) => {
        ev.preventDefault();
        try { rehacer(decidir(p, "edit", { respuesta: sel.value, explicacion: ta.value, nota_evidencia: nota.value })); } catch (e) { err.textContent = T.errores[e.message] || e.message; }
      });
      acciones.after(f);
      sel.focus();
    });
    const h = historial[p.id];
    if (h && h.length) li.append(el("p", { class: "hist" }, `${T.historial}: ` + h.map((x) => `${x.ts} ${T.acc[x.accion]} (${x.antes} → ${x.despues})`).join(" · ")));
    return li;
  };
  const pintar = () => {
    lista.replaceChildren(...props.filter(visible).map(tarjeta));
    pintarContadores();
  };
  const descargar = (nombre, tipo, texto) => {
    const a = el("a", { href: URL.createObjectURL(new Blob([texto], { type: tipo })), download: nombre });
    document.body.append(a);
    a.click();
    a.remove();
  };
  const csv = (filas) => filas.map((f) => f.map((x) => `"${String(x == null ? "" : x).replace(/"/g, '""')}"`).join(",")).join("\r\n");
  document.getElementById("filtro").addEventListener("change", (e) => { filtro = e.target.value; pintar(); });
  document.getElementById("exportar").addEventListener("click", () => {
    const filas = [["#", "Domain", "Question", "Response (Yes/No/Partial/N/A)", "Comments / Evidence"]];
    for (const p of props) {
      const ok = ["approved", "edited"].includes(p.estado);
      filas.push([p.id, p.dominio, p.pregunta, ok ? p.respuesta : "", ok ? PP12.textoComentario(p) : ""]);
    }
    descargar("questionnaire-approved.csv", "text/csv", csv(filas));
  });
  document.getElementById("biblioteca").addEventListener("click", () => {
    const items = props.filter((p) => ["approved", "edited"].includes(p.estado)).map((p) => ({ pregunta: p.pregunta, respuesta: p.respuesta, explicacion: p.explicacion, citas: p.citas, evidencias: p.evidencias, nota_evidencia: p.nota_evidencia || null }));
    descargar("approved-answer-library.json", "application/json", JSON.stringify(items, null, 1));
  });
  document.getElementById("reiniciar").addEventListener("click", () => {
    try { localStorage.removeItem(CLAVE); } catch (e) { /* nada */ }
    historial = {};
    props = props.map((p) => Object.assign({}, p.original, { original: p.original }));
    pintar();
  });
  fetch(raiz.dataset.fuente).then((r) => r.json()).then((datos) => {
    const g = leerGuardado();
    historial = g.historial || {};
    props = datos.map((p) => Object.assign({}, p, (g.estado || {})[p.id] || {}, { original: p }));
    pintar();
    raiz.setAttribute("data-listo", "1");
  });
}
