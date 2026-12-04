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

### ¿El asistente de cuestionarios de seguridad usa un LLM para redactar las respuestas?

No. La respuesta Yes / Partial / No sale del registro de controles, no de un modelo de lenguaje, y la explicación es el párrafo de política citado. Un paso de reescritura con LLM queda como opción pendiente, siempre con la misma regla de citas.

### ¿Qué formatos de cuestionario puede importar y rellenar?

Excel, CSV o PDF de texto. Encuentra la fila de cabecera y las columnas de pregunta, respuesta y comentario en cualquier orden y escribe las respuestas en el propio archivo del cliente; no lee PDF escaneados, y un PDF se exporta como CSV.

### ¿Qué pasa cuando mis políticas de seguridad no cubren una pregunta?

Debe responder «No evidence found — requires owner input» y mandársela a usted en vez de adivinar. En la prueba eso pasó en 7 de 13 preguntas sin respuesta; las otras 6 recibieron una cita plausible pero sin respaldo, por eso la aprobación es obligatoria.

### ¿Las respuestas pueden ir al cliente sin revisión humana?

No. Una persona aprueba, edita o rechaza cada respuesta y cada decisión queda registrada; hasta que se aprueba, cada respuesta del archivo exportado dice «DRAFT — pending owner approval».

### ¿Puede rellenar un cuestionario SIG Lite o CAIQ real de un cliente?

Las 200 preguntas de prueba son originales, escritas al estilo SIG Lite y CAIQ porque ninguno de los dos cuestionarios se puede reproducir aquí. Un archivo real de un cliente se importa igual, porque la herramienta lee las columnas, no una lista fija de preguntas.

### ¿Esto sustituye a una auditoría SOC 2 o ISO 27001?

No. No es una auditoría ni sustituye a SOC 2 o ISO 27001, y este caso usa una empresa, políticas y evidencias ficticias.

### ¿Cómo decide el asistente entre Yes, Partial y No en cada pregunta?

Según el estado del párrafo citado: un control implementado con evidencia registrada da Yes, uno parcial da Partial y uno planeado da No. Si no hay párrafo relevante, responde que el dueño debe aportar la respuesta.

### ¿Qué método de búsqueda usa el asistente para encontrar el párrafo de política?

Una búsqueda híbrida: un modelo de embeddings local (bge-small) para el significado más ranking por palabras BM25 con un glosario de seguridad. El puntaje es la similitud coseno más 0,3 veces el BM25 normalizado.

### ¿Necesito una clave de API de OpenAI o de Claude para usar el asistente?

No. El modelo de embeddings corre en local en la CPU y las respuestas salen de reglas sobre sus políticas, así que no hace falta clave de API ni modelo de pago.

### ¿Cuánto tarda en redactar respuestas para un cuestionario de 150 preguntas?

Unos 3 segundos de máquina en CPU, más unos 5 segundos para cargar el modelo. La revisión humana que viene después tarda mucho más y se estimó, no se midió.

### ¿Por qué algunas respuestas se marcan para revisión aunque citen una política?

Una propuesta se marca si no hay evidencia registrada, si la similitud o el margen sobre el siguiente párrafo es bajo, o si la fuente tiene una negación como «never» o «no» que puede invertir el sentido del Yes.

### ¿Por qué la comprobación de negaciones no cambia el Yes por No automáticamente?

Porque invertirlo por su cuenta sería otra forma de adivinar. La comprobación solo marca la respuesta y una persona decide qué es cierto.

### ¿Puedo editar una propuesta a Yes sin una cita de política?

Solo con una nota de evidencia del dueño. El código de aprobación rechaza un Yes editado que no tenga cita ni nota, y la nota viaja con la respuesta hasta la exportación.

### ¿Qué queda registrado cuando alguien aprueba, edita o rechaza una respuesta?

Cada decisión se registra con el revisor, la hora y los valores de antes y después de la respuesta, la explicación, el estado y la nota de evidencia, así se ve quién cambió qué.

### ¿Cómo reutiliza la biblioteca de respuestas aprobadas en el siguiente cuestionario?

Las respuestas aprobadas o editadas se guardan con su cita y su evidencia. Cuando una pregunta nueva comparte al menos el 80 % de sus palabras con una guardada, se vuelve a ofrecer esa respuesta. Las rechazadas nunca entran.

### ¿Puedo exportar solo las respuestas aprobadas y dejar vacías las demás?

Sí. La exportación tiene una opción que deja vacías las no aprobadas; sin ella, se escriben con la marca de borrador para que nada pase por definitivo.

### ¿Qué pasa si la hoja del cliente no tiene columna de comentarios?

La exportación añade la columna de respuesta o de comentario si falta y deja intacto todo lo demás del archivo del cliente.

### ¿Puede importar un cuestionario enviado en Word?

Todavía no. Hoy lee Excel, CSV y PDF de texto; Word (.docx) y el OCR de PDF escaneados están en la lista de pendientes.

### ¿Qué va en la columna de comentarios junto a cada respuesta?

La explicación, que es el párrafo de política citado, luego la fuente, los ID y títulos de las evidencias y la nota del dueño si la hay. Las respuestas sin aprobar empiezan con la marca de borrador.

### ¿Cómo deben estar escritas mis políticas para que el asistente pueda citarlas?

Como en la demo: párrafos cortos, cada uno con un ID, el texto del control, un estado (Implemented, Partial, Planned o Not implemented) y los ID de las evidencias que lo respaldan.

### ¿Qué es un registro de evidencia y por qué un Yes lo necesita?

Describe un artefacto que la empresa guarda, como una exportación, una captura o un registro firmado, con ID y fecha. Solo se propone Yes con un control implementado y evidencia registrada, y un test impone cero Yes sin ella.

### ¿Dónde guarda mis decisiones la demo de aprobación?

Solo en su navegador. La demo carga las propuestas reales del asistente para el cuestionario estilo SIG Lite de 150 preguntas y nada de lo que decida sale de la página.

### ¿Puedo filtrar la demo de aprobación para ver solo las preguntas marcadas?

Sí. La demo filtra por las 150 preguntas, marcadas para revisión, sin evidencia (para el dueño) y pendientes.

### ¿Qué puedo descargar de la demo de aprobación y puedo empezar de cero?

Un CSV con las columnas del cliente y solo las respuestas aprobadas, y la biblioteca de respuestas aprobadas en JSON. Un botón de reinicio borra sus decisiones en ese navegador.

### ¿Mi equipo puede aprobar respuestas juntos en una aplicación compartida?

Todavía no. La demo es estática y guarda en un solo navegador; un backend multiusuario para aprobar en equipo y compartir la biblioteca está pendiente.

### ¿Por qué se eligieron reglas en vez de un modelo de lenguaje local en CPU?

Un modelo local en CPU tardaría unos 30 minutos para 200 preguntas y puede afirmar cosas que la política no dice. Con reglas, cero Yes sin evidencia es una propiedad del código; el costo es una explicación menos pulida.

### ¿Qué modelo de embeddings usa el asistente y con qué licencia?

BAAI/bge-small-en-v1.5, con licencia MIT, ejecutado en ONNX mediante fastembed (Apache-2.0). El modelo pesa unos 65 MB y se guarda fuera del repositorio.

### ¿Cómo ejecuto el asistente de cuestionarios en mi propia computadora?

Cree un entorno virtual de Python, instale requirements.txt y ejecute los scripts que crean las entradas y responden los cuestionarios; el README lista cada comando, incluidas las pruebas.

### ¿Por qué la búsqueda solo por palabras clave falla en tantas preguntas?

Porque los clientes redactan las preguntas con otras palabras que sus políticas. En las pruebas, solo BM25 llegó a 54 % de cobertura, solo embeddings a 79 % de acierto en el primer resultado y el híbrido a 87 %.

### ¿Cómo se eligió el umbral para responder que no hay evidencia?

Una propuesta necesita similitud de al menos 0,65 y cobertura léxica de al menos 0,10. Los valores se eligieron con el conjunto de ajuste para mantener una precisión de 85 % o más con la mayor cobertura.

### ¿Cuántas propuestas salieron con confianza baja y qué pasa con ellas?

En la corrida de 150 preguntas hubo 54 con confianza alta, 60 media y 36 baja. Toda propuesta con confianza baja va a revisión humana.

### ¿Qué debería revisar primero en las respuestas en borrador?

Empiece por las que van al dueño y las marcadas, y luego mire con cuidado los Yes a preguntas sobre opciones del cliente, frecuencias o cifras, que son los errores que las comprobaciones aún no detectan.

### ¿Qué tipo de preguntas todavía responde mal sin marcarlas?

Sobre todo las del tipo «¿podemos elegir…?», «¿cada cuánto…?» o «¿cuántos…?», donde el párrafo citado es del tema pero no responde el punto concreto. 5 de los 10 Yes equivocados no se marcaron.

### ¿Cómo contrato a alguien para responder mi cuestionario de seguridad con este asistente?

El caso enlaza a la página del servicio «Cuestionarios de seguridad + trust page», donde están los precios. También puede escribir por correo o WhatsApp desde el pie de la página.

### ¿El asistente envía mis políticas o el cuestionario del cliente a una API externa?

No. La búsqueda y las respuestas corren en local sin ninguna API, y la demo en línea guarda sus decisiones en su propio navegador.

### ¿Qué guarda la biblioteca de cada respuesta aprobada?

La pregunta, la respuesta, la explicación, las citas, el texto citado, las evidencias y la nota del dueño, más quién la aprobó y cuándo.

### ¿Qué pasa con una respuesta después de rechazarla?

Se descarta: una respuesta rechazada no entra en la biblioteca ni en el archivo exportado, donde sus celdas quedan vacías.

### ¿Cómo ayudan las pruebas automáticas a que el asistente sea honesto?

Un test falla si algún Yes no tiene cita o evidencia, y otros cubren la importación, la aprobación y la exportación; las pruebas corren sin el modelo usando BM25 y pasan en GitHub Actions.

### ¿Qué pasa si el cuestionario tiene un título o instrucciones encima de la cabecera?

El importador busca la fila de cabecera en vez de suponer que es la primera y desde ahí ubica las columnas de pregunta, respuesta y comentario.

### ¿El asistente puede procesar varios cuestionarios en una sola corrida?

Sí. En el caso procesó tres archivos, un xlsx, un csv y un pdf, en 4,8 segundos de máquina más 4,7 segundos para cargar el modelo y armar el índice.

### ¿Qué es BM25 y por qué combinarlo con un modelo de embeddings?

BM25 ordena los párrafos por palabras compartidas y da más peso a las palabras raras. Los embeddings comparan el significado aunque cambien las palabras. Juntos captan tanto términos exactos de seguridad como preguntas reformuladas.

### ¿Para qué sirve el glosario de seguridad en la búsqueda por palabras?

Relaciona sinónimos, para que una pregunta que usa un término pueda coincidir con un párrafo de política que usa otra palabra para el mismo control.

### ¿Puedo ver el texto exacto de la política detrás de una respuesta antes de aprobarla?

Sí. Cada propuesta muestra el texto del párrafo citado y las evidencias enlazadas, así quien revisa juzga la fuente y no solo el Yes o el No.

### ¿Qué equipo necesito para ejecutar el asistente de cuestionarios?

Una computadora normal: corre solo en CPU, sin GPU, y el modelo de embeddings pesa unos 65 MB.

### ¿La lógica de aprobación de la demo web es la misma que la de la herramienta en Python?

Sí. Las reglas están en Python y en JavaScript, y un test compara ambas para que la demo se comporte igual que la herramienta.

### ¿Cómo respondo una pregunta que las políticas no cubren y dejo constancia de la prueba?

Edite la respuesta y añada una nota de evidencia que diga qué la respalda; la nota se guarda en la biblioteca y sale en el comentario exportado como nota del dueño.

### ¿Qué necesita el asistente de mi empresa para trabajar con un cuestionario real?

Sus políticas de seguridad con un estado por control, un registro de evidencias, el archivo del cuestionario del cliente y un responsable que revise y apruebe cada respuesta.

### ¿Qué diferencia hay entre «marcada para revisión» y «para el dueño»?

Marcada significa que hay una respuesta propuesta que necesita una mirada más atenta. Para el dueño significa que el asistente no encontró un párrafo suficientemente sólido y le deja la respuesta a usted.

### ¿Cómo maneja una pregunta sobre si los datos del cliente entrenan modelos de IA?

En la prueba citó el párrafo que dice que los datos nunca se venden ni se usan para entrenar y aun así propuso Yes, por eso la comprobación de negaciones la marcó para que una persona fije la respuesta.

### ¿Por qué baja la confianza cuando dos párrafos de política puntúan casi igual?

Un margen pequeño entre el mejor y el segundo párrafo indica que la coincidencia es ambigua. La confianza alta exige una ventaja clara, así que los casos reñidos quedan en media o baja y se ven mejor.
