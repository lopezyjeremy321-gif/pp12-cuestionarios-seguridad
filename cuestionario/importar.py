"""Importa cuestionarios en Excel (.xlsx), CSV o PDF y devuelve las preguntas con lo necesario para exportar en el mismo formato.

Detecta la fila de cabecera buscando una columna de pregunta («question», «assessment question», «pregunta», «control question»)
y, si existen, columnas de id, dominio, respuesta y comentarios. Las filas sin texto de pregunta se ignoran.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

CAB_PREGUNTA = ("question", "assessment question", "control question", "pregunta")
CAB_ID = ("id", "#", "question id", "control id", "ref", "no.")
CAB_DOMINIO = ("domain", "category", "section", "dominio")
CAB_RESPUESTA = ("answer", "response", "response (yes/no/partial/n/a)", "respuesta")
CAB_COMENTARIO = ("comments", "notes", "comments / evidence", "explanation", "comentarios")


@dataclass
class Pregunta:
    id: str
    dominio: str
    texto: str
    fila: int = 0           # fila (1-based) en la hoja o el CSV; 0 en PDF


@dataclass
class Cuestionario:
    ruta: Path
    formato: str            # xlsx | csv | pdf
    preguntas: list[Pregunta]
    meta: dict = field(default_factory=dict)   # hoja, fila de cabecera, columnas


def _norm(x) -> str:
    return re.sub(r"\s+", " ", str(x or "")).strip().lower()


def _columnas(cab: list[str]) -> dict:
    c = [_norm(x) for x in cab]

    def buscar(opciones):
        for i, x in enumerate(c):
            if x in opciones:
                return i
        for i, x in enumerate(c):
            if any(x.startswith(o) for o in opciones if len(o) > 3):
                return i
        return None
    return {"pregunta": buscar(CAB_PREGUNTA), "id": buscar(CAB_ID), "dominio": buscar(CAB_DOMINIO),
            "respuesta": buscar(CAB_RESPUESTA), "comentario": buscar(CAB_COMENTARIO)}


def _filas_a_preguntas(filas: list[list], prefijo: str) -> tuple[list[Pregunta], dict]:
    for i, fila in enumerate(filas):
        cols = _columnas([str(x) if x is not None else "" for x in fila])
        if cols["pregunta"] is not None:
            break
    else:
        raise ValueError("no encuentro la columna de la pregunta")
    preguntas = []
    for j, fila in enumerate(filas[i + 1:], start=i + 2):
        txt = str(fila[cols["pregunta"]] or "").strip() if cols["pregunta"] < len(fila) else ""
        if len(txt) < 8:
            continue
        pid = str(fila[cols["id"]]).strip() if cols["id"] is not None and fila[cols["id"]] not in (None, "") else f"{prefijo}{len(preguntas) + 1:03d}"
        dom = str(fila[cols["dominio"]]).strip() if cols["dominio"] is not None and fila[cols["dominio"]] else ""
        preguntas.append(Pregunta(pid, dom, re.sub(r"\s+", " ", txt), j))
    return preguntas, {"fila_cabecera": i + 1, "columnas": cols}


def importar(ruta: str | Path) -> Cuestionario:
    ruta = Path(ruta)
    ext = ruta.suffix.lower()
    if ext == ".xlsx":
        from openpyxl import load_workbook
        wb = load_workbook(ruta, read_only=True, data_only=True)
        for ws in wb.worksheets:
            filas = [list(r) for r in ws.iter_rows(values_only=True)]
            try:
                preguntas, meta = _filas_a_preguntas(filas, "Q")
            except ValueError:
                continue
            meta["hoja"] = ws.title
            return Cuestionario(ruta, "xlsx", preguntas, meta)
        raise ValueError(f"{ruta.name}: ninguna hoja tiene columna de pregunta")
    if ext == ".csv":
        with ruta.open(encoding="utf-8-sig", newline="") as f:
            filas = list(csv.reader(f))
        preguntas, meta = _filas_a_preguntas(filas, "Q")
        meta["cabecera"] = filas[meta["fila_cabecera"] - 1]
        return Cuestionario(ruta, "csv", preguntas, meta)
    if ext == ".pdf":
        return Cuestionario(ruta, "pdf", _importar_pdf(ruta), {})
    raise ValueError(f"formato no soportado: {ext}")


def _importar_pdf(ruta: Path) -> list[Pregunta]:
    """PDF de texto (no escaneado): cada pregunta empieza con un id tipo «CQ-01» o «12.» al inicio de línea y puede ocupar
    varias líneas. Una línea que parece título de dominio (sin signo de interrogación, termina en «:») cambia el dominio."""
    from pypdf import PdfReader
    texto = "\n".join(p.extract_text() or "" for p in PdfReader(str(ruta)).pages)
    preguntas, dominio, actual = [], "", None
    for ln in texto.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        m = re.match(r"^([A-Z]{1,4}-\d{1,4}|\d{1,4}\.)\s+(.*)$", ln)
        if m:
            if actual:
                preguntas.append(actual)
            actual = Pregunta(m.group(1).rstrip("."), dominio, m.group(2).strip())
        elif ln.startswith("Domain:"):
            if actual:
                preguntas.append(actual)
                actual = None
            dominio = ln.split(":", 1)[1].strip()
        elif actual:
            sep = "" if actual.texto.endswith("-") else " "      # «up-» + «to-date»: el guion era del texto, no un corte
            actual.texto = f"{actual.texto}{sep}{ln}".strip()
    if actual:
        preguntas.append(actual)
    return [p for p in preguntas if len(p.texto) >= 8]
