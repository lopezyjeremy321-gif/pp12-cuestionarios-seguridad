"""Corre el asistente sobre los tres cuestionarios de entrada, exporta los borradores en su formato original y mide.

Salidas:
  salida/*.respondido.(xlsx|csv)     cuestionarios rellenados en borrador (cada respuesta marcada DRAFT hasta que el dueño apruebe)
  salida/propuestas-*.json           propuestas con cita, evidencias, confianza y motivo de revisión
  verificacion/cuestionarios.json    cifras medidas contra datos/etiquetas.txt
  datos/indice/vectores.json         la base vectorial (densos + BM25) de los 106 párrafos
Uso: python scripts/responder_cuestionarios.py
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from cuestionario.evaluar import evaluar, leer_etiquetas  # noqa: E402
from cuestionario.exportar import exportar  # noqa: E402
from cuestionario.importar import importar  # noqa: E402
from cuestionario.politicas import leer_evidencias, leer_politicas  # noqa: E402
from cuestionario.rag import Indice, intentar_embebedor  # noqa: E402
from cuestionario.responder import proponer, yes_sin_evidencia  # noqa: E402

ENTRADAS = [("sq", "sig-lite-style-150.xlsx", "desarrollo"), ("cq", "caiq-style-50.csv", "control"), ("cq-pdf", "caiq-style-50.pdf", "control (PDF)")]
# Estimaciones de tiempo humano [inferencia, sin fuente: Jeremy debe validarlas con el primer cuestionario real]
MIN_MANUAL_POR_PREGUNTA = 5        # buscar en las políticas, redactar y citar a mano
MIN_REVISAR_PROPUESTA = 1          # leer la propuesta y su cita, aprobar
MIN_REVISAR_MARCADA = 4            # propuesta marcada para revisión: comprobar, editar
MIN_DUENO = 10                     # «requires owner input»: preguntar al dueño y redactar


def main():
    t0 = time.perf_counter()
    parrafos, evid = leer_politicas(), leer_evidencias()
    emb = intentar_embebedor()
    if emb is None:
        print("AVISO: sin fastembed/modelo; se usa solo BM25 (las cifras publicadas son con el modelo denso)")
    ix = Indice(parrafos, emb)
    t_indice = time.perf_counter() - t0
    (ROOT / "datos" / "indice").mkdir(parents=True, exist_ok=True)
    (ROOT / "datos" / "indice" / "vectores.json").write_text(json.dumps(ix.exportar(), ensure_ascii=False), encoding="utf-8")
    et = leer_etiquetas()
    out = {"fecha": "2026-12-02", "politicas": len({p.politica for p in parrafos}), "parrafos": len(parrafos), "evidencias": len(evid),
           "modelo": {"denso": "BAAI/bge-small-en-v1.5 (fastembed, CPU)" if emb else None, "lexico": "BM25 + sinónimos", "llm": "ninguno: respuesta extractiva"},
           "segundos_indice": round(t_indice, 2), "cuestionarios": {}}
    salida = ROOT / "salida"
    salida.mkdir(exist_ok=True)
    todas = []
    for clave, nombre, papel in ENTRADAS:
        t1 = time.perf_counter()
        c = importar(ROOT / "datos" / "entrada" / nombre)
        props = [proponer(ix, evid, q.id, q.dominio, q.texto) for q in c.preguntas]
        segs = time.perf_counter() - t1
        dic = [p.dict() for p in props]
        destino = exportar(c, dic, salida / nombre.replace(".pdf", "-from-pdf.pdf").replace(".", ".respondido.", 1))
        (salida / f"propuestas-{clave}.json").write_text(json.dumps(dic, ensure_ascii=False, indent=1), encoding="utf-8")
        m = evaluar(props, et)
        flag = sum(1 for p in props if p.revision and p.respuesta)
        normal = sum(1 for p in props if not p.revision)
        dueno = sum(1 for p in props if not p.respuesta)
        manual_h = len(props) * MIN_MANUAL_POR_PREGUNTA / 60
        asistido_h = (normal * MIN_REVISAR_PROPUESTA + flag * MIN_REVISAR_MARCADA + dueno * MIN_DUENO) / 60 + segs / 3600
        m.update({"papel": papel, "archivo": nombre, "formato": c.formato, "exportado": destino.name, "segundos_proceso": round(segs, 2),
                  "tiempo": {"manual_estimado_h": round(manual_h, 1), "asistido_estimado_h": round(asistido_h, 1),
                             "ahorro_pct": round(100 * (1 - asistido_h / manual_h), 1), "supuestos_min": {"manual_por_pregunta": MIN_MANUAL_POR_PREGUNTA,
                             "revisar_propuesta": MIN_REVISAR_PROPUESTA, "revisar_marcada": MIN_REVISAR_MARCADA, "dueno": MIN_DUENO}, "nota": "[inferencia] minutos humanos estimados, no medidos"}})
        out["cuestionarios"][clave] = m
        if clave != "cq-pdf":
            todas += props
        print(f"{nombre}: {len(props)} preguntas en {segs:.1f} s · cobertura {m['cobertura_pct']} % · cita correcta {m['propuestas_con_cita_correcta_pct']} % · revisión {m['a_revision_humana_pct']} %")
    a = json.loads((salida / "propuestas-cq.json").read_text(encoding="utf-8"))
    b = json.loads((salida / "propuestas-cq-pdf.json").read_text(encoding="utf-8"))
    out["pdf_igual_que_csv"] = [(x["id"], x["respuesta"], x["citas"]) for x in a] == [(x["id"], x["respuesta"], x["citas"]) for x in b]
    tot = evaluar(todas, et)
    tot.pop("errores_de_cita")
    out["total_200"] = tot
    out["yes_sin_evidencia_total"] = yes_sin_evidencia(todas)
    out["segundos_total"] = round(time.perf_counter() - t0, 1)
    (ROOT / "verificacion" / "cuestionarios.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in tot.items() if not isinstance(v, list)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
