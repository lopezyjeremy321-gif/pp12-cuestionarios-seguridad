"""Propone una respuesta por pregunta a partir del párrafo de política recuperado. Reglas que no se rompen:

1. Toda respuesta cita su fuente (política y párrafo) y las evidencias del registro.
2. «Yes» SOLO si el párrafo dice que el control está implementado Y tiene al menos una evidencia registrada.
3. Si no hay párrafo con cobertura suficiente: «No evidence found — requires owner input». Nunca se inventa un control.
4. Todo queda en estado «pending» hasta que una persona lo apruebe (ver aprobacion.py).

La explicación es extractiva (el texto del párrafo citado), no generada: así no puede afirmar nada que la política no diga.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

from .politicas import Parrafo
from .rag import Indice, tokens

SIN_EVIDENCIA = "No evidence found — requires owner input"
# Umbrales ajustados SOLO con el cuestionario de desarrollo (SQ, 150 preguntas). Con modelo denso: hace falta similitud ≥ 0,65
# y cobertura léxica ≥ 0,10. Solo BM25 (sin modelo): cobertura ≥ 0,34.
UMBRAL_SIMILITUD = 0.65
UMBRAL_COBERTURA_HIBRIDO = 0.10
UMBRAL_COBERTURA = 0.34
SIMILITUD_ALTA = 0.75
UMBRAL_ALTA = 0.55           # cobertura para confianza alta (solo BM25)
MARGEN_ALTA = 1.08           # el 1.º debe superar al 2.º en un 8 % para confianza alta
NEGACION = re.compile(r"\b(no|not|never|none|without|prohibited)\b", re.I)


@dataclass
class Propuesta:
    id: str
    dominio: str
    pregunta: str
    respuesta: str                 # Yes | Partial | No | "" (sin evidencia)
    explicacion: str
    citas: list[str] = field(default_factory=list)       # ids de párrafo
    cita_texto: str = ""
    evidencias: list[dict] = field(default_factory=list)
    confianza: str = "baja"        # alta | media | baja
    revision: bool = True          # True = necesita al dueño (sin evidencia, confianza baja o polaridad dudosa)
    motivos: list[str] = field(default_factory=list)
    cobertura: float = 0.0
    alternativas: list[str] = field(default_factory=list)
    estado: str = "pending"        # pending | approved | edited | rejected
    origen: str = "policy"         # policy | library

    def dict(self) -> dict:
        return asdict(self)


def respuesta_por_estado(p: Parrafo) -> tuple[str, list[str]]:
    if p.estado == "implemented" and p.evidencias:
        return "Yes", []
    if p.estado == "implemented":
        return "Partial", ["la política lo dice pero no hay evidencia registrada"]
    if p.estado == "partial":
        return "Partial", []
    return "No", []


def hay_evidencia(r) -> bool:
    if r.similitud is not None:
        return r.similitud >= UMBRAL_SIMILITUD and r.cobertura >= UMBRAL_COBERTURA_HIBRIDO
    return r.cobertura >= UMBRAL_COBERTURA


def proponer(indice: Indice, evidencias: dict[str, dict], pid: str, dominio: str, pregunta: str, vector=None) -> Propuesta:
    res = indice.buscar(pregunta, k=3, vector=vector)
    if not res or not hay_evidencia(res[0]):
        alt = [r.parrafo.id for r in res]
        return Propuesta(pid, dominio, pregunta, "", SIN_EVIDENCIA, [], "", [], "baja", True,
                         ["ningún párrafo de política cubre la pregunta"], res[0].cobertura if res else 0.0, alt)
    top = res[0]
    p = top.parrafo
    resp, motivos = respuesta_por_estado(p)
    segundo = res[1].puntaje if len(res) > 1 else 0.0
    fuerte = (top.similitud >= SIMILITUD_ALTA) if top.similitud is not None else (top.cobertura >= UMBRAL_ALTA)
    margen = top.puntaje >= MARGEN_ALTA * segundo
    if fuerte and margen:
        conf = "alta"
    elif fuerte or margen:
        conf = "media"
    else:
        conf = "baja"
        motivos.append("cobertura o margen bajos: revisar la cita")
    # Polaridad: si el párrafo niega algo («never», «no», «not») y la pregunta no, un «Yes» o «No» puede significar lo
    # contrario de lo que pregunta el cliente («Do you use customer data to train models?»). No se invierte solo: se avisa.
    if NEGACION.search(p.texto) and not NEGACION.search(pregunta) and resp in ("Yes", "No"):
        motivos.append("el párrafo contiene una negación: comprobar que Yes/No responde a lo que se pregunta")
        if conf == "alta":
            conf = "media"
    ev = [{"id": e, "title": evidencias[e]["title"], "date": evidencias[e]["date"]} for e in p.evidencias if e in evidencias]
    explicacion = f"Per {p.politica} §{p.id} ({p.titulo}): {p.texto}"
    if not ev and not p.evidencias:
        motivos.append("sin evidencia registrada: el dueño debe confirmarlo")
    revision = bool(motivos) or conf == "baja"
    return Propuesta(pid, dominio, pregunta, resp, explicacion, [p.id], p.cita, ev, conf, revision, motivos, top.cobertura,
                     [r.parrafo.id for r in res[1:]])


def yes_sin_evidencia(propuestas: list[Propuesta]) -> list[str]:
    """Ids de respuestas «Yes» sin cita o sin evidencia. Debe ser siempre una lista vacía (test)."""
    return [x.id for x in propuestas if x.respuesta == "Yes" and (not x.citas or not x.evidencias)]


def palabras(t: str) -> set[str]:
    return set(tokens(t))
