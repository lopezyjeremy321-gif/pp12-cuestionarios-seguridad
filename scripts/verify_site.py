"""Verificación de PP12 en el navegador: axe (WCAG 2.2 AA + buenas prácticas) en el caso EN/ES, la demo EN/ES y la trust page,
claro y oscuro; móvil 390 px sin scroll horizontal; la demo de aprobación usada de verdad (aprobar, intentar aprobar sin
respuesta, editar un «Yes» sin cita sin nota → error, con nota → editada, rechazar, recargar y conservar, exportar el CSV y leerlo);
archivos servidos. Junta todo con verificacion/cuestionarios.json en verificacion/resultados.json con el bloque «criterios».
Uso: python scripts/verify_site.py  (servidor local en 127.0.0.1:4620)"""
import csv
import functools
import io
import json
import re
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
PAGINAS = ("/security-questionnaire-assistant/", "/es/asistente-cuestionarios/", "/demo/", "/es/demo/", "/trust/", "/", "/es/")
PUERTO = 4620


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guess_type(self, path):
        return "text/javascript" if str(path).endswith(".js") else super().guess_type(path)


def esperar_demo(pg):
    pg.wait_for_selector("#demo[data-listo='1']")


def main():
    s = ThreadingHTTPServer(("127.0.0.1", PUERTO), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PUERTO}"
    out = {"axe": {}}
    axe = Axe()
    shots = ROOT / "docs" / "capturas"
    shots.mkdir(parents=True, exist_ok=True)
    errores = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            ctx = b.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 900})
            pg = ctx.new_page()
            for path in PAGINAS:
                pg.goto(base + path)
                if "demo" in path:
                    esperar_demo(pg)
                pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
                v = axe.run(pg, options={"runOnly": {"type": "tag", "values": TAGS}}).response["violations"]
                out["axe"][f"{path} {scheme}"] = [{"id": x["id"], "n": len(x["nodes"]), "target": x["nodes"][0]["target"]} for x in v]
            sufijo = "oscuro" if scheme == "dark" else "claro"
            pg.goto(base + PAGINAS[1])
            pg.screenshot(path=str(shots / f"pagina-{sufijo}.png"), full_page=(scheme == "light"))
            if scheme == "light":
                pg.goto(base + PAGINAS[0])
                pg.screenshot(path=str(ROOT / "web" / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
                pg.goto(base + "/trust/")
                pg.screenshot(path=str(shots / "trust-page.png"), full_page=True)
            ctx.close()

        # La demo usada de verdad
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errores.append(str(e)))
        pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
        pg.goto(base + "/demo/")
        esperar_demo(pg)
        demo = {"tarjetas": pg.locator("#lista > li").count()}
        pg.click("#q-SQ-042 .btn.ok")                                   # aprobar una propuesta con cita
        pg.click("#q-SQ-061 .btn.ok")
        demo["sin_respuesta_boton_desactivado"] = pg.locator("#q-SQ-001 .btn.ok").is_disabled()
        pg.click("#q-SQ-001 .acciones-item .btn:not(.ok):not(.no)")      # editar la de «requires owner input»
        pg.select_option("#r-SQ-001", "Yes")
        pg.fill("#e-SQ-001", "The CTO is the designated security officer and is accountable for information security.")
        pg.click("#q-SQ-001 form .btn.ok")
        demo["yes_sin_cita_sin_nota_error"] = pg.inner_text("#q-SQ-001 .error")
        pg.fill("#n-SQ-001", "Organization chart and CTO job description, 2026 (owner attestation)")
        pg.click("#q-SQ-001 form .btn.ok")
        demo["editada_estado"] = pg.get_attribute("#q-SQ-001", "class")
        pg.click("#q-SQ-126 .btn.no")                                   # rechazar el Yes equivocado (región)
        demo["contadores"] = pg.inner_text("#contadores")
        pg.select_option("#filtro", "dueno")
        demo["filtro_dueno"] = pg.locator("#lista > li").count()
        pg.select_option("#filtro", "todas")
        pg.locator("#q-SQ-001").scroll_into_view_if_needed()
        pg.screenshot(path=str(shots / "demo-aprobacion.png"))
        pg.reload()
        esperar_demo(pg)
        demo["tras_recargar"] = pg.inner_text("#contadores")
        demo["historial_sq001"] = pg.inner_text("#q-SQ-001 .hist") if pg.locator("#q-SQ-001 .hist").count() else ""
        with pg.expect_download() as d:
            pg.click("#exportar")
        filas = list(csv.reader(io.StringIO(Path(d.value.path()).read_text(encoding="utf-8"))))
        llenas = [f for f in filas[1:] if f[3]]
        demo["csv"] = {"filas": len(filas) - 1, "con_respuesta": [f[0] for f in llenas], "sin_borrador": all("DRAFT" not in f[4] for f in llenas),
                       "sq001": llenas[[f[0] for f in llenas].index("SQ-001")][4] if any(f[0] == "SQ-001" for f in llenas) else ""}
        with pg.expect_download() as d:
            pg.click("#biblioteca")
        demo["biblioteca"] = len(json.loads(Path(d.value.path()).read_text(encoding="utf-8")))
        archivos = {}
        for f in ("/files/entrada/sig-lite-style-150.xlsx", "/files/salida/sig-lite-style-150.respondido.xlsx", "/files/salida/caiq-style-50.respondido.csv",
                  "/files/cifras/cuestionarios.json", "/files/politicas/02-access-control.md", "/datos/propuestas-sq.json"):
            r = pg.request.get(base + f)
            archivos[f] = r.status == 200 and len(r.body()) > 500
        ctx.close()

        m = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark")
        pg = m.new_page()
        for path in PAGINAS:
            pg.goto(base + path)
            if "demo" in path:
                esperar_demo(pg)
            out[f"movil {path}"] = pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
        pg.goto(base + PAGINAS[1])
        pg.screenshot(path=str(shots / "movil-oscuro.png"))
        b.close()
    s.shutdown()
    out.update({"demo": demo, "archivos": archivos, "errores_js": errores})
    out["axe_total"] = sum(sum(x["n"] for x in v) for v in out["axe"].values())
    (ROOT / "verificacion" / "sitio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    pruebas = subprocess.run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=ROOT, capture_output=True, text=True)
    n = re.search(r"Ran (\d+) tests", pruebas.stderr)
    cq = json.loads((ROOT / "verificacion" / "cuestionarios.json").read_text(encoding="utf-8"))
    tot, ctrl, dev = cq["total_200"], cq["cuestionarios"]["cq"], cq["cuestionarios"]["sq"]
    res = {"fecha": "2026-12-02", "cuestionarios": {"total_200": {k: v for k, v in tot.items() if not isinstance(v, list)},
                                                     "sig_lite_estilo_150_ajuste": {k: dev[k] for k in ("cobertura_pct", "propuestas_con_cita_correcta_pct", "con_evidencia_registrada_pct", "a_revision_humana_pct", "respuesta_correcta_pct", "tiempo", "segundos_proceso")},
                                                     "caiq_estilo_50_control": {k: ctrl[k] for k in ("cobertura_pct", "propuestas_con_cita_correcta_pct", "con_evidencia_registrada_pct", "a_revision_humana_pct", "respuesta_correcta_pct", "tiempo", "segundos_proceso")},
                                                     "yes_incorrectos": tot["yes_incorrectos"], "yes_incorrectos_marcados": tot["yes_incorrectos_marcados_para_revision"]},
           "demo": demo, "axe_violaciones_total": out["axe_total"], "paginas_x_modos": len(out["axe"]), "errores_js": len(errores),
           "movil_sin_scroll_horizontal": all(v for k, v in out.items() if k.startswith("movil ")), "archivos": archivos,
           "pruebas": {"ejecutadas": int(n.group(1)) if n else 0, "ok": pruebas.returncode == 0, "saltadas": pruebas.stderr.count("skipped")}}
    res["criterios"] = {
        "cuestionario_de_150_o_mas_preguntas": dev["preguntas"] >= 150,
        "propuestas_con_cita_correcta_80_total": tot["propuestas_con_cita_correcta_pct"] >= 80,
        "propuestas_con_cita_correcta_80_control": ctrl["propuestas_con_cita_correcta_pct"] >= 80,
        "cero_yes_sin_evidencia": cq["yes_sin_evidencia_total"] == [],
        "sin_evidencia_va_al_dueno": tot["sin_evidencia_requiere_dueno"] > 0,
        "tiempo_medido_y_estimado": dev["segundos_proceso"] > 0 and dev["tiempo"]["manual_estimado_h"] > 0,
        "importa_xlsx_csv_pdf": cq["pdf_igual_que_csv"],
        "demo_aprobar_editar_rechazar": demo["contadores"].startswith("Approved 2 · Edited 1 · Rejected 1"),
        "demo_yes_sin_cita_exige_nota": bool(demo["yes_sin_cita_sin_nota_error"]) and "edited" in (demo["editada_estado"] or ""),
        "demo_historial_persiste": demo["tras_recargar"] == demo["contadores"] and "→" in demo["historial_sq001"],
        "demo_export_solo_aprobadas": sorted(demo["csv"]["con_respuesta"]) == ["SQ-001", "SQ-042", "SQ-061"] and demo["csv"]["sin_borrador"] and "Owner note" in demo["csv"]["sq001"],
        "biblioteca_de_aprobadas": demo["biblioteca"] == 3,
        "archivos_servidos": all(archivos.values()),
        "axe_0": out["axe_total"] == 0, "movil_ok": res["movil_sin_scroll_horizontal"], "sin_errores_js": not errores, "pruebas_ok": res["pruebas"]["ok"],
    }
    res["notas"] = {"yes_incorrectos": "Hay respuestas Yes con cita y evidencia reales que aun así son incorrectas (p. ej. preguntas en negativo); por eso cada respuesta necesita aprobación humana. Ver el caso de estudio."}
    (ROOT / "verificacion" / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res["criterios"], ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out["axe"].items() if v}, ensure_ascii=False))
    print(json.dumps(demo, ensure_ascii=False))


if __name__ == "__main__":
    main()
