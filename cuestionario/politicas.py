"""Lee la biblioteca de políticas (markdown) y el registro de evidencias de Rutas Logísticas SaaS (demo).

Cada párrafo de política tiene la forma:
    ## AC-02 · Multi-factor authentication for employees
    texto...
    > Control status: Implemented · Evidence: EV-05, EV-06
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
POLITICAS = RAIZ / "politicas"
ESTADOS = {"implemented": "implemented", "partial": "partial", "planned": "planned", "not implemented": "not_implemented"}


@dataclass
class Parrafo:
    id: str
    politica: str          # p. ej. POL-AC
    politica_titulo: str   # p. ej. Access Control Policy
    titulo: str
    texto: str
    estado: str            # implemented | partial | planned | not_implemented
    evidencias: list[str] = field(default_factory=list)
    archivo: str = ""

    @property
    def cita(self) -> str:
        return f"{self.politica} §{self.id} «{self.titulo}»"


def leer_politicas(carpeta: Path = POLITICAS) -> list[Parrafo]:
    out: list[Parrafo] = []
    for f in sorted(carpeta.glob("*.md")):
        lineas = f.read_text(encoding="utf-8").splitlines()
        cab = re.match(r"# (POL-[A-Z]+) · (.+)", lineas[0])
        if not cab:
            raise ValueError(f"{f.name}: falta la cabecera «# POL-XX · Título»")
        pol, pol_t = cab.groups()
        actual = None
        for ln in lineas[1:]:
            m = re.match(r"## ([A-Z]+-\d+) · (.+)", ln)
            if m:
                actual = {"id": m.group(1), "titulo": m.group(2).strip(), "texto": []}
                continue
            if actual is None:
                continue
            m = re.match(r"> Control status: ([A-Za-z ]+?) · Evidence: (.+)", ln)
            if m:
                estado = ESTADOS[m.group(1).strip().lower()]
                ev = [] if m.group(2).strip().lower() == "none" else [x.strip() for x in m.group(2).split(",")]
                out.append(Parrafo(actual["id"], pol, pol_t, actual["titulo"], " ".join(actual["texto"]).strip(), estado, ev, f.name))
                actual = None
            elif ln.strip():
                actual["texto"].append(ln.strip())
    ids = [p.id for p in out]
    if len(ids) != len(set(ids)):
        raise ValueError("ids de párrafo repetidos")
    return out


def leer_evidencias(ruta: Path = POLITICAS / "evidencias.json") -> dict[str, dict]:
    return {e["id"]: e for e in json.loads(ruta.read_text(encoding="utf-8"))["evidencias"]}
