"""Datos de la trust page pública (estática) de Rutas Logísticas SaaS (demo), sacados de las MISMAS políticas y del registro de
evidencias que usa el asistente: si un control no está implementado con evidencia, la página no lo presenta como vigente."""
from __future__ import annotations

from .politicas import Parrafo

EMPRESA = "Rutas Logísticas SaaS (demo)"
CONTACTO = "security@rutas-logisticas.test"   # dominio .test reservado: no existe, es parte de la demo
# Igual que VEN-06 (un test comprueba que cada nombre aparece en ese párrafo).
SUBPROCESADORES = [
    ("Amazon Web Services", "Hosting, database, backups", "United States"),
    ("Google Workspace", "Email and documents", "United States"),
    ("Postmark", "Transactional email", "United States"),
    ("Sentry", "Error monitoring", "United States"),
]
# Documentos que se comparten bajo NDA (evidencias del registro).
DOCS_NDA = [("EV-01", "Security policy set"), ("EV-18", "Incident response plan"), ("EV-21", "Business continuity plan with RPO/RTO"),
            ("EV-23", "Architecture and availability overview"), ("EV-26", "Data processing agreement"), ("EV-19", "Cloud provider audit report review")]
# Qué controles salen en la página, agrupados como los lee un comprador.
GRUPOS = [
    ("Access", ["AC-01", "AC-02", "AC-05", "AC-06", "AC-11", "AC-13"]),
    ("Encryption", ["CR-01", "CR-02", "CR-04", "CR-05"]),
    ("Infrastructure and monitoring", ["OPS-01", "OPS-03", "OPS-05", "OPS-08", "OPS-09"]),
    ("Development", ["SD-02", "SD-03", "SD-04", "SD-09"]),
    ("Resilience", ["BC-02", "BC-04", "BC-05", "BC-06"]),
    ("Incidents", ["IR-01", "IR-05", "IR-08"]),
    ("People and vendors", ["HR-02", "HR-04", "VEN-02", "VEN-04"]),
    ("Privacy", ["PRV-03", "PRV-04", "PRV-05", "PRV-07"]),
    ("Independent assurance", ["ISP-09"]),
]


def estado_publico(p: Parrafo) -> str:
    """in_place solo con estado implementado Y evidencia registrada."""
    if p.estado == "implemented" and p.evidencias:
        return "in_place"
    if p.estado in ("implemented", "partial"):
        return "in_progress"
    return "not_yet"


def datos_trust(parrafos: list[Parrafo]) -> dict:
    por_id = {p.id: p for p in parrafos}
    grupos = [{"nombre": n, "controles": [{"id": i, "titulo": por_id[i].titulo, "estado": estado_publico(por_id[i]), "texto": por_id[i].texto} for i in ids]}
              for n, ids in GRUPOS]
    return {"empresa": EMPRESA, "contacto": CONTACTO, "subprocesadores": SUBPROCESADORES, "docs_nda": DOCS_NDA, "grupos": grupos}
