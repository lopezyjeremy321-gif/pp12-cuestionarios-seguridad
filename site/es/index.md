---
title: "Cuestionarios de seguridad con IA para SaaS | Jeiperd"
description: "Caso: redacta respuestas estilo SIG Lite y CAIQ desde sus políticas, cita cada fuente y manda los huecos al dueño. Pruebe la demo de aprobación."
url: "https://pp12-cuestionarios-seguridad.vercel.app/es/asistente-cuestionarios/"
lang: "es"
updated: "2026-12-04"
---

## Resultados medidos

La verdad de referencia se escribió a mano antes de que existiera el buscador (datos/etiquetas.txt). Con el cuestionario estilo SIG Lite se ajustaron los umbrales; el estilo CAIQ es el conjunto de control y se corrió una sola vez al final.

| Medición | Estilo SIG Lite · 150 (ajuste) | Estilo CAIQ · 50 (control) | Total · 200 |
| Cobertura: propuestas con cita | 87,3 % | 82,0 % | 86,0 % |
| Propuestas que citan el párrafo correcto | 87,0 % | 85,4 % | 86,6 % |
| Preguntas respondidas con evidencia registrada | 79,3 % | 76,0 % | 78,5 % |
| Enviadas a revisión humana | 49,3 % | 46,0 % | 48,5 % |
| Yes / Partial / No coincide con la verdad | 85,2 % | 81,6 % | 84,3 % |
| «Yes» sin cita o sin evidencia | 0 | 0 | 0 |
| Preguntas sin respuesta en las políticas que se mandaron al dueño | 5/10 | 2/3 | 7/13 |
| Tiempo de máquina de los tres archivos (importar, buscar, proponer, exportar) | 4,8 s (+ 4,7 s para cargar el modelo e indexar) |
| Tiempo humano, 150 preguntas: manual vs. asistido | 12,5 h → 8,1 h (−35,2 %) inferencia |

Los minutos humanos son una estimación, no una medición: 5 min por pregunta a mano; 1 min para revisar una propuesta normal, 4 min una marcada, 10 min una que necesita al dueño. Hay que cambiarlos por tiempos reales del primer cuestionario.

Las mismas 50 preguntas importadas desde PDF dan propuestas idénticas a las del CSV.

## Cómo funciona

- Importar: Excel, CSV o PDF de texto. Encuentra la fila de cabecera y las columnas de pregunta, respuesta y comentario, estén en el orden que estén.
- Buscar: búsqueda híbrida sobre 106 párrafos de política: un modelo de embeddings local (bge-small, CPU, sin clave de API) más BM25 con un glosario de seguridad.
- Proponer: la respuesta sale del registro de controles, no de un modelo de lenguaje. Implementado + evidencia → Yes. Parcial → Partial. Planificado → No. Nada relevante → «No evidence found — requires owner input».
- Marcar: sin evidencia, similitud o margen bajos, o una negación en la fuente («never», «no») que puede invertir el sentido del Yes.
- Aprobar: una persona aprueba, edita o rechaza cada respuesta; cada decisión queda registrada con el antes y el después. Las aprobadas pasan a una biblioteca reutilizable.
- Exportar: las respuestas se escriben en el propio archivo del cliente (misma hoja, mismas columnas). Hasta que se aprueban, cada una dice «DRAFT — pending owner approval».

## Qué salió mal (y por qué la aprobación es obligatoria)

10 de 147 propuestas «Yes» están mal aunque cada una cita un párrafo real con evidencia. La mitad quedó marcada; la otra mitad no. Ejemplos:

- **SQ-099** Have you experienced a security incident affecting customer data in the past three years? Citó IR-09 («sin incidentes confirmados») y propuso Yes: el dato correcto con la respuesta contraria. Lo marcó la comprobación de negaciones.
- **SQ-129** Do you use customer data to train machine learning models…? Citó PRV-07 («nunca se vende… ni se usa para entrenar») y propuso Yes. También lo marcó la comprobación de negaciones.
- **SQ-126** Can we choose the region in which our data is hosted? Citó PRV-04 (los datos están en EE. UU.) y propuso Yes con confianza alta. La respuesta correcta es No. Sin marca: solo lo detecta una persona.
- **SQ-002** How often does your leadership team formally review the state of security…? Ninguna política lo cubre, pero encontró el párrafo de revisión de políticas y propuso Yes. 6 de 13 preguntas sin respuesta recibieron una cita plausible pero sin respaldo.

## Sobre SIG y CAIQ

No se reproduce ninguno de los dos. El SIG se licencia a través de Shared Assessments y los términos del CAIQ (Cloud Security Alliance) no permiten redistribuir copias modificadas, así que las 200 preguntas son propias, escritas para este proyecto con el estilo y los dominios de esos dos formatos. Un archivo real de un cliente se importa igual: la herramienta lee las columnas, no una lista fija de preguntas.

## Límites

- Empresa, políticas y evidencias ficticias. No es una auditoría ni sustituye a SOC 2 o ISO 27001.
- La explicación es el párrafo citado, no un texto escrito para la pregunta: más seguro, pero menos pulido que una respuesta de un LLM. Un paso de reescritura con LLM queda como opción pendiente, siempre con la misma regla de citas.
- No lee PDF escaneados (solo PDF de texto). Un PDF no se puede rellenar, así que se exporta como CSV.
- Los umbrales se ajustaron con 150 preguntas escritas por un modelo y etiquetadas por una persona; el conjunto de control es pequeño (50).

## Archivos

- [Entrada: cuestionario estilo SIG Lite (xlsx)](https://pp12-cuestionarios-seguridad.vercel.app/files/entrada/sig-lite-style-150.xlsx)
- [Entrada: cuestionario estilo CAIQ (csv)](https://pp12-cuestionarios-seguridad.vercel.app/files/entrada/caiq-style-50.csv)
- [Entrada: el mismo en PDF](https://pp12-cuestionarios-seguridad.vercel.app/files/entrada/caiq-style-50.pdf)
- [Salida: xlsx lleno (borrador, pendiente de aprobación)](https://pp12-cuestionarios-seguridad.vercel.app/files/salida/sig-lite-style-150.respondido.xlsx)
- [Salida: csv lleno (borrador)](https://pp12-cuestionarios-seguridad.vercel.app/files/salida/caiq-style-50.respondido.csv)
- [Salida: desde el PDF, como csv](https://pp12-cuestionarios-seguridad.vercel.app/files/salida/caiq-style-50-from-pdf.respondido.csv)
- [Todas las mediciones (json)](https://pp12-cuestionarios-seguridad.vercel.app/files/cifras/cuestionarios.json)
- [Registro de evidencias (json)](https://pp12-cuestionarios-seguridad.vercel.app/files/politicas/evidencias.json)

¿Lo necesita para su propio cuestionario? El servicio, con precios: [Cuestionarios de seguridad + trust page](https://n11-cuestionarios-trust-page.vercel.app/es/cuestionarios-seguridad/)

## Preguntas frecuentes

### ¿Qué es un cuestionario de seguridad estilo SIG Lite?

Sigue la versión ligera del cuestionario SIG (Standardized Information Gathering) de Shared Assessments, que se usa para revisar la seguridad de un proveedor por dominios. Las 150 preguntas de este caso son originales y escritas en ese estilo; ninguna es copiada.

### ¿Qué es el CAIQ y quién lo publica?

El CAIQ (Consensus Assessments Initiative Questionnaire) lo publica la Cloud Security Alliance y pregunta a los proveedores de nube por controles ligados a su Cloud Controls Matrix. Este caso usa 50 preguntas originales estilo CAIQ, no las reales.

### ¿Por qué el caso no incluye preguntas reales del SIG o del CAIQ?

Por las licencias: el SIG se licencia a través de Shared Assessments y los términos del CAIQ no permiten redistribuir copias modificadas. La opción prudente fue escribir las 200 preguntas desde cero con esos estilos y dominios.

### ¿Qué tan acertadas fueron las citas de política en la prueba de 200 preguntas?

El 86,6 % de las propuestas citó el párrafo de política correcto, por encima de la meta del 80 %, medido contra una verdad etiquetada a mano antes de que existiera el buscador.

### ¿Qué porcentaje de las 200 preguntas de prueba recibió una respuesta con cita?

El 86,0 % en total: 87,3 % de las 150 preguntas estilo SIG Lite y 82,0 % de las 50 estilo CAIQ. El resto fue al dueño como preguntas sin respaldo suficiente.

### ¿Con qué frecuencia el Yes / Partial / No propuesto coincidió con la respuesta correcta?

El 84,3 % de las veces en los dos cuestionarios: 85,2 % en el conjunto de ajuste estilo SIG Lite y 81,6 % en el de control estilo CAIQ.

### ¿Cómo se escribió la verdad de referencia de la prueba?

A mano, antes de construir el buscador, con varias respuestas aceptables cuando procede (por ejemplo Yes o Partial) y NA para preguntas que no aplican. Su límite: la misma persona etiquetó la verdad y construyó el sistema.

### ¿Por qué los umbrales se ajustaron con un cuestionario y se probaron con otro?

Para que las cifras no estén acomodadas a las respuestas. Las 150 preguntas estilo SIG Lite sirvieron para ajustar y las 50 estilo CAIQ fueron el conjunto de control, corrido una sola vez al final.

### ¿Qué porcentaje de respuestas se marcó para el dueño en la prueba?

El 48,5 % de las 200 respuestas se marcó para revisión del dueño por falta de evidencia, confianza baja o una negación. Esa cifra indica dónde mirar primero; igual todas las respuestas necesitan aprobación.

### ¿Cuántas respuestas de la prueba tenían una evidencia registrada detrás?

El 78,5 % de las 200 preguntas se respondió con una evidencia registrada detrás (79,3 % estilo SIG Lite, 76,0 % estilo CAIQ).

### ¿Cuántos Yes salieron mal aunque citaban una política real?

10 de 147 propuestas Yes estaban mal aunque citaban un párrafo real con evidencia. La comprobación de negaciones marcó la mitad; la otra mitad solo la detecta una persona al revisar.

### ¿Por qué el asistente respondió Yes a una pregunta sobre incidentes de seguridad pasados?

Citó el párrafo que dice que no hubo incidentes confirmados y propuso Yes: el dato correcto con la respuesta contraria. La comprobación de negaciones la marcó para revisión.

### ¿Por qué dijo Yes a que el cliente elija la región donde se alojan sus datos?

Citó el párrafo que dice que los datos se guardan en EE. UU. y propuso Yes con confianza alta, cuando la respuesta real es No. Nada la marcó, por eso una persona revisa cada respuesta.

### ¿Qué pasó con la pregunta sobre cada cuánto la dirección revisa la seguridad?

Ninguna política la cubre, pero el asistente encontró el párrafo de revisión de políticas y propuso Yes. Es un ejemplo de cita plausible que en realidad no responde la pregunta.

### ¿Cuánto tiempo humano puede ahorrar el asistente en un cuestionario de 150 preguntas?

Es una estimación, no una medición: 12,5 horas a mano frente a 8,1 horas con ayuda (cerca de 35 % menos), suponiendo 5 minutos por pregunta manual y 1, 4 o 10 minutos por propuesta normal, marcada o para el dueño.

### ¿Para quién está pensado este caso de cuestionarios de seguridad?

Para el fundador de un SaaS logístico de 9 personas al que un cliente Fortune 1000 acaba de mandar un cuestionario de seguridad de 200 preguntas y que todavía no tiene SOC 2.

### ¿Una startup sin SOC 2 puede responder igual un cuestionario de seguridad de un cliente grande?

Sí. El cuestionario pregunta por sus controles, así que se responde con lo que sostienen sus políticas y evidencias, y se dice Partial o No cuando es la verdad. La empresa de la demo no tiene SOC 2 y pone un proyecto de preparación en su hoja de ruta.

### ¿Es mejor responder Partial con honestidad que decir Yes para ganar el contrato?

En general, sí: un Yes que no puede respaldar puede volver cuando el cliente pida evidencia o lo ponga en el contrato. Por eso el asistente solo propone Yes con un control implementado y evidencia registrada. Esto no es asesoría legal.

### ¿Qué es una trust page y qué suele mostrar?

Una trust page o trust center es una página pública donde una empresa describe sus controles de seguridad, subencargados, documentos disponibles bajo solicitud y un contacto de seguridad. La de ejemplo en /trust/ sale de las mismas políticas que las respuestas del cuestionario.

### ¿Cómo decide la trust page de ejemplo que un control está «In place»?

Solo cuando la política dice que el control está implementado y hay evidencia registrada. Si no, el control aparece como «In progress» o «Not yet».

### ¿Por qué la trust page de ejemplo muestra controles que aún no están listos?

Porque una trust page que solo enseña lo bueno es la misma tentación que un cuestionario inflado. También publica una hoja de ruta: una prueba de penetración independiente, un proyecto de preparación para SOC 2 y un ejercicio de recuperación ante desastres.

### ¿Qué subencargados lista la trust page de la demo?

Amazon Web Services para hosting, base de datos y copias; Google Workspace para correo y documentos; Postmark para correo transaccional; y Sentry para monitoreo de errores, todos en EE. UU. Se avisa 30 días antes de sumar uno. La empresa es ficticia.

### ¿Qué documentos de seguridad ofrece bajo NDA la trust page de ejemplo?

El conjunto de políticas de seguridad, el plan de respuesta a incidentes, el plan de continuidad con RPO y RTO, un resumen de arquitectura y disponibilidad, el acuerdo de tratamiento de datos y una revisión del informe de auditoría del proveedor de nube.

### ¿Rutas Logísticas SaaS es una empresa real?

No. Rutas Logísticas SaaS (demo) es ficticia: sus políticas, evidencias y contacto de seguridad (una dirección .test) se inventaron para este caso.

### ¿Cuántas políticas y evidencias tiene la empresa de la demo?

10 políticas divididas en 106 párrafos, más un registro de 35 evidencias como exportaciones, capturas y revisiones firmadas.

### ¿Qué dominios de seguridad cubren las políticas de la demo?

Seguridad de la información, control de acceso, criptografía, respuesta a incidentes, continuidad del negocio, gestión de proveedores, desarrollo seguro, operaciones y registros, seguridad del personal, y privacidad y datos.

### ¿Qué diferencia hay entre un cuestionario de seguridad y un informe SOC 2?

El cuestionario son las respuestas del propio proveedor a las preguntas de un cliente; el informe SOC 2 lo emite una firma CPA independiente tras examinar los controles. Algunos clientes aceptan un informe SOC 2 en lugar de parte de su cuestionario.

### ¿Puedo descargar los cuestionarios de prueba y los archivos rellenados?

Sí. La página ofrece el xlsx estilo SIG Lite, el csv y el pdf estilo CAIQ, los borradores rellenados en xlsx y csv, el csv generado desde el PDF, todas las mediciones en JSON y el registro de evidencias.

### ¿Los cuestionarios rellenados de la página del caso ya están aprobados?

No. Son borradores pendientes de la aprobación del dueño, así que cada respuesta lleva la marca de borrador.

### ¿Quién redactó las 200 preguntas de prueba del caso?

Las redactó un modelo de lenguaje sin ver las políticas, con la orden de no parafrasear cuestionarios con derechos. Así las preguntas no reusan las palabras de las políticas, y la medición es más honesta.

### ¿Cuáles son los principales límites de este caso?

Empresa y evidencias ficticias, un conjunto de control pequeño de 50 preguntas, umbrales ajustados con preguntas de un solo modelo etiquetadas por una sola persona, y un tiempo humano estimado, no medido.

### ¿Por qué la aprobación del dueño es obligatoria si casi todas las citas aciertan?

Porque los errores que quedan parecen convincentes: hubo Yes equivocados con citas y evidencias reales. Lo que va al cliente es una declaración de la empresa, así que alguien que conoce el negocio debe aprobar cada respuesta.

### ¿Los cuestionarios de seguridad de clientes grandes suelen preguntar por subencargados?

A menudo, sí: las secciones de terceros o de proveedores suelen preguntar qué proveedores tratan los datos del cliente y dónde. Una trust page que los lista, como la de ejemplo, lo responde por adelantado.

### ¿Qué hace un cliente grande con un cuestionario de seguridad ya respondido?

Normalmente su equipo de seguridad o de compras revisa las respuestas, pide aclaraciones o evidencia en algunas y puede convertir respuestas clave en compromisos del contrato. El proceso exacto depende de cada cliente.

### ¿Mis respuestas del cuestionario deben coincidir con mi trust page y mis contratos?

Sí, las contradicciones suelen generar preguntas de seguimiento. Generar la trust page y las respuestas desde las mismas políticas y el mismo registro de evidencias, como en este caso, las mantiene alineadas.

### ¿Qué diferencia hay entre Partial y No en estas respuestas?

Partial significa que la política describe el control como parcialmente implantado; No, que solo está planeado o no existe. Ninguno es un fracaso en sí: es el estado real que el cliente va a valorar.

### ¿Cuántas respuestas Yes, Partial, No y para el dueño salieron de las 200 preguntas?

147 Yes, 15 Partial, 10 No y 28 mandadas al dueño por falta de evidencia, con 23 citas equivocadas o innecesarias marcadas en el gráfico de resultados.

### ¿La empresa de la demo tiene una prueba de penetración independiente?

Todavía no. Su trust page muestra la prueba de penetración de terceros como «Not yet», con una prueba independiente planeada para el segundo trimestre de 2027 en la hoja de ruta. La empresa es ficticia.

### ¿Qué contacto de seguridad debería incluir una trust page?

Una vía para reportar una vulnerabilidad o hacer una pregunta de seguridad, normalmente un correo dedicado. El ejemplo usa una dirección ficticia .test y aclara que no hay programa de recompensas pagado.

### ¿Necesito ISO 27001 para venderle software a una empresa Fortune 1000?

No necesariamente; los requisitos cambian según el cliente y muchos empiezan con su propio cuestionario de seguridad. Si exigen una norma depende de ese cliente y contrato, y este caso no reemplaza ninguna auditoría.

### ¿Qué significan los cuadros y los puntos del gráfico de resultados?

Cada cuadro es una pregunta real de la prueba: 150 estilo SIG Lite arriba y 50 estilo CAIQ abajo, con el color de la respuesta propuesta. Un punto oscuro marca una cita equivocada o innecesaria.

### ¿Importar el cuestionario desde un PDF cambió las respuestas propuestas?

No. Las mismas 50 preguntas estilo CAIQ importadas desde el PDF dieron propuestas idénticas a las del CSV.

### ¿Quién construyó el caso de cuestionarios de seguridad?

Jeremy López, de Jeiperd Solutions, con base en República Dominicana (UTC-4). El contacto es por correo o WhatsApp desde el pie de la página.

### ¿El código del asistente de cuestionarios es de código abierto?

Sí, el repositorio es público en GitHub con licencia MIT, enlazado desde el pie de la página.

### ¿Qué evidencias suele guardar un SaaS pequeño para respaldar sus respuestas de seguridad?

Cosas como capturas de la configuración del proveedor de identidad, un informe de MFA obligatoria, la firma de la revisión trimestral de accesos y una lista de bajas de personal. El registro de la demo tiene 35, cada una con ID y fecha.

### ¿Un cliente me puede pedir pruebas de lo que respondo en el cuestionario?

Puede pasar, sobre todo en controles clave: el cliente puede pedir políticas, capturas o informes, a menudo bajo NDA. Tener un registro de evidencias con fecha hace que esas solicitudes se respondan rápido.

### ¿Por qué las empresas grandes mandan cuestionarios de seguridad a proveedores pequeños?

Para evaluar el riesgo de compartir sus datos o sistemas con un tercero antes de firmar, como parte de la gestión de riesgo de proveedores. Un proveedor pequeño recibe el mismo escrutinio porque una brecha suya puede afectar al cliente.

### ¿Qué significa «controles autodeclarados» en una trust page?

Significa que la empresa describe sus propios controles y ningún auditor los ha examinado. La trust page de ejemplo lo dice de forma explícita: no es un informe de auditoría.

### ¿Qué son RPO y RTO en un plan de continuidad del negocio?

El RPO es la cantidad máxima de datos, medida en tiempo, que se acepta perder; el RTO es el tiempo máximo para restablecer el servicio. La trust page de ejemplo ofrece su plan de continuidad con ambos valores bajo NDA.

### ¿Una trust page evita que los clientes manden cuestionarios de seguridad?

No siempre. Puede responder por adelantado muchas preguntas repetidas, pero algunos clientes igual mandarán su propio cuestionario, y una página autodeclarada no es una auditoría.
