# PENDIENTES · PP12

- [ ] **Jeremy: revisar una muestra de `datos/etiquetas.txt`** (p. ej. 30 preguntas). La verdad la escribió la misma persona/agente que construyó el sistema.
- [ ] **Medir tiempos humanos reales** con el primer cuestionario (minutos por propuesta normal, marcada y «owner input») y reemplazar la estimación de 12,5 h → 8,1 h.
- [ ] Conjunto de control más grande y de otra fuente (p. ej. un cuestionario público con licencia que permita uso, o uno anonimizado de un cliente con permiso).
- [ ] Reducir los «Yes» incorrectos no marcados (5 de 10): detectar preguntas de opción del cliente («Can we choose…»), de frecuencia o de cifras que el párrafo no responde.
- [ ] Paso opcional de reescritura con LLM (local o de pago con OK de Jeremy) que redacte la explicación a medida **sin** cambiar la regla de citas, con test de que no añade cifras ni controles.
- [ ] Backend multiusuario (FastAPI) para la aprobación con usuarios reales y la biblioteca compartida; hoy la demo guarda en el navegador.
- [ ] PDF escaneados (OCR) y Word (.docx) como formatos de entrada.
- [ ] Video de 60–90 s del flujo (importar → aprobar → exportar) — pendiente.
- [x] Activar CI: el token de `gh` no tiene el permiso `workflow`; el archivo está en `docs/ci/pruebas.yml`. Jeremy: `gh auth refresh -s workflow` y moverlo a `.github/workflows/`. — **Hecho 2026-12-03**: workflow en `.github/workflows/`, primera ejecución en verde.
- [ ] Verificar los términos actuales de SIG y CAIQ si algún día se quiere importar un SIG Lite real de un cliente (el cliente tiene la licencia; el archivo no se publica).
