"""Recuperación sobre los párrafos de política: BM25 con un vocabulario de sinónimos de seguridad, sin red ni API.

El índice se guarda como vectores dispersos (término → peso BM25 por párrafo) en verificacion/indice.json para poder
inspeccionarlo. `cobertura` mide qué parte del peso (idf) de la pregunta aparece en el párrafo: si es baja no hay evidencia.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .politicas import Parrafo

PARADAS = set("""a an the and or of to in on for by with at from as is are be been being was were do does did done you your yours
we our ours us they their them it its this that these those there here which what who whom whose when where why how any all
each every some such no not nor only own same so than too very can will would should could may might must shall has have had
having if then else also about into over under within without per via e g eg i ie etc one two more most other others
company companies organization organizations provider providers service services yes please describe whether state
example including include includes approximately currently least ever""".split())

# Sinónimos: cada clave se añade a la consulta cuando aparece su variante (después de normalizar). Ajustado SOLO con el
# cuestionario de desarrollo (SQ); el de control (CQ) no se usó para escribir esta lista.
SINONIMOS = {
    "mfa": ["multi", "factor", "authentication"], "2fa": ["multi", "factor"], "two-factor": ["multi", "factor"],
    "sso": ["single", "sign"], "saml": ["sso", "single", "sign"], "openid": ["sso", "single", "sign"],
    "pentest": ["penetration"], "penetration": ["pentest"],
    "dpo": ["data", "protection", "officer"], "privacy": ["data", "protection"],
    "subprocessor": ["vendor", "subprocessors"], "supplier": ["vendor"], "subcontractor": ["vendor", "subprocessor"], "third": ["vendor"],
    "tls": ["transit", "encrypt"], "transport": ["transit", "tls"],
    "rest": ["encrypt"], "byok": ["customer", "managed", "key"],
    "ddos": ["denial", "service"], "denial": ["ddos"],
    "waf": ["web", "application", "firewall"], "ids": ["intrusion", "detection"], "intrusion": ["detection", "threat"],
    "laptop": ["device", "endpoint"], "device": ["laptop", "endpoint"], "endpoint": ["laptop", "device"],
    "staff": ["employee"], "personnel": ["employee"], "hire": ["onboard", "employee"], "joiner": ["onboard"],
    "departure": ["offboard", "terminat", "leav"], "leav": ["offboard", "terminat"], "terminat": ["offboard"],
    "malware": ["anti", "malware"], "antivirus": ["anti", "malware"],
    "rto": ["recovery", "time", "objective"], "rpo": ["recovery", "point", "objective"],
    "breach": ["incident", "notif"], "notify": ["notif"], "notif": ["notify"],
    "screening": ["background", "check"], "background": ["screening"],
    "patch": ["patch", "update"], "update": ["patch"],
    "region": ["location", "stored"], "countri": ["location", "region"], "location": ["region"],
    "clock": ["time", "synchroniz"], "synchroniz": ["time"],
    "segment": ["segmentation", "network"], "segmentation": ["segment"],
    "tabletop": ["exercise", "test"], "exercise": ["test", "tabletop"],
    "train": ["training"], "awareness": ["training"],
    "insurance": ["insurance", "cyber"], "attestation": ["soc", "audit", "independent"], "soc": ["attestation", "audit"],
    "iso": ["27001", "audit"], "27001": ["iso"],
    "wipe": ["wipe", "dispos"], "destroy": ["dispos", "wipe"], "dispos": ["wipe"],
    "inventory": ["inventory", "asset"], "hardware": ["asset", "laptop"],
    "classification": ["classif"], "classif": ["classification"], "label": ["classif"],
    "hash": ["bcrypt", "password"], "salt": ["hash", "bcrypt"],
    "acknowledg": ["acknowledge"], "privileg": ["admin", "privileged"], "admin": ["privileged", "administrative"],
    "administrative": ["privileged", "admin"], "approval": ["approv"],
    "restor": ["restore", "backup"], "backup": ["backups"],
    "isolat": ["tenant", "isolation"], "tenant": ["isolation"],
    "version": ["version"], "regulation": ["legal", "regulatory"], "law": ["legal", "regulatory"],
    "retain": ["retention"], "retention": ["retain"],
    "datacent": ["physical", "data", "center"], "office": ["office", "physical"], "wi-fi": ["wireless"], "wifi": ["wireless"],
    "remote": ["remote", "home"], "home": ["remote"],
}

SUFIJOS = ("ations", "ation", "ments", "ment", "ings", "ing", "ions", "ion", "ies", "ied", "ers", "ed", "es", "er", "ly", "s")


def raiz(p: str) -> str:
    for s in SUFIJOS:
        if p.endswith(s) and len(p) - len(s) >= 4:
            return p[: -len(s)]
    return p


def tokens(texto: str) -> list[str]:
    t = texto.lower().replace("multi-factor", "multi factor").replace("sign-on", "sign on").replace("e-mail", "email")
    return [raiz(w) for w in re.findall(r"[a-z0-9][a-z0-9\-]*[a-z0-9]|[a-z0-9]", t) if w not in PARADAS]


def expandir(tok: list[str]) -> list[str]:
    extra = []
    for t in tok:
        for s in SINONIMOS.get(t, []):
            extra.append(raiz(s))
    return tok + [x for x in extra if x not in tok]


@dataclass
class Resultado:
    parrafo: Parrafo
    puntaje: float
    cobertura: float
    similitud: float | None = None     # coseno con el embedding denso (None si no hay modelo)


MODELO_DENSO = "BAAI/bge-small-en-v1.5"   # MIT, ONNX vía fastembed, se ejecuta en CPU sin clave ni red tras la 1.ª descarga
PESO_BM25 = 0.3                           # puntaje = coseno + 0.3 · BM25/máx(BM25)  (ajustado con SQ)


class Embebedor:
    """Envoltorio de fastembed. La caché del modelo vive fuera del repo (D:/ClaudeBrain/cache/fastembed o FASTEMBED_CACHE)."""

    def __init__(self, cache: str | None = None):
        import os
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
        os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
        from fastembed import TextEmbedding
        self.modelo = TextEmbedding(MODELO_DENSO, cache_dir=cache or os.environ.get("FASTEMBED_CACHE", "D:/ClaudeBrain/cache/fastembed"))

    def pasajes(self, textos: list[str]) -> list[list[float]]:
        return [list(map(float, v)) for v in self.modelo.passage_embed(textos)]

    def consultas(self, textos: list[str]) -> list[list[float]]:
        return [list(map(float, v)) for v in self.modelo.query_embed(textos)]


def intentar_embebedor() -> Embebedor | None:
    try:
        return Embebedor()
    except Exception:          # sin fastembed o sin el modelo: se usa solo BM25
        return None


class Indice:
    def __init__(self, parrafos: list[Parrafo], embebedor: Embebedor | None = None, k1: float = 1.4, b: float = 0.6):
        self.parrafos = parrafos
        self.embebedor = embebedor
        self.densos = embebedor.pasajes([f"{p.titulo}. {p.texto}" for p in parrafos]) if embebedor else None
        self.k1, self.b = k1, b
        self.docs = [Counter(tokens(f"{p.titulo} {p.titulo} {p.texto}")) for p in parrafos]
        self.largo = [sum(d.values()) for d in self.docs]
        self.medio = sum(self.largo) / len(self.largo)
        n = len(self.docs)
        df = Counter(t for d in self.docs for t in d)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.idf_desconocido = math.log(1 + (n + 0.5) / 0.5)
        self.vectores = [{t: self._peso(i, t) for t in d} for i, d in enumerate(self.docs)]

    def _peso(self, i: int, t: str) -> float:
        tf = self.docs[i][t]
        return self.idf[t] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * self.largo[i] / self.medio))

    def buscar(self, pregunta: str, k: int = 3, vector: list[float] | None = None) -> list[Resultado]:
        base = tokens(pregunta)
        q = expandir(base)
        bm = [sum(v.get(t, 0.0) for t in q) for v in self.vectores]
        sims = None
        if self.densos is not None:
            vq = vector or self.embebedor.consultas([pregunta])[0]
            sims = [sum(a * b for a, b in zip(vq, d)) for d in self.densos]
            mx = max(bm) or 1.0
            puntajes = [s + PESO_BM25 * x / mx for s, x in zip(sims, bm)]
        else:
            puntajes = bm
        orden = sorted((i for i in range(len(puntajes)) if puntajes[i] > 0), key=lambda i: -puntajes[i])
        # Cobertura con los términos ORIGINALES de la pregunta: un sinónimo ayuda a encontrar, pero no cuenta como evidencia.
        unicos = list(dict.fromkeys(base))
        total = sum(self.idf.get(t, self.idf_desconocido) for t in unicos) or 1.0
        res = []
        for i in orden[:k]:
            d = self.docs[i]
            hit = sum(self.idf.get(t, 0) for t in unicos if t in d or any(raiz(x) in d for x in SINONIMOS.get(t, [])))
            res.append(Resultado(self.parrafos[i], round(puntajes[i], 4), round(hit / total, 3), round(sims[i], 4) if sims else None))
        return res

    def exportar(self) -> dict:
        return {"modelo_lexico": "BM25 (k1=%.1f, b=%.1f) con sinónimos" % (self.k1, self.b),
                "modelo_denso": MODELO_DENSO if self.densos is not None else None, "parrafos": [p.id for p in self.parrafos],
                "densos": [[round(x, 5) for x in v] for v in self.densos] if self.densos is not None else None,
                "lexicos": [{t: round(w, 4) for t, w in sorted(v.items())} for v in self.vectores]}
