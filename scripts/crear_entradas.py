"""Crea los cuestionarios de entrada en sus formatos «de cliente» a partir de los borradores CSV (preguntas propias):
- datos/entrada/sig-lite-style-150.xlsx  (150 preguntas, cabecera en la fila 4, como suelen llegar)
- datos/entrada/caiq-style-50.csv        (50 preguntas, columnas en otro orden)
- datos/entrada/caiq-style-50.pdf        (las mismas 50, en PDF de texto, para probar el importador de PDF)
Uso: python scripts/crear_entradas.py"""
import csv
import html
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
BOR = ROOT / "datos" / "borradores"
ENT = ROOT / "datos" / "entrada"


def leer(n):
    with (BOR / n).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    ENT.mkdir(parents=True, exist_ok=True)
    sig, caiq = leer("sig_style.csv"), leer("caiq_style.csv")
    assert len(sig) == 150 and len(caiq) == 50, (len(sig), len(caiq))

    wb = Workbook()
    ws = wb.active
    ws.title = "Vendor Security Assessment"
    ws["A1"] = "Vendor Security Assessment (demo) — questions written for this project, not taken from SIG or CAIQ"
    ws["A1"].font = Font(bold=True, size=13)
    ws["A2"] = "Customer: Fictitious enterprise buyer (demo) · Vendor: Rutas Logísticas SaaS (demo) · Due in 10 business days"
    cab = ["#", "Domain", "Question", "Response (Yes/No/Partial/N/A)", "Comments / Evidence"]
    ws.append([])
    ws.append(cab)
    for c in ws[4]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F3B57")
    for r in sig:
        ws.append([r["id"], r["domain"], r["question"], "", ""])
    for col, w in zip("ABCDE", (10, 30, 80, 18, 60)):
        ws.column_dimensions[col].width = w
    for fila in ws.iter_rows(min_row=5):
        fila[2].alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(ENT / "sig-lite-style-150.xlsx")

    with (ENT / "caiq-style-50.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Control ID", "Domain", "Assessment Question", "Answer", "Notes"])
        for r in caiq:
            w.writerow([r["id"], r["domain"], r["question"], "", ""])

    partes, dom = [], None
    for r in caiq:
        if r["domain"] != dom:
            dom = r["domain"]
            partes.append(f"<h2>Domain: {html.escape(dom)}</h2>")
        partes.append(f"<p>{r['id']} {html.escape(r['question'])}</p>")
    doc = ("<!doctype html><meta charset='utf-8'><style>body{font:11pt Arial;margin:0}h1{font-size:15pt}h2{font-size:12pt;margin:14pt 0 4pt}"
           "p{margin:0 0 6pt}</style><h1>Cloud Service Self-Assessment (demo)</h1><p>Questions written for this project; not taken from CAIQ.</p>"
           + "".join(partes))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.set_content(doc)
        pg.pdf(path=str(ENT / "caiq-style-50.pdf"), format="Letter", margin={"top": "18mm", "bottom": "18mm", "left": "18mm", "right": "18mm"})
        b.close()
    print("entradas listas:", [x.name for x in ENT.iterdir()])


if __name__ == "__main__":
    main()
