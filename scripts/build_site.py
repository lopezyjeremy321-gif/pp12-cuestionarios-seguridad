"""Genera site/ para Vercel (Root Directory «site»):
  /  y /security-questionnaire-assistant/      caso de estudio EN
  /es/ y /es/asistente-cuestionarios/           caso de estudio ES
  /demo/ y /es/demo/                            aprobación humana por respuesta con las 150 propuestas reales
  /trust/                                       trust page de ejemplo (EN, como la leería un comprador)
  /files/                                       entradas, salidas en borrador, políticas y cifras
Lee las cifras de verificacion/cuestionarios.json (scripts/responder_cuestionarios.py). Uso: python scripts/build_site.py"""
from __future__ import annotations

import html
import json
import shutil
from urllib.parse import quote
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from cuestionario.politicas import leer_politicas  # noqa: E402
from cuestionario.trust import datos_trust  # noqa: E402

SITE = ROOT / "site"
URL = "https://pp12-cuestionarios-seguridad.vercel.app"
REPO = "https://github.com/lopezyjeremy321-gif/pp12-cuestionarios-seguridad"
N11 = "https://n11-cuestionarios-trust-page.vercel.app"
MAIL = "jeremy@jeiperdservices.com"
CAL = "https://cal.com/viralclip-studio/15min"
E = html.escape
R = json.loads((ROOT / "verificacion" / "cuestionarios.json").read_text(encoding="utf-8"))
SQ, CQ, TOT = R["cuestionarios"]["sq"], R["cuestionarios"]["cq"], R["total_200"]
PROPS = {k: json.loads((ROOT / "salida" / f"propuestas-{k}.json").read_text(encoding="utf-8")) for k in ("sq", "cq")}
ARCHIVOS = [("entrada/sig-lite-style-150.xlsx", "datos/entrada/sig-lite-style-150.xlsx"), ("entrada/caiq-style-50.csv", "datos/entrada/caiq-style-50.csv"),
            ("entrada/caiq-style-50.pdf", "datos/entrada/caiq-style-50.pdf"), ("salida/sig-lite-style-150.respondido.xlsx", "salida/sig-lite-style-150.respondido.xlsx"),
            ("salida/caiq-style-50.respondido.csv", "salida/caiq-style-50.respondido.csv"), ("salida/caiq-style-50-from-pdf.respondido.csv", "salida/caiq-style-50-from-pdf.respondido.csv"),
            ("cifras/cuestionarios.json", "verificacion/cuestionarios.json"), ("politicas/evidencias.json", "politicas/evidencias.json")]


def num(x, lang, dec=1):
    s = f"{x:.{dec}f}" if isinstance(x, float) else str(x)
    return s.replace(".", ",") if lang == "es" else s


def pct(x, lang):
    return f"{num(x, lang)} %" if lang == "es" else f"{num(x, lang)}%"


T = {
    "en": {"path": "/security-questionnaire-assistant/", "other": "/es/asistente-cuestionarios/", "ol": "Español", "demo": "/demo/", "odemo": "/es/demo/",
           "title": "Security questionnaire assistant with citations and owner approval · case study",
           "desc": "An assistant that drafts answers to vendor security questionnaires (SIG-Lite-style and CAIQ-style, own questions) from a startup's policies, cites the paragraph and evidence for every answer, routes gaps to the owner and exports the filled file. Measured on 200 questions.",
           "skip": "Skip to content", "tag": "Security questionnaire assistant", "reg": "Measured on 200 questions, 106 policy paragraphs and 35 evidence records from a fictitious company.",
           "h1": "Security questionnaire assistant: 150 questions drafted in {s} seconds, each answer cited and approved by the owner",
           "hero": "For the founder of a 9-person logistics SaaS whose Fortune 1000 prospect just sent a 200-question security questionnaire. The assistant reads your policies, proposes Yes / Partial / No with the exact paragraph and evidence, and sends whatever it cannot back up to you instead of guessing.",
           "c": {"cob": "of the 200 questions got a proposed answer with a citation", "cita": "of those proposals cite the right paragraph (hand-labelled truth)", "rev": "flagged for owner review (no evidence, low confidence or negation)", "yes": "“Yes” answers without evidence (enforced by a test)"},
           "cta": "Try the approval demo", "cta2": "See the trust page",
           "fig": "Each square is one question: 150 SIG-Lite-style (top) and 50 CAIQ-style (bottom). A dark dot marks a wrong or unneeded citation.",
           "leg": {"y": "Yes", "p": "Partial", "n": "No", "o": "No evidence: owner input", "x": "wrong citation"},
           "res_h": "Measured results", "res_p": "Ground truth was written by hand before the retriever existed (datos/etiquetas.txt). The SIG-Lite-style questionnaire was used to tune thresholds; the CAIQ-style one is the control set and was run once at the end.",
           "cols": ["Measure", "SIG-Lite-style · 150 (tuning)", "CAIQ-style · 50 (control)", "Total · 200"],
           "filas": [("Coverage: proposals with a citation", "cobertura_pct"), ("Proposals citing the right paragraph", "propuestas_con_cita_correcta_pct"),
                     ("Questions answered with registered evidence", "con_evidencia_registrada_pct"), ("Sent to human review", "a_revision_humana_pct"),
                     ("Yes / Partial / No matches the truth", "respuesta_correcta_pct")],
           "yes0": "“Yes” without citation or evidence", "nores": "Questions with no answer in the policies that were routed to the owner",
           "tiempo": "Machine time for all three files (import, retrieval, proposals, export)", "tiempo_h": "Human time, 150 questions: manual vs. assisted",
           "tiempo_n": "Human minutes are an estimate, not a measurement: 5 min per question by hand; 1 min to check a normal proposal, 4 min for a flagged one, 10 min for owner input. To be replaced with real timings from the first questionnaire.",
           "pdf": "The same 50 questions imported from PDF give identical proposals to the CSV.",
           "how_h": "How it works", "how": ["Import: Excel, CSV or text PDF. It finds the header row and the question, answer and comment columns, whatever their order.",
                                          "Retrieve: hybrid search over 106 policy paragraphs: a local embedding model (bge-small, CPU, no API key) plus BM25 with a security glossary.",
                                          "Propose: the answer comes from the control register, not from a language model. Implemented + evidence → Yes. Partial → Partial. Planned → No. Nothing relevant → “No evidence found — requires owner input”.",
                                          "Flag: no evidence, low similarity or margin, or a negation in the source (“never”, “no”) that may flip the meaning of Yes.",
                                          "Approve: a person approves, edits or rejects each answer; every decision is logged with before and after. Approved answers go to a reusable library.",
                                          "Export: the answers are written back into the customer's own file (same sheet, same columns). Until approved, each answer says “DRAFT — pending owner approval”."],
           "mal_h": "What went wrong (and why approval is mandatory)", "mal_p": "10 of 147 “Yes” proposals are wrong even though each one cites a real paragraph with evidence. Half were flagged; half were not. Examples:",
           "mal": [("SQ-099", "Have you experienced a security incident affecting customer data in the past three years?", "It cited IR-09 (“no confirmed incidents”) and proposed Yes: the right fact, the opposite answer. Flagged by the negation check."),
                   ("SQ-129", "Do you use customer data to train machine learning models…?", "It cited PRV-07 (“never sold… or used to train”) and proposed Yes. Also flagged by the negation check."),
                   ("SQ-126", "Can we choose the region in which our data is hosted?", "It cited PRV-04 (data is stored in the US) and proposed Yes with high confidence. The true answer is No. Not flagged: only a human catches this."),
                   ("SQ-002", "How often does your leadership team formally review the state of security…?", "No policy covers it, but it found the policy-review paragraph and proposed Yes. 6 of 13 unanswerable questions got a plausible but unsupported citation.")],
           "lic_h": "About SIG and CAIQ", "lic": "Neither questionnaire is reproduced here. The SIG is licensed by Shared Assessments and the CAIQ's terms (Cloud Security Alliance) do not allow redistributing modified copies, so all 200 questions are original, written for this project in those two styles and domains. A real customer file is imported the same way: the tool reads the columns, not a fixed question list.",
           "lim_h": "Limits", "lim": ["Fictitious company, policies and evidence. Not an audit, and not a substitute for SOC 2 or ISO 27001.", "The explanation is the cited paragraph, not prose written for the question: safer, but less polished than an LLM answer. An LLM rewrite step is a pending option, still behind the same citation rule.",
                                     "Scanned PDFs are not supported (text PDFs only). A PDF cannot be filled in place, so it is exported as CSV.", "Thresholds were tuned on 150 questions written by one model and labelled by one person; the control set is small (50)."],
           "files_h": "Files", "files": {"entrada/sig-lite-style-150.xlsx": "Input: SIG-Lite-style questionnaire (xlsx)", "entrada/caiq-style-50.csv": "Input: CAIQ-style questionnaire (csv)",
                                          "entrada/caiq-style-50.pdf": "Input: the same in PDF", "salida/sig-lite-style-150.respondido.xlsx": "Output: filled xlsx (draft, pending approval)",
                                          "salida/caiq-style-50.respondido.csv": "Output: filled csv (draft)", "salida/caiq-style-50-from-pdf.respondido.csv": "Output: from the PDF, as csv",
                                          "cifras/cuestionarios.json": "All measurements (json)", "politicas/evidencias.json": "Evidence register (json)"},
           "svc": "Need this for your own questionnaire? The service, with prices:", "svc_l": "Security questionnaires + trust page",
           "foot": "Jeremy López · Jeiperd Solutions · Dominican Republic (UTC-4)", "code": "Code on GitHub"},
    "es": {"path": "/es/asistente-cuestionarios/", "other": "/security-questionnaire-assistant/", "ol": "English", "demo": "/es/demo/", "odemo": "/demo/",
           "title": "Asistente de cuestionarios de seguridad con citas y aprobación del dueño · caso de estudio",
           "desc": "Un asistente que redacta las respuestas a cuestionarios de seguridad de clientes (estilo SIG Lite y CAIQ, preguntas propias) a partir de las políticas de una startup, cita el párrafo y la evidencia de cada respuesta, manda los huecos al dueño y exporta el archivo lleno. Medido con 200 preguntas.",
           "skip": "Saltar al contenido", "tag": "Asistente de cuestionarios de seguridad", "reg": "Medido con 200 preguntas, 106 párrafos de política y 35 evidencias de una empresa ficticia.",
           "h1": "Asistente de cuestionarios de seguridad: 150 preguntas en borrador en {s} segundos, cada respuesta con su cita y aprobada por el dueño",
           "hero": "Para el fundador de un SaaS logístico de 9 personas al que un cliente Fortune 1000 acaba de mandar un cuestionario de 200 preguntas. El asistente lee sus políticas, propone Yes / Partial / No con el párrafo y la evidencia exactos, y lo que no puede respaldar se lo manda a usted en vez de adivinar.",
           "c": {"cob": "de las 200 preguntas recibieron una propuesta con cita", "cita": "de esas propuestas citan el párrafo correcto (verdad etiquetada a mano)", "rev": "marcadas para revisión del dueño (sin evidencia, confianza baja o negación)", "yes": "respuestas «Yes» sin evidencia (lo impone un test)"},
           "cta": "Pruebe la demo de aprobación", "cta2": "Vea la trust page",
           "fig": "Cada cuadro es una pregunta: 150 estilo SIG Lite (arriba) y 50 estilo CAIQ (abajo). Un punto oscuro marca una cita equivocada o innecesaria.",
           "leg": {"y": "Yes", "p": "Partial", "n": "No", "o": "Sin evidencia: al dueño", "x": "cita equivocada"},
           "res_h": "Resultados medidos", "res_p": "La verdad de referencia se escribió a mano antes de que existiera el buscador (datos/etiquetas.txt). Con el cuestionario estilo SIG Lite se ajustaron los umbrales; el estilo CAIQ es el conjunto de control y se corrió una sola vez al final.",
           "cols": ["Medición", "Estilo SIG Lite · 150 (ajuste)", "Estilo CAIQ · 50 (control)", "Total · 200"],
           "filas": [("Cobertura: propuestas con cita", "cobertura_pct"), ("Propuestas que citan el párrafo correcto", "propuestas_con_cita_correcta_pct"),
                     ("Preguntas respondidas con evidencia registrada", "con_evidencia_registrada_pct"), ("Enviadas a revisión humana", "a_revision_humana_pct"),
                     ("Yes / Partial / No coincide con la verdad", "respuesta_correcta_pct")],
           "yes0": "«Yes» sin cita o sin evidencia", "nores": "Preguntas sin respuesta en las políticas que se mandaron al dueño",
           "tiempo": "Tiempo de máquina de los tres archivos (importar, buscar, proponer, exportar)", "tiempo_h": "Tiempo humano, 150 preguntas: manual vs. asistido",
           "tiempo_n": "Los minutos humanos son una estimación, no una medición: 5 min por pregunta a mano; 1 min para revisar una propuesta normal, 4 min una marcada, 10 min una que necesita al dueño. Hay que cambiarlos por tiempos reales del primer cuestionario.",
           "pdf": "Las mismas 50 preguntas importadas desde PDF dan propuestas idénticas a las del CSV.",
           "how_h": "Cómo funciona", "how": ["Importar: Excel, CSV o PDF de texto. Encuentra la fila de cabecera y las columnas de pregunta, respuesta y comentario, estén en el orden que estén.",
                                            "Buscar: búsqueda híbrida sobre 106 párrafos de política: un modelo de embeddings local (bge-small, CPU, sin clave de API) más BM25 con un glosario de seguridad.",
                                            "Proponer: la respuesta sale del registro de controles, no de un modelo de lenguaje. Implementado + evidencia → Yes. Parcial → Partial. Planificado → No. Nada relevante → «No evidence found — requires owner input».",
                                            "Marcar: sin evidencia, similitud o margen bajos, o una negación en la fuente («never», «no») que puede invertir el sentido del Yes.",
                                            "Aprobar: una persona aprueba, edita o rechaza cada respuesta; cada decisión queda registrada con el antes y el después. Las aprobadas pasan a una biblioteca reutilizable.",
                                            "Exportar: las respuestas se escriben en el propio archivo del cliente (misma hoja, mismas columnas). Hasta que se aprueban, cada una dice «DRAFT — pending owner approval»."],
           "mal_h": "Qué salió mal (y por qué la aprobación es obligatoria)", "mal_p": "10 de 147 propuestas «Yes» están mal aunque cada una cita un párrafo real con evidencia. La mitad quedó marcada; la otra mitad no. Ejemplos:",
           "mal": [("SQ-099", "Have you experienced a security incident affecting customer data in the past three years?", "Citó IR-09 («sin incidentes confirmados») y propuso Yes: el dato correcto con la respuesta contraria. Lo marcó la comprobación de negaciones."),
                   ("SQ-129", "Do you use customer data to train machine learning models…?", "Citó PRV-07 («nunca se vende… ni se usa para entrenar») y propuso Yes. También lo marcó la comprobación de negaciones."),
                   ("SQ-126", "Can we choose the region in which our data is hosted?", "Citó PRV-04 (los datos están en EE. UU.) y propuso Yes con confianza alta. La respuesta correcta es No. Sin marca: solo lo detecta una persona."),
                   ("SQ-002", "How often does your leadership team formally review the state of security…?", "Ninguna política lo cubre, pero encontró el párrafo de revisión de políticas y propuso Yes. 6 de 13 preguntas sin respuesta recibieron una cita plausible pero sin respaldo.")],
           "lic_h": "Sobre SIG y CAIQ", "lic": "No se reproduce ninguno de los dos. El SIG se licencia a través de Shared Assessments y los términos del CAIQ (Cloud Security Alliance) no permiten redistribuir copias modificadas, así que las 200 preguntas son propias, escritas para este proyecto con el estilo y los dominios de esos dos formatos. Un archivo real de un cliente se importa igual: la herramienta lee las columnas, no una lista fija de preguntas.",
           "lim_h": "Límites", "lim": ["Empresa, políticas y evidencias ficticias. No es una auditoría ni sustituye a SOC 2 o ISO 27001.", "La explicación es el párrafo citado, no un texto escrito para la pregunta: más seguro, pero menos pulido que una respuesta de un LLM. Un paso de reescritura con LLM queda como opción pendiente, siempre con la misma regla de citas.",
                                      "No lee PDF escaneados (solo PDF de texto). Un PDF no se puede rellenar, así que se exporta como CSV.", "Los umbrales se ajustaron con 150 preguntas escritas por un modelo y etiquetadas por una persona; el conjunto de control es pequeño (50)."],
           "files_h": "Archivos", "files": {"entrada/sig-lite-style-150.xlsx": "Entrada: cuestionario estilo SIG Lite (xlsx)", "entrada/caiq-style-50.csv": "Entrada: cuestionario estilo CAIQ (csv)",
                                            "entrada/caiq-style-50.pdf": "Entrada: el mismo en PDF", "salida/sig-lite-style-150.respondido.xlsx": "Salida: xlsx lleno (borrador, pendiente de aprobación)",
                                            "salida/caiq-style-50.respondido.csv": "Salida: csv lleno (borrador)", "salida/caiq-style-50-from-pdf.respondido.csv": "Salida: desde el PDF, como csv",
                                            "cifras/cuestionarios.json": "Todas las mediciones (json)", "politicas/evidencias.json": "Registro de evidencias (json)"},
           "svc": "¿Lo necesita para su propio cuestionario? El servicio, con precios:", "svc_l": "Cuestionarios de seguridad + trust page",
           "foot": "Jeremy López · Jeiperd Solutions · República Dominicana (UTC-4)", "code": "Código en GitHub"},
}

TD = {
    "en": {"title": "Approval demo · security questionnaire assistant", "h1": "Approve, edit or reject each answer",
           "p": "These are the assistant's real proposals for the 150-question SIG-Lite-style questionnaire. Nothing leaves this page: decisions and history are saved only in this browser. Export gives the customer's columns with approved answers only.",
           "filtro": "Show", "f": {"todas": "All 150", "revision": "Flagged for review", "dueno": "No evidence (owner input)", "pendientes": "Pending"},
           "exportar": "Export approved answers (CSV)", "biblioteca": "Export approved-answer library (JSON)", "reiniciar": "Reset demo", "volver": "Back to the case study",
           "js": {"contadores": "Approved {a} · Edited {e} · Rejected {r} · Pending {p} of {t}", "dueno": "Owner input", "confianza": "Confidence", "conf": {"alta": "high", "media": "medium", "baja": "low"},
                  "estado": "Status", "estados": {"pending": "pending", "approved": "approved", "edited": "edited", "rejected": "rejected"}, "cita": "Source", "evidencia": "Evidence",
                  "nota": "Owner evidence note", "nota_l": "Owner evidence note (required for Yes without a citation)", "revisar": "Review because", "aprobar": "Approve", "editar": "Edit", "rechazar": "Reject",
                  "respuesta": "Answer", "explicacion": "Explanation", "guardar": "Save and approve", "historial": "History", "acc": {"approve": "approved", "edit": "edited", "reject": "rejected"},
                  "motivos": {"ningún párrafo de política cubre la pregunta": "no policy paragraph covers the question", "cobertura o margen bajos: revisar la cita": "low similarity or margin: check the citation",
                              "el párrafo contiene una negación: comprobar que Yes/No responde a lo que se pregunta": "the source contains a negation: check that Yes/No answers what is asked",
                              "sin evidencia registrada: el dueño debe confirmarlo": "no registered evidence: the owner must confirm"},
                  "errores": {"sin respuesta: hay que editarla antes de aprobar": "There is no answer yet: edit it first.", "un Yes sin cita necesita una nota de evidencia del dueño": "A Yes without a citation needs an owner evidence note.",
                              "falta la explicación": "The explanation is required.", "respuesta no válida": "Choose a valid answer."}}},
    "es": {"title": "Demo de aprobación · asistente de cuestionarios de seguridad", "h1": "Apruebe, edite o rechace cada respuesta",
           "p": "Son las propuestas reales del asistente para el cuestionario estilo SIG Lite de 150 preguntas (en inglés, como lo manda el cliente). Nada sale de esta página: las decisiones y el historial se guardan solo en este navegador. La exportación entrega las columnas del cliente solo con las respuestas aprobadas.",
           "filtro": "Mostrar", "f": {"todas": "Las 150", "revision": "Marcadas para revisión", "dueno": "Sin evidencia (al dueño)", "pendientes": "Pendientes"},
           "exportar": "Exportar respuestas aprobadas (CSV)", "biblioteca": "Exportar biblioteca de respuestas aprobadas (JSON)", "reiniciar": "Reiniciar la demo", "volver": "Volver al caso de estudio",
           "js": {"contadores": "Aprobadas {a} · Editadas {e} · Rechazadas {r} · Pendientes {p} de {t}", "dueno": "Al dueño", "confianza": "Confianza", "conf": {"alta": "alta", "media": "media", "baja": "baja"},
                  "estado": "Estado", "estados": {"pending": "pendiente", "approved": "aprobada", "edited": "editada", "rejected": "rechazada"}, "cita": "Fuente", "evidencia": "Evidencia",
                  "nota": "Nota de evidencia del dueño", "nota_l": "Nota de evidencia del dueño (obligatoria para un Yes sin cita)", "revisar": "Revisar porque", "aprobar": "Aprobar", "editar": "Editar", "rechazar": "Rechazar",
                  "respuesta": "Respuesta", "explicacion": "Explicación", "guardar": "Guardar y aprobar", "historial": "Historial", "acc": {"approve": "aprobada", "edit": "editada", "reject": "rechazada"},
                  "motivos": {}, "errores": {"sin respuesta: hay que editarla antes de aprobar": "Todavía no hay respuesta: edítela primero.", "un Yes sin cita necesita una nota de evidencia del dueño": "Un Yes sin cita necesita una nota de evidencia del dueño.",
                                             "falta la explicación": "Falta la explicación.", "respuesta no válida": "Elija una respuesta válida."}}},
}


def head(lang, title, desc, path, alt=None):
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{URL}{p}">' for l, p in (alt or {}).items())
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{URL}{path}">{alts}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{URL}/og.png">
<meta name="theme-color" content="#14213d"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/site.css">"""


def libro(lang, t) -> str:
    """SVG con una celda por pregunta: color = respuesta propuesta; contorno = al dueño; punto = cita equivocada."""
    malos = {e["id"] for k in ("sq", "cq") for e in R["cuestionarios"][k]["errores_de_cita"]}
    letra = {"Yes": "y", "Partial": "p", "No": "n", "": "o"}
    cel, paso, cols = 14, 18, 25
    partes, y0 = [], 18
    for k, titulo in (("sq", "SIG-Lite-style · 150"), ("cq", "CAIQ-style · 50")):
        partes.append(f'<text class="t" x="0" y="{y0 - 6}">{titulo}</text>')
        for i, p in enumerate(PROPS[k]):
            x, y = (i % cols) * paso, y0 + (i // cols) * paso
            c = letra[p["respuesta"]]
            if c == "o":
                partes.append(f'<rect class="c-o" x="{x + 1}" y="{y + 1}" width="{cel - 2}" height="{cel - 2}" rx="2"/>')
            else:
                partes.append(f'<rect class="c-{c}" x="{x}" y="{y}" width="{cel}" height="{cel}" rx="2"/>')
            if p["id"] in malos:
                partes.append(f'<circle class="mal" cx="{x + cel / 2}" cy="{y + cel / 2}" r="3"/>')
        y0 += (len(PROPS[k]) + cols - 1) // cols * paso + 26
    alto = y0 - 22
    n = {c: sum(1 for k in ("sq", "cq") for p in PROPS[k] if letra[p["respuesta"]] == c) for c in "ypno"}
    resumen = (f"{n['y']} Yes, {n['p']} Partial, {n['n']} No, {n['o']} owner input; {len(malos)} wrong citations" if lang == "en" else
               f"{n['y']} Yes, {n['p']} Partial, {n['n']} No, {n['o']} al dueño; {len(malos)} citas equivocadas")
    ley = "".join(f'<li class="l-{c}">{E(t["leg"][c])} ({n[c] if c != "x" else len(malos)})</li>' for c in "ypnox")
    return (f'<figure class="libro"><svg viewBox="-2 0 {cols * paso + 2} {alto}" role="img" aria-labelledby="libro-t"><title id="libro-t">{E(resumen)}</title>{"".join(partes)}</svg>'
            f'<ul class="leyenda">{ley}</ul><figcaption>{E(t["fig"])}</figcaption></figure>')


def caso(lang) -> str:
    t, es = T[lang], lang == "es"
    cif = [(pct(TOT["cobertura_pct"], lang), t["c"]["cob"]), (pct(TOT["propuestas_con_cita_correcta_pct"], lang), t["c"]["cita"]),
           (pct(TOT["a_revision_humana_pct"], lang), t["c"]["rev"]), (str(len(R["yes_sin_evidencia_total"])), t["c"]["yes"])]
    cifras = "".join(f'<div class="cifra"><b>{v}</b><span>{E(x)}</span></div>' for v, x in cif)
    filas = "".join(f'<tr><th scope="row">{E(n)}</th>' + "".join(f'<td class="n">{pct(m[k], lang)}</td>' for m in (SQ, CQ, TOT)) + "</tr>" for n, k in t["filas"])
    filas += f'<tr><th scope="row">{E(t["yes0"])}</th>' + "".join(f'<td class="n">{len(m["yes_sin_evidencia"])}</td>' for m in (SQ, CQ, TOT)) + "</tr>"
    filas += f'<tr><th scope="row">{E(t["nores"])}</th>' + "".join(f'<td class="n">{m["sin_respuesta_en_politicas_detectadas"]}</td>' for m in (SQ, CQ, TOT)) + "</tr>"
    tm = SQ["tiempo"]
    segs = sum(R["cuestionarios"][k]["segundos_proceso"] for k in ("sq", "cq", "cq-pdf"))
    tiempos = (f'<tr><th scope="row">{E(t["tiempo"])}</th><td class="n" colspan="3">{num(round(segs, 1), lang)} s (+ {num(R["segundos_indice"], lang)} s {"para cargar el modelo e indexar" if es else "to load the model and build the index"})</td></tr>'
               f'<tr><th scope="row">{E(t["tiempo_h"])}</th><td class="n" colspan="3">{num(tm["manual_estimado_h"], lang)} h → {num(tm["asistido_estimado_h"], lang)} h ({"−" + pct(tm["ahorro_pct"], lang)}) [{"inferencia" if es else "estimate"}]</td></tr>')
    mal = "".join(f'<li><b>{i}</b> <q lang="en">{E(q)}</q> {E(x)}</li>' for i, q, x in t["mal"])
    files = "".join(f'<li><a href="/files/{f}">{E(t["files"][f])}</a></li>' for f, _ in ARCHIVOS)
    ld = {"@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": t["title"], "description": t["desc"], "codeRepository": REPO, "license": "https://opensource.org/licenses/MIT",
          "author": {"@type": "Person", "name": "Jeremy López"}}
    return head(lang, t["title"], t["desc"], t["path"], {"en": "/security-questionnaire-assistant/", "es": "/es/asistente-cuestionarios/"}) + f"""
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>
<body><a class="skip" href="#main">{t["skip"]}</a>
<header class="hallmark"><div class="bar"><span class="tag">{t["tag"]}</span><a href="{t["other"]}" hreflang="{"es" if lang == "en" else "en"}" lang="{"es" if lang == "en" else "en"}">{t["ol"]}</a></div>
<div class="hero"><div><h1>{E(t["h1"].replace("{s}", str(max(1, round(SQ["segundos_proceso"])))))}</h1><p>{E(t["hero"])}</p><p class="reg">{t["reg"]}</p><div class="cifras">{cifras}</div>
<p class="acciones"><a class="cta" href="{t["demo"]}">{t["cta"]}</a><a class="cta sec" href="/trust/" hreflang="en">{t["cta2"]}</a></p></div>{libro(lang, t)}</div></header>
<main id="main" class="wrap">
<section aria-labelledby="h-res"><h2 id="h-res">{t["res_h"]}</h2><p class="lead">{E(t["res_p"])}</p>
<div class="tabla" tabindex="0" role="region" aria-label="{"Tabla de resultados" if es else "Results table"}"><table><thead><tr>{"".join(f'<th scope="col">{E(c)}</th>' for c in t["cols"])}</tr></thead><tbody>{filas}{tiempos}</tbody></table></div>
<p class="aviso">{E(t["tiempo_n"])}</p><p>{E(t["pdf"])}</p></section>
<section aria-labelledby="h-how"><h2 id="h-how">{t["how_h"]}</h2><ol class="pasos">{"".join(f"<li>{E(x)}</li>" for x in t["how"])}</ol></section>
<section aria-labelledby="h-mal"><h2 id="h-mal">{t["mal_h"]}</h2><p class="lead">{E(t["mal_p"])}</p><ul class="mal-lista">{mal}</ul></section>
<section aria-labelledby="h-lic"><h2 id="h-lic">{t["lic_h"]}</h2><p class="lead">{E(t["lic"])}</p></section>
<section aria-labelledby="h-lim"><h2 id="h-lim">{t["lim_h"]}</h2><ul>{"".join(f"<li>{E(x)}</li>" for x in t["lim"])}</ul></section>
<section aria-labelledby="h-files"><h2 id="h-files">{t["files_h"]}</h2><ul>{files}</ul>
<p>{E(t["svc"])} <a href="{N11}{"/es/cuestionarios-seguridad/" if es else "/security-questionnaires/"}">{t["svc_l"]}</a></p></section>
</main><footer class="wrap"><p>{t["foot"]} · <a href="mailto:{MAIL}">{MAIL}</a> · <a href="{REPO}">{t["code"]}</a></p></footer></body></html>"""


def demo(lang) -> str:
    t, d = T[lang], TD[lang]
    d["js"]["motivos"] = d["js"]["motivos"] or {}
    opts = "".join(f'<option value="{k}">{E(v)}</option>' for k, v in d["f"].items())
    return head(lang, d["title"], d["p"], t["demo"], {"en": "/demo/", "es": "/es/demo/"}) + f"""</head>
<body><a class="skip" href="#main">{t["skip"]}</a>
<header class="hallmark"><div class="bar"><span class="tag">{t["tag"]}</span><a href="{t["odemo"]}" hreflang="{"es" if lang == "en" else "en"}" lang="{"es" if lang == "en" else "en"}">{t["ol"]}</a></div>
<div class="wrap"><h1>{E(d["h1"])}</h1><p class="lead">{E(d["p"])}</p><p><a href="{t["path"]}">{d["volver"]}</a></p></div></header>
<main id="main" class="wrap"><section id="demo" data-fuente="/datos/propuestas-sq.json" aria-label="{E(d["h1"])}">
<div class="panel"><div><label for="filtro">{d["filtro"]}</label><select id="filtro">{opts}</select></div>
<button type="button" class="btn" id="exportar">{d["exportar"]}</button><button type="button" class="btn" id="biblioteca">{d["biblioteca"]}</button>
<button type="button" class="btn no" id="reiniciar">{d["reiniciar"]}</button><p id="contadores" aria-live="polite"></p></div>
<ol class="items" id="lista" lang="en"></ol></section>
<script type="application/json" id="textos-demo">{json.dumps(d["js"], ensure_ascii=False).replace("</", "<\\/")}</script></main>
<footer class="wrap"><p>{t["foot"]} · <a href="{REPO}">{t["code"]}</a></p></footer><script src="/aprobacion.js"></script></body></html>"""


def trust() -> str:
    d = datos_trust(leer_politicas())
    lbl = {"in_place": "In place", "in_progress": "In progress", "not_yet": "Not yet"}
    grupos = "".join(f'<div class="card"><h3>{E(g["nombre"])}</h3><ul class="controles">' + "".join(
        f'<li><span>{E(c["titulo"])}</span><span class="estado e-{c["estado"]}">{lbl[c["estado"]]}</span></li>' for c in g["controles"]) + "</ul></div>" for g in d["grupos"])
    subs = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in d["subprocesadores"])
    docs = "".join(f'<li>{E(n)} — <a href="mailto:{d["contacto"]}?subject={quote("NDA request: " + n)}">Request under NDA</a></li>' for _, n in d["docs_nda"])
    desc = "Example trust page generated from the same policies and evidence register the questionnaire assistant uses. Fictitious company."
    return head("en", f"Trust center · {d['empresa']}", desc, "/trust/") + f"""</head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="hallmark"><div class="bar"><span class="tag">Trust center example from the questionnaire assistant</span><a href="/security-questionnaire-assistant/">Case study</a></div>
<div class="wrap"><h1>{E(d["empresa"])} trust center</h1><p class="reg">Demo: fictitious company. Self-reported controls; this is not an audit report.</p>
<p class="lead">How we protect the shipments, routes and driver data our customers entrust to us. Each control below is shown as “In place” only if our policy says it is implemented and we hold evidence for it.</p></div></header>
<main id="main" class="wrap">
<section aria-labelledby="h-ctl"><h2 id="h-ctl">Controls</h2><div class="grid2">{grupos}</div></section>
<section aria-labelledby="h-sub"><h2 id="h-sub">Subprocessors</h2><div class="tabla" tabindex="0" role="region" aria-label="Subprocessors table"><table><thead><tr><th scope="col">Subprocessor</th><th scope="col">Purpose</th><th scope="col">Location</th></tr></thead><tbody>{subs}</tbody></table></div>
<p>We notify customers at least 30 days before adding a subprocessor.</p></section>
<section aria-labelledby="h-docs"><h2 id="h-docs">Documents available under NDA</h2><ul>{docs}</ul></section>
<section aria-labelledby="h-road"><h2 id="h-road">Roadmap</h2><ul><li>Independent penetration test: planned for Q2 2027.</li><li>SOC 2 readiness project: planned to start in Q2 2027.</li><li>Full disaster recovery exercise in the second region: planned for Q1 2027.</li></ul></section>
<section aria-labelledby="h-contact"><h2 id="h-contact">Security contact</h2><p>Report a vulnerability or ask a security question: <a href="mailto:{d["contacto"]}">{d["contacto"]}</a> (fictitious .test address). We do not run a paid bug bounty.</p></section>
</main><footer class="wrap"><p>Generated by the PP12 questionnaire assistant · Jeremy López · <a href="{REPO}">GitHub</a></p></footer></body></html>"""


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    for dd in ("security-questionnaire-assistant", "es/asistente-cuestionarios", "demo", "es/demo", "trust", "datos"):
        (SITE / dd).mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    for f in ("site.css", "aprobacion.js", "favicon.svg", "vercel.json", "og.png"):
        if (ROOT / "web" / f).exists():
            shutil.copy(ROOT / "web" / f, SITE / f)
    for pub, src in ARCHIVOS:
        (SITE / "files" / pub).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / src, SITE / "files" / pub)
    for f in (ROOT / "politicas").glob("*.md"):
        shutil.copy(f, SITE / "files" / "politicas" / f.name)
    campos = ("id", "dominio", "pregunta", "respuesta", "explicacion", "citas", "cita_texto", "evidencias", "confianza", "revision", "motivos", "estado")
    (SITE / "datos" / "propuestas-sq.json").write_text(json.dumps([{k: p[k] for k in campos} for p in PROPS["sq"]], ensure_ascii=False), encoding="utf-8")
    for lang, rutas in (("en", ("", "security-questionnaire-assistant")), ("es", ("es", "es/asistente-cuestionarios"))):
        for r in rutas:
            (SITE / r / "index.html").write_text(caso(lang), encoding="utf-8")
        (SITE / ("demo" if lang == "en" else "es/demo") / "index.html").write_text(demo(lang), encoding="utf-8")
    (SITE / "trust" / "index.html").write_text(trust(), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    rutas = ("/security-questionnaire-assistant/", "/es/asistente-cuestionarios/", "/demo/", "/es/demo/", "/trust/")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{URL}{p}</loc></url>" for p in rutas) + "</urlset>\n", encoding="utf-8")
    print("site/ listo:", sum(1 for _ in SITE.rglob("*") if _.is_file()), "archivos")


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
