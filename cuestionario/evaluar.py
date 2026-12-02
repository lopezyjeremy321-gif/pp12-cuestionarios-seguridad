"""Compara las propuestas con la verdad de referencia escrita a mano (datos/etiquetas.txt) y calcula las cifras publicadas."""
from __future__ import annotations

from pathlib import Path

from .responder import Propuesta, yes_sin_evidencia

RAIZ = Path(__file__).resolve().parent.parent
LETRA = {"Yes": "Y", "Partial": "P", "No": "N", "": "O"}


def leer_etiquetas(ruta: Path = RAIZ / "datos" / "etiquetas.txt") -> dict[str, dict]:
    out = {}
    for ln in ruta.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        pid, citas, resp = ln.split("|")
        out[pid] = {"citas": [] if citas == "NONE" else citas.split(","), "respuestas": resp.split(",")}
    return out


def pct(a: int, b: int) -> float:
    return round(100 * a / b, 1) if b else 0.0


def evaluar(props: list[Propuesta], etiquetas: dict[str, dict]) -> dict:
    n = len(props)
    propuestas = [p for p in props if p.respuesta]            # con respuesta y cita
    sin_ev = [p for p in props if not p.respuesta]
    con_evid = [p for p in props if p.evidencias]
    revision = [p for p in props if p.revision]
    cita_ok = [p for p in propuestas if p.citas and p.citas[0] in etiquetas[p.id]["citas"]]
    # Preguntas que SÍ tienen respuesta en las políticas y el asistente mandó al dueño (pérdida), y al revés (riesgo).
    perdidas = [p.id for p in sin_ev if etiquetas[p.id]["citas"]]
    inventadas = [p.id for p in propuestas if not etiquetas[p.id]["citas"]]
    sin_respuesta_ok = [p for p in sin_ev if not etiquetas[p.id]["citas"]]
    total_sin_resp = sum(1 for p in props if not etiquetas[p.id]["citas"])
    con_resp = [p for p in props if "NA" not in etiquetas[p.id]["respuestas"]]
    resp_ok = [p for p in con_resp if LETRA[p.respuesta] in etiquetas[p.id]["respuestas"]]
    yes = [p for p in props if p.respuesta == "Yes"]
    yes_mal = [p.id for p in yes if "Y" not in etiquetas[p.id]["respuestas"] and "NA" not in etiquetas[p.id]["respuestas"]]
    errores_cita = [{"id": p.id, "propuesta": p.citas[0], "esperada": etiquetas[p.id]["citas"] or ["NONE"]} for p in propuestas if p not in cita_ok]
    return {
        "preguntas": n,
        "cobertura_pct": pct(len(propuestas), n),
        "propuestas_con_cita": len(propuestas),
        "propuestas_con_cita_correcta_pct": pct(len(cita_ok), len(propuestas)),
        "con_evidencia_registrada_pct": pct(len(con_evid), n),
        "a_revision_humana_pct": pct(len(revision), n),
        "a_revision_humana": len(revision),
        "sin_evidencia_requiere_dueno": len(sin_ev),
        "sin_respuesta_en_politicas_detectadas": f"{len(sin_respuesta_ok)}/{total_sin_resp}",
        "con_respuesta_mandadas_al_dueno": perdidas,
        "propuestas_para_preguntas_sin_respuesta": inventadas,
        "respuesta_correcta_pct": pct(len(resp_ok), len(con_resp)),
        "respuestas_evaluables": len(con_resp),
        "yes": len(yes),
        "yes_sin_evidencia": yes_sin_evidencia(props),
        "yes_incorrectos": yes_mal,
        "yes_incorrectos_marcados_para_revision": [i for i in yes_mal if next(p for p in props if p.id == i).revision],
        "confianza": {c: sum(1 for p in props if p.confianza == c) for c in ("alta", "media", "baja")},
        "errores_de_cita": errores_cita,
    }
