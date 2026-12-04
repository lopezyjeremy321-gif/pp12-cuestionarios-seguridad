"""Pruebas de PP12: reglas del asistente (nunca «Yes» sin evidencia, «requires owner input» cuando no hay párrafo),
importadores (xlsx, csv, pdf), exportación al formato original, aprobación con historial y biblioteca, JS = Python, trust page,
cifras publicadas, contraste, palabras prohibidas y datos privados. Usa BM25 (sin modelo) salvo donde se indica."""
import csv
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from cuestionario.aprobacion import Biblioteca, Registro, aplicar_decision, resumen
from cuestionario.evaluar import leer_etiquetas
from cuestionario.exportar import BORRADOR, exportar, texto_comentario
from cuestionario.importar import importar
from cuestionario.politicas import Parrafo, leer_evidencias, leer_politicas
from cuestionario.rag import Indice
from cuestionario.responder import SIN_EVIDENCIA, proponer, respuesta_por_estado, yes_sin_evidencia
from cuestionario.trust import SUBPROCESADORES, datos_trust, estado_publico

ROOT = Path(__file__).resolve().parent.parent
ENT = ROOT / "datos" / "entrada"


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


TEXTO = {"texto/papel": ("#17202e", "#f4f5f7"), "texto/blanco": ("#17202e", "#ffffff"), "texto/th": ("#17202e", "#e8eaee"), "apagado/papel": ("#4a5262", "#f4f5f7"),
         "apagado/blanco": ("#4a5262", "#ffffff"), "enlace/papel": ("#0f6a5b", "#f4f5f7"), "enlace/blanco": ("#0f6a5b", "#ffffff"), "peligro": ("#a3321f", "#ffffff"),
         "héroe": ("#f2efe6", "#14213d"), "héroe apagado": ("#c4c9d6", "#14213d"), "héroe apagado/libro": ("#c4c9d6", "#1d2e52"), "registro": ("#f2b84b", "#14213d"),
         "botón": ("#14213d", "#f2b84b"), "botón ok": ("#ffffff", "#0f6a5b"), "yes": ("#0b4f43", "#d9f2ea"), "partial": ("#6b4a00", "#fbecc8"), "no": ("#2c3a57", "#e3e7f0"),
         "dueño": ("#8a2a1a", "#fde2dd"), "osc texto": ("#ece8de", "#0e131c"), "osc tarjeta": ("#ece8de", "#161d29"), "osc th": ("#ece8de", "#1e2735"),
         "osc apagado": ("#b9c0cc", "#161d29"), "osc apagado fondo": ("#b9c0cc", "#0e131c"), "osc enlace": ("#6fd6bf", "#0e131c"), "osc enlace tarjeta": ("#6fd6bf", "#161d29"),
         "osc peligro": ("#ff9e8c", "#161d29"), "osc héroe": ("#f2efe6", "#0a1020"), "osc héroe apagado": ("#c4c9d6", "#0a1020"), "osc registro": ("#f2b84b", "#0a1020"),
         "osc botón ok": ("#0e131c", "#6fd6bf"), "osc yes": ("#9ff0d8", "#12392f"), "osc partial": ("#ffd98a", "#3d2f0c"), "osc no": ("#c9d4ec", "#232f47"), "osc dueño": ("#ffc2b8", "#47201a")}
GRAFICOS = {"celda yes": ("#4cc3a5", "#1d2e52"), "celda partial": ("#f2b84b", "#1d2e52"), "celda no": ("#8fa1c7", "#1d2e52"), "celda dueño": ("#ff8a7a", "#1d2e52"),
            "punto cita mala": ("#14213d", "#4cc3a5")}
PROHIBIDAS = re.compile(r"\b(certificad[oa]s?|garantizad[oa]s?|certified|guaranteed)\b", re.I)
PRIVADOS = ("luisfeliz073", "lopezyjeremy321@gmail")


class Contraste(unittest.TestCase):
    def test_texto_45(self):
        malos = {k: round(ratio(a, b), 2) for k, (a, b) in TEXTO.items() if ratio(a, b) < 4.5}
        self.assertFalse(malos, malos)

    def test_graficos_3(self):
        malos = {k: round(ratio(a, b), 2) for k, (a, b) in GRAFICOS.items() if ratio(a, b) < 3}
        self.assertFalse(malos, malos)


class Politicas(unittest.TestCase):
    def test_biblioteca(self):
        ps, ev = leer_politicas(), leer_evidencias()
        self.assertEqual(len(ps), 106)
        self.assertEqual(len({p.politica for p in ps}), 10)
        for p in ps:
            self.assertIn(p.estado, ("implemented", "partial", "planned", "not_implemented"), p.id)
            self.assertTrue(p.texto, p.id)
            for e in p.evidencias:
                self.assertIn(e, ev, p.id)

    def test_etiquetas_apuntan_a_parrafos_reales(self):
        ids = {p.id for p in leer_politicas()}
        et = leer_etiquetas()
        self.assertEqual(len(et), 200)
        for k, v in et.items():
            for c in v["citas"]:
                self.assertIn(c, ids, k)


class Reglas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ps, cls.ev = leer_politicas(), leer_evidencias()
        cls.ix = Indice(cls.ps)          # solo BM25: las reglas no dependen del modelo

    def test_nunca_yes_sin_evidencia_en_200_preguntas(self):
        props = []
        for f in ("sig-lite-style-150.xlsx", "caiq-style-50.csv"):
            props += [proponer(self.ix, self.ev, q.id, q.dominio, q.texto) for q in importar(ENT / f).preguntas]
        self.assertEqual(len(props), 200)
        self.assertEqual(yes_sin_evidencia(props), [])
        for p in props:
            if p.respuesta:
                self.assertTrue(p.citas and p.cita_texto, p.id)        # toda respuesta cita su fuente
            else:
                self.assertEqual(p.explicacion, SIN_EVIDENCIA)
                self.assertTrue(p.revision)

    def test_implementado_sin_evidencia_no_es_yes(self):
        p = Parrafo("X-01", "POL-X", "X", "t", "texto", "implemented", [])
        self.assertEqual(respuesta_por_estado(p)[0], "Partial")
        self.assertEqual(respuesta_por_estado(Parrafo("X-02", "POL-X", "X", "t", "texto", "planned", []))[0], "No")

    def test_pregunta_sin_relacion_va_al_dueno(self):
        p = proponer(self.ix, self.ev, "Z-1", "", "What is the favourite colour of your mascot giraffe?")
        self.assertEqual((p.respuesta, p.explicacion, p.revision), ("", SIN_EVIDENCIA, True))

    def test_negacion_se_marca(self):
        p = proponer(self.ix, self.ev, "Z-2", "", "Do you sell customer data or use it for advertising?")
        self.assertEqual(p.citas, ["PRV-07"])
        self.assertTrue(any("negación" in m for m in p.motivos))


class Importar(unittest.TestCase):
    def test_tres_formatos(self):
        x, c, p = importar(ENT / "sig-lite-style-150.xlsx"), importar(ENT / "caiq-style-50.csv"), importar(ENT / "caiq-style-50.pdf")
        self.assertEqual((len(x.preguntas), len(c.preguntas), len(p.preguntas)), (150, 50, 50))
        self.assertEqual(x.meta["fila_cabecera"], 4)
        self.assertEqual([(q.id, q.dominio, q.texto) for q in c.preguntas], [(q.id, q.dominio, q.texto) for q in p.preguntas])

    def test_columnas_en_otro_orden_y_sin_respuesta(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "q.csv"
            f.write_text("Question,Ref\nDo you encrypt customer data at rest?,A1\nshort\n", encoding="utf-8")
            c = importar(f)
            self.assertEqual([(q.id, q.texto) for q in c.preguntas], [("A1", "Do you encrypt customer data at rest?")])
            out = exportar(c, [{"id": "A1", "respuesta": "Yes", "explicacion": "Per X.", "citas": ["CR-02"], "cita_texto": "POL-CR §CR-02", "evidencias": [], "estado": "approved"}], Path(d) / "o.csv")
            filas = list(csv.reader(out.read_text(encoding="utf-8").splitlines()))
            self.assertEqual(filas[0], ["Question", "Ref", "Response", "Comments"])
            self.assertEqual(filas[1][2], "Yes")


class Exportar(unittest.TestCase):
    def test_xlsx_mismo_formato_borrador_y_solo_aprobadas(self):
        from openpyxl import load_workbook
        c = importar(ENT / "sig-lite-style-150.xlsx")
        props = [{"id": q.id, "respuesta": "Yes", "explicacion": "Per POL-AC §AC-02 (MFA): text.", "citas": ["AC-02"], "cita_texto": "POL-AC §AC-02 «MFA»",
                  "evidencias": [{"id": "EV-05", "title": "IdP"}], "estado": "approved" if i == 0 else "pending"} for i, q in enumerate(c.preguntas)]
        with tempfile.TemporaryDirectory() as d:
            ws = load_workbook(exportar(c, props, Path(d) / "a.xlsx"))["Vendor Security Assessment"]
            self.assertEqual(ws["A1"].value[:26], "Vendor Security Assessment")       # el resto del archivo no cambia
            self.assertEqual(ws["D5"].value, "Yes")
            self.assertFalse(ws["E5"].value.startswith(BORRADOR))
            self.assertTrue(ws["E6"].value.startswith(BORRADOR))
            self.assertIn("Source: POL-AC §AC-02", ws["E5"].value)
            ws2 = load_workbook(exportar(c, props, Path(d) / "b.xlsx", solo_aprobadas=True))["Vendor Security Assessment"]
            self.assertEqual(ws2["D5"].value, "Yes")
            self.assertIn(ws2["D6"].value, (None, ""))


class Aprobacion(unittest.TestCase):
    BASE = {"id": "SQ-001", "pregunta": "Q?", "respuesta": "", "explicacion": SIN_EVIDENCIA, "citas": [], "cita_texto": "", "evidencias": [], "estado": "pending"}

    def test_reglas(self):
        with self.assertRaises(ValueError):
            aplicar_decision(self.BASE, "approve")
        with self.assertRaises(ValueError):
            aplicar_decision(self.BASE, "edit", {"respuesta": "Yes", "explicacion": "We do."})
        p = aplicar_decision(self.BASE, "edit", {"respuesta": "Yes", "explicacion": "The CTO is accountable.", "nota_evidencia": "Org chart 2026"})
        self.assertEqual((p["estado"], p["respuesta"]), ("edited", "Yes"))
        self.assertEqual(aplicar_decision(self.BASE, "reject")["estado"], "rejected")
        self.assertEqual(resumen([p, self.BASE])["listas_para_exportar"], 1)

    def test_historial_y_biblioteca(self):
        with tempfile.TemporaryDirectory() as d:
            reg = Registro(Path(d) / "h.jsonl")
            p = reg.decidir(self.BASE, "edit", "owner@demo", {"respuesta": "No", "explicacion": "Not yet."}, ahora="2026-12-02T10:00:00+00:00")
            p = reg.decidir(p, "edit", "owner@demo", {"respuesta": "Partial", "explicacion": "In progress."}, ahora="2026-12-02T10:05:00+00:00")
            h = reg.historial("SQ-001")
            self.assertEqual([(x["antes"]["respuesta"], x["despues"]["respuesta"]) for x in h], [("", "No"), ("No", "Partial")])
            b = Biblioteca(Path(d) / "b.json")
            with self.assertRaises(ValueError):
                b.agregar(self.BASE, "x", "2026-12-02")
            q = dict(p, pregunta="Do you encrypt customer data at rest in the database?")
            b.agregar(q, "owner@demo", "2026-12-02")
            b.guardar()
            b2 = Biblioteca(Path(d) / "b.json")
            self.assertIsNotNone(b2.buscar("Do you encrypt customer data at rest in your database?"))
            self.assertIsNone(b2.buscar("Do you run phishing simulations?"))

    def test_js_igual_que_python(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node no instalado")
        con_cita = dict(self.BASE, respuesta="Yes", explicacion="Per X.", citas=["AC-02"], cita_texto="POL-AC §AC-02 «MFA»", evidencias=[{"id": "EV-05", "title": "IdP"}])
        casos = [(self.BASE, "approve", {}), (self.BASE, "edit", {"respuesta": "Yes", "explicacion": "x"}), (self.BASE, "edit", {"respuesta": "Yes", "explicacion": "x", "nota_evidencia": "n"}),
                 (self.BASE, "edit", {"respuesta": "Maybe", "explicacion": "x"}), (self.BASE, "edit", {"respuesta": "No", "explicacion": "  "}), (con_cita, "approve", {}),
                 (con_cita, "edit", {"respuesta": "Yes", "explicacion": "y"}), (con_cita, "reject", {}), (con_cita, "nope", {})]

        def py(p, a, c):
            try:
                return aplicar_decision(p, a, c)
            except ValueError as e:
                return {"error": str(e)}
        js = (f"const P=require({json.dumps(str(ROOT / 'web' / 'aprobacion.js'))});const casos={json.dumps(casos, ensure_ascii=False)};"
              "const r=casos.map(([p,a,c])=>{try{return P.aplicarDecision(p,a,c)}catch(e){return {error:e.message}}});"
              "const res=P.resumen(r.filter(x=>!x.error));const com=r.filter(x=>!x.error).map(P.textoComentario);"
              "console.log(JSON.stringify({r,res,com}))")
        out = json.loads(subprocess.run([node, "-e", js], capture_output=True, text=True, encoding="utf-8", check=True).stdout)
        esperado = [py(*c) for c in casos]
        self.assertEqual(out["r"], esperado)
        ok = [x for x in esperado if "error" not in x]
        self.assertEqual(out["res"], resumen(ok))
        self.assertEqual(out["com"], [texto_comentario(x) for x in ok])


class Trust(unittest.TestCase):
    def test_solo_en_vigor_con_evidencia(self):
        ps = leer_politicas()
        por_id = {p.id: p for p in ps}
        for g in datos_trust(ps)["grupos"]:
            for c in g["controles"]:
                p = por_id[c["id"]]
                self.assertEqual(c["estado"] == "in_place", p.estado == "implemented" and bool(p.evidencias), c["id"])
        self.assertEqual(estado_publico(por_id["SD-09"]), "not_yet")
        self.assertEqual(estado_publico(por_id["ISP-09"]), "not_yet")

    def test_subprocesadores_iguales_a_la_politica(self):
        ven06 = next(p for p in leer_politicas() if p.id == "VEN-06").texto
        for nombre, _, _ in SUBPROCESADORES:
            self.assertIn(nombre, ven06)


class Resultados(unittest.TestCase):
    def test_criterios_publicados(self):
        f = ROOT / "verificacion" / "cuestionarios.json"
        if not f.exists():
            self.skipTest("falta correr scripts/responder_cuestionarios.py")
        r = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual(r["total_200"]["preguntas"], 200)
        self.assertGreaterEqual(r["total_200"]["propuestas_con_cita_correcta_pct"], 80)
        self.assertGreaterEqual(r["cuestionarios"]["cq"]["propuestas_con_cita_correcta_pct"], 80)    # conjunto de control
        self.assertEqual(r["yes_sin_evidencia_total"], [])
        self.assertTrue(r["pdf_igual_que_csv"])


class Textos(unittest.TestCase):
    def archivos(self):
        for base in ("web", "scripts", "cuestionario", "politicas", "datos", "tests"):
            for p in (ROOT / base).rglob("*"):
                if p.suffix in (".md", ".csv", ".py", ".js", ".html", ".css", ".json", ".txt") and "borradores" not in p.parts:
                    yield p
        yield from (ROOT / x for x in ("README.md", "README.en.md", "AGENTS.md", "DECISIONES.md", "PENDIENTES.md") if (ROOT / x).exists())

    def test_sin_palabras_prohibidas(self):
        malos = [(p.name, m.group(0)) for p in self.archivos() if p.name != "test_pp12.py" for m in PROHIBIDAS.finditer(p.read_text(encoding="utf-8"))]
        self.assertFalse(malos, malos)

    def test_sin_correos_privados(self):
        for p in self.archivos():
            if p.name == "test_pp12.py":
                continue
            t = p.read_text(encoding="utf-8").lower()
            for x in PRIVADOS:
                self.assertNotIn(x, t, p.name)


if __name__ == "__main__":
    unittest.main()
