# AGENTS.md · PP12 Asistente de cuestionarios de seguridad + trust page

Prompt de origen: «PP13» en `prompts/PROMPTS-PORTAFOLIO-11-20.md` (en la lista auditada es P12, «SE QUEDA»). Todo con datos ficticios.

| Qué | Dónde / comando |
|---|---|
| Políticas (EN) con estado y evidencias por párrafo | `politicas/*.md`, registro `politicas/evidencias.json` |
| Preguntas propias (borrador `claude -p`) y verdad etiquetada a mano | `datos/borradores/*.csv`, `datos/etiquetas.txt` |
| Cuestionarios de entrada (xlsx, csv, pdf) | `python scripts/crear_entradas.py` → `datos/entrada/` |
| Importar / buscar / proponer / aprobar / exportar | `cuestionario/importar.py`, `rag.py`, `responder.py`, `aprobacion.py`, `exportar.py` |
| Corrida medida | `python scripts/responder_cuestionarios.py` → `salida/`, `verificacion/cuestionarios.json`, `datos/indice/vectores.json` |
| Trust page | datos en `cuestionario/trust.py`, página `/trust/` |
| Sitio | `python scripts/build_site.py` → `site/` (Vercel `pp12-cuestionarios-seguridad`, Root Directory `site`) |
| Verificación en navegador (puerto 4620) | `python scripts/verify_site.py` → `verificacion/resultados.json`, `docs/capturas/` |
| Pruebas | `python -m unittest discover -s tests -t .` (sin modelo: usan BM25) |

## Reglas
- Nunca una respuesta «Yes» sin cita y sin evidencia registrada (`yes_sin_evidencia` debe ser `[]`; hay test).
- Si no hay párrafo que cubra la pregunta: «No evidence found — requires owner input». Nunca declarar controles que no existen.
- Nada se entrega sin aprobación del dueño; un «Yes» editado sin cita exige nota de evidencia del dueño.
- No cambiar umbrales mirando el conjunto de control (CQ); si se hace, decirlo en DECISIONES y publicar las dos cifras.
- No copiar preguntas de SIG ni CAIQ. No usar la clave de la API de Claude; `claude -p` solo para redactar contenido de demo.
- Python: `.venv` propio (uv). Modelo en `D:/ClaudeBrain/cache/fastembed` (o `FASTEMBED_CACHE`), fuera del repo.
