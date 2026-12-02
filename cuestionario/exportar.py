"""Exporta el cuestionario en su formato original: escribe la respuesta y el comentario en las columnas del cliente (o las
añade si no existen) sin tocar nada más. Las respuestas que nadie ha aprobado salen marcadas «DRAFT — pending owner approval»
y, si `solo_aprobadas=True`, salen vacías. Un PDF no se puede rellenar: se exporta a CSV con las mismas columnas."""
from __future__ import annotations

import csv
import shutil
from pathlib import Path

from .importar import Cuestionario

BORRADOR = "DRAFT — pending owner approval. "


def texto_comentario(p: dict) -> str:
    cita = f" Source: {p['cita_texto']}." if p.get("cita_texto") else ""
    ev = (" Evidence: " + "; ".join(f"{e['id']} {e['title']}" for e in p.get("evidencias", [])) + ".") if p.get("evidencias") else ""
    nota = f" Owner note: {p['nota_evidencia']}." if p.get("nota_evidencia") else ""
    pref = "" if p.get("estado") in ("approved", "edited") else BORRADOR
    return f"{pref}{p['explicacion']}{cita}{ev}{nota}".strip()


def celdas(p: dict, solo_aprobadas: bool) -> tuple[str, str]:
    if p.get("estado") == "rejected" or (solo_aprobadas and p.get("estado") not in ("approved", "edited")):
        return "", ""
    return p.get("respuesta") or "", texto_comentario(p)


def exportar(c: Cuestionario, props: list[dict], destino: Path, solo_aprobadas: bool = False) -> Path:
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    por_id = {p["id"]: p for p in props}
    if c.formato == "xlsx":
        from openpyxl import load_workbook
        shutil.copy(c.ruta, destino)
        wb = load_workbook(destino)
        ws = wb[c.meta["hoja"]]
        cols = c.meta["columnas"]
        cr = cols["respuesta"] if cols["respuesta"] is not None else ws.max_column
        cc = cols["comentario"] if cols["comentario"] is not None else cr + 1
        if cols["respuesta"] is None:
            ws.cell(c.meta["fila_cabecera"], cr + 1, "Response")
        if cols["comentario"] is None:
            ws.cell(c.meta["fila_cabecera"], cc + 1, "Comments")
        for q in c.preguntas:
            r, com = celdas(por_id[q.id], solo_aprobadas)
            ws.cell(q.fila, cr + 1, r)
            ws.cell(q.fila, cc + 1, com)
        wb.save(destino)
        return destino
    if c.formato == "csv":
        with c.ruta.open(encoding="utf-8-sig", newline="") as f:
            filas = list(csv.reader(f))
        cols = c.meta["columnas"]
        cab = filas[c.meta["fila_cabecera"] - 1]
        cr = cols["respuesta"] if cols["respuesta"] is not None else len(cab)
        if cols["respuesta"] is None:
            cab.append("Response")
        cc = cols["comentario"] if cols["comentario"] is not None else len(cab)
        if cols["comentario"] is None:
            cab.append("Comments")
        for q in c.preguntas:
            fila = filas[q.fila - 1]
            fila += [""] * (max(cr, cc) + 1 - len(fila))
            fila[cr], fila[cc] = celdas(por_id[q.id], solo_aprobadas)
        with destino.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(filas)
        return destino
    # PDF → CSV
    destino = destino.with_suffix(".csv")
    with destino.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Domain", "Question", "Response", "Comments"])
        for q in c.preguntas:
            w.writerow([q.id, q.dominio, q.texto, *celdas(por_id[q.id], solo_aprobadas)])
    return destino
