# PP12 · Asistente de cuestionarios de seguridad (estilo SIG Lite / CAIQ) + trust page

**Para quién:** el fundador de un SaaS logístico de 9 personas al que un cliente Fortune 1000 le mandó un cuestionario de seguridad de 200 preguntas, y que todavía no tiene SOC 2.

El asistente lee la biblioteca de políticas de «Rutas Logísticas SaaS (demo)» (empresa ficticia), propone para cada pregunta **Yes / Partial / No con la política, el párrafo y la evidencia exactos**, y lo que no puede respaldar lo marca **«No evidence found — requires owner input»** en vez de inventarlo. Cada respuesta pasa por aprobación humana (aprobar, editar o rechazar, con historial) y el cuestionario se exporta **en su formato original** (la misma hoja de Excel o el mismo CSV). Combina el RAG con citas de P03 y la aprobación humana obligatoria de P08.

Caso de estudio: https://pp12-cuestionarios-seguridad.vercel.app/es/asistente-cuestionarios/ · English: https://pp12-cuestionarios-seguridad.vercel.app/
Demo de aprobación: https://pp12-cuestionarios-seguridad.vercel.app/es/demo/ · Trust page de ejemplo: https://pp12-cuestionarios-seguridad.vercel.app/trust/

> **Datos 100 % ficticios.** No es una auditoría ni sustituye a SOC 2 o ISO 27001. Ninguna pregunta de SIG ni de CAIQ se reproduce: las 200 son propias (ver «Licencias»).

![Caso de estudio](docs/capturas/pagina-claro.png)
![Demo de aprobación](docs/capturas/demo-aprobacion.png)

## Resultados medidos (`verificacion/cuestionarios.json`, `verificacion/resultados.json`)
Verdad de referencia escrita a mano **antes** de construir el buscador (`datos/etiquetas.txt`: párrafo correcto y respuesta esperada de cada pregunta). Los umbrales se ajustaron solo con el cuestionario estilo SIG Lite; el estilo CAIQ es el conjunto de control y se corrió una vez al final.

| Medición | Estilo SIG Lite · 150 (ajuste) | Estilo CAIQ · 50 (control) | Total · 200 |
|---|---|---|---|
| Cobertura (propuestas con cita) | 87,3 % | 82,0 % | **86,0 %** |
| Propuestas que citan el párrafo correcto | 87,0 % | 85,4 % | **86,6 %** (criterio ≥ 80 %) |
| Preguntas respondidas con evidencia registrada | 79,3 % | 76,0 % | 78,5 % |
| Enviadas a revisión humana | 49,3 % | 46,0 % | 48,5 % |
| Yes / Partial / No coincide con la verdad | 85,2 % | 81,6 % | 84,3 % |
| «Yes» sin cita o sin evidencia | 0 | 0 | **0** (lo impone un test) |
| Preguntas sin respuesta en las políticas mandadas al dueño | 5/10 | 2/3 | 7/13 |

- **Tiempo de máquina:** 150 preguntas en ~3 s (más ~5 s para cargar el modelo e indexar), en CPU, sin API.
- **Tiempo humano estimado** para las 150: 12,5 h a mano → 8,1 h asistido (−35 %). **[inferencia]**: minutos supuestos (5 por pregunta a mano; 1, 4 o 10 al revisar), no medidos. Cambiarlos por los tiempos reales del primer cuestionario.
- **PDF:** las mismas 50 preguntas importadas desde PDF dan propuestas idénticas a las del CSV.
- **Qué salió mal:** 10 de 147 «Yes» son incorrectos aunque citan un párrafo real con evidencia (p. ej. «¿Han tenido un incidente?» → cita «sin incidentes confirmados» y propone Yes). La comprobación de negaciones marcó 5 de los 10; los otros 5 solo los detecta una persona. Por eso **nada se exporta sin aprobación**.
- Sitio: axe 0 violaciones (caso EN/ES, demo EN/ES, trust page; claro y oscuro), móvil 390 px sin scroll horizontal, la demo usada de verdad en el navegador (aprobar, editar con nota de evidencia, rechazar, recargar, exportar CSV y biblioteca), 0 errores de JS, 19 pruebas OK.

## Qué hay
- `politicas/`: 10 políticas en inglés (seguridad de la información, acceso, cifrado, respuesta a incidentes, continuidad, proveedores, desarrollo seguro, operaciones y red, personal, privacidad) con 106 párrafos; cada párrafo lleva su estado (implementado, parcial, planificado, no implementado) y sus evidencias. `evidencias.json`: registro de 35 evidencias ficticias.
- `cuestionario/`: importador (xlsx, csv, PDF de texto), búsqueda híbrida (embeddings locales `bge-small-en-v1.5` + BM25 con glosario), reglas de respuesta, aprobación con historial y biblioteca reutilizable, exportación al formato original, datos de la trust page.
- `datos/entrada/`: los cuestionarios de demo; `salida/`: los cuestionarios rellenados en borrador y las propuestas; `datos/indice/vectores.json`: la base vectorial.
- `web/aprobacion.js`: la demo de aprobación (misma lógica que `cuestionario/aprobacion.py`; un test las compara con node).

## Cómo correrlo
```
uv venv .venv && uv pip install -r requirements.txt     # fastembed descarga el modelo (~65 MB) la primera vez
python scripts/crear_entradas.py            # cuestionarios de entrada (xlsx, csv, pdf)
python scripts/responder_cuestionarios.py   # propuestas, exportación y cifras
python scripts/build_site.py && python scripts/verify_site.py
python -m unittest discover -s tests -t .
```
Con un cuestionario real: `importar("cliente.xlsx")` → `proponer(...)` por pregunta → aprobar en la demo o con `Registro` → `exportar(..., solo_aprobadas=True)`.

## Licencias
SIG (Shared Assessments) y CAIQ (Cloud Security Alliance) tienen términos que no permiten redistribuir copias modificadas; aquí no se usa ninguna pregunta suya. Las 200 preguntas se redactaron para este proyecto (borrador con `claude -p`, sin ver las políticas) imitando el estilo y los dominios. Modelo de embeddings: BAAI/bge-small-en-v1.5 (MIT). Fuentes tipográficas OFL-1.1.

Autor: Jeremy López · Jeiperd Solutions · English: [README.en.md](README.en.md) · Licencia MIT
