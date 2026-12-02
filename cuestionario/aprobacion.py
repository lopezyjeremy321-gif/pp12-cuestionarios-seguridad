"""Aprobación humana por respuesta (con historial) y biblioteca de respuestas aprobadas reutilizables.

- `aplicar_decision` es la misma lógica que web/aprobacion.js (los tests comparan las dos con node).
- `Registro` guarda cada decisión en un JSONL que solo crece: quién, cuándo, qué había antes y qué quedó.
- `Biblioteca` guarda las respuestas aprobadas; una pregunta nueva casi igual (Jaccard de términos ≥ 0,8) recibe la respuesta
  aprobada como propuesta, que sigue necesitando aprobación (la pregunta del cliente puede pedir un matiz distinto).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .rag import tokens

ACCIONES = ("approve", "edit", "reject")
RESPUESTAS = ("Yes", "Partial", "No", "N/A")


def aplicar_decision(prop: dict, accion: str, cambios: dict | None = None) -> dict:
    """Devuelve una copia de la propuesta con la decisión aplicada. Reglas:
    - approve: no se puede aprobar una propuesta sin respuesta (las «requires owner input» se editan).
    - edit: la persona fija respuesta y explicación. Un «Yes» sin cita de política exige una nota de evidencia del dueño.
    - reject: la propuesta queda descartada y no entra en la biblioteca ni en la exportación."""
    cambios = cambios or {}
    if accion not in ACCIONES:
        raise ValueError("acción desconocida")
    p = dict(prop)
    if accion == "approve":
        if not p.get("respuesta"):
            raise ValueError("sin respuesta: hay que editarla antes de aprobar")
        p["estado"] = "approved"
    elif accion == "edit":
        r = cambios.get("respuesta", "")
        if r not in RESPUESTAS:
            raise ValueError("respuesta no válida")
        expl = (cambios.get("explicacion") or "").strip()
        if not expl:
            raise ValueError("falta la explicación")
        nota = (cambios.get("nota_evidencia") or "").strip()
        if r == "Yes" and not p.get("citas") and not nota:
            raise ValueError("un Yes sin cita necesita una nota de evidencia del dueño")
        p.update(respuesta=r, explicacion=expl, estado="edited")
        if nota:
            p["nota_evidencia"] = nota
    else:
        p["estado"] = "rejected"
    return p


def resumen(props: list[dict]) -> dict:
    out = {"total": len(props), "pending": 0, "approved": 0, "edited": 0, "rejected": 0, "listas_para_exportar": 0}
    for p in props:
        out[p.get("estado", "pending")] += 1
    out["listas_para_exportar"] = out["approved"] + out["edited"]
    return out


class Registro:
    def __init__(self, ruta: Path):
        self.ruta = Path(ruta)

    def decidir(self, prop: dict, accion: str, revisor: str, cambios: dict | None = None, ahora: str | None = None) -> dict:
        nueva = aplicar_decision(prop, accion, cambios)
        fila = {"ts": ahora or datetime.now(timezone.utc).isoformat(timespec="seconds"), "id": prop["id"], "accion": accion, "revisor": revisor,
                "antes": {k: prop.get(k) for k in ("respuesta", "explicacion", "estado")},
                "despues": {k: nueva.get(k) for k in ("respuesta", "explicacion", "estado", "nota_evidencia")}}
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")
        return nueva

    def historial(self, pid: str | None = None) -> list[dict]:
        if not self.ruta.exists():
            return []
        filas = [json.loads(x) for x in self.ruta.read_text(encoding="utf-8").splitlines() if x.strip()]
        return [f for f in filas if pid is None or f["id"] == pid]


def jaccard(a: str, b: str) -> float:
    x, y = set(tokens(a)), set(tokens(b))
    return len(x & y) / len(x | y) if x | y else 0.0


class Biblioteca:
    UMBRAL = 0.8

    def __init__(self, ruta: Path):
        self.ruta = Path(ruta)
        self.items = json.loads(self.ruta.read_text(encoding="utf-8")) if self.ruta.exists() else []

    def agregar(self, prop: dict, revisor: str, fecha: str) -> None:
        if prop.get("estado") not in ("approved", "edited"):
            raise ValueError("solo entran respuestas aprobadas o editadas por una persona")
        self.items = [i for i in self.items if i["pregunta"] != prop["pregunta"]]
        self.items.append({k: prop.get(k) for k in ("pregunta", "respuesta", "explicacion", "citas", "cita_texto", "evidencias", "nota_evidencia")}
                          | {"aprobada_por": revisor, "fecha": fecha})

    def buscar(self, pregunta: str) -> dict | None:
        mejor = max(self.items, key=lambda i: jaccard(pregunta, i["pregunta"]), default=None)
        return mejor if mejor and jaccard(pregunta, mejor["pregunta"]) >= self.UMBRAL else None

    def guardar(self) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.ruta.write_text(json.dumps(self.items, ensure_ascii=False, indent=1), encoding="utf-8")
