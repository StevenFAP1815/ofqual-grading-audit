# Registro de decisiones del proyecto

Este documento resume, en formato de **registro de decisiones** (*Architecture Decision Record*,
ADR), las decisiones clave del proyecto: qué se decidió, por qué, qué alternativas se
descartaron y qué consecuencias tiene. Sirve para responder rápido a la pregunta
"¿por qué lo hicieron así?".

Se redactó el 2026-12-02, al cerrar el proyecto, a partir de lo ya documentado en
[`design.md`](design.md), [`results.md`](results.md), [`report.md`](report.md) y el
historial de Git. Los cambios de detalle del diseño experimental siguen registrándose en
la sección "Registro de cambios del diseño" de [`design.md`](design.md).

| N.º | Decisión | Estado |
|---|---|---|
| 001 | [Auditar un caso real (Ofqual 2020) mediante simulación](#001-auditar-un-caso-real-ofqual-2020-mediante-simulación) | Aceptada |
| 002 | [Datos: *Student Performance* (UCI)](#002-datos-student-performance-uci) | Aceptada |
| 003 | [Reproducir un modelo estadístico, no entrenar un modelo de aprendizaje automático](#003-reproducir-un-modelo-estadístico-no-entrenar-un-modelo-de-aprendizaje-automático) | Aceptada |
| 004 | [Cuatro políticas, 30 semillas y análisis de sensibilidad](#004-cuatro-políticas-30-semillas-y-análisis-de-sensibilidad) | Aceptada |
| 005 | [Métrica principal: suspensos injustos por grupo](#005-métrica-principal-suspensos-injustos-por-grupo) | Aceptada |
| 006 | [Informe en Markdown convertido a Word con formato APA 7](#006-informe-en-markdown-convertido-a-word-con-formato-apa-7) | Aceptada |
| 007 | [Interfaz en HTML y JavaScript sin dependencias](#007-interfaz-en-html-y-javascript-sin-dependencias) | Aceptada |
| 008 | [Repositorio privado y sitio público aparte](#008-repositorio-privado-y-sitio-público-aparte) | Aceptada |
| 009 | [Artículo de revista generado sobre su plantilla de Word](#009-artículo-de-revista-generado-sobre-su-plantilla-de-word) | Aceptada |

---

## 001. Auditar un caso real (Ofqual 2020) mediante simulación

- **Contexto:** el proyecto audita un sistema de IA que toma decisiones sobre personas. Un caso real da
  más fuerza a la auditoría porque sus daños están documentados, pero los datos individuales
  de los estudiantes de 2020 no son públicos.
- **Decisión:** auditar el algoritmo con el que Ofqual asignó las notas en Inglaterra en 2020,
  reconstruyendo su mecanismo en un prototipo y aplicándolo a datos públicos reales.
- **Alternativas descartadas:**
  - Un sistema hipotético inventado: no permite contrastar los resultados con lo que ocurrió.
  - Una auditoría solo documental del caso real: no produce evidencia propia ni experimentos.
- **Consecuencias:** los resultados se pueden comparar con el análisis oficial de Ofqual
  (tablas 9.1, 9.6 y 9.8 de su informe). El límite es que se trata de una **simulación del
  mecanismo**, no de una réplica del sistema británico, y así se declara en el informe.

## 002. Datos: *Student Performance* (UCI)

- **Contexto:** hace falta un conjunto de datos público, con notas reales, un centro escolar
  por estudiante y atributos para analizar grupos.
- **Decisión:** usar *Student Performance* (Cortez, UCI, CC BY 4.0), de dos colegios
  portugueses, con la asignatura de Portugués como principal (649 estudiantes) y
  Matemáticas como comprobación de sensibilidad.
- **Alternativas descartadas:**
  - Datos individuales de Ofqual: no son públicos.
  - Datos sintéticos: el sesgo sería el que nosotros programáramos, no uno observado.
- **Consecuencias:** las notas G2 y G3 permiten simular la nota del profesor y la "nota real".
  Límites declarados: solo hay **2 colegios**, las clases se simulan y la población es de
  Portugal, no del Reino Unido.

## 003. Reproducir un modelo estadístico, no entrenar un modelo de aprendizaje automático

- **Contexto:** el algoritmo de Ofqual no era una red neuronal ni un clasificador entrenado:
  encajaba el ranking del profesor en la distribución histórica de notas de cada centro.
- **Decisión:** implementar ese mismo mecanismo (ranking → percentil → cuantil del historial
  del colegio, con la regla de clases pequeñas de Ofqual, 2020, §8.4) en lugar de entrenar
  un modelo de aprendizaje automático.
- **Alternativas descartadas:** entrenar un clasificador o una regresión para predecir la nota.
  Habría sido "más IA" en apariencia, pero habría auditado un sistema distinto del real.
- **Consecuencias:** la explicabilidad se analiza sobre una regla transparente, sin necesidad de
  técnicas como SHAP. La auditoría se apoya en que la ética de la IA se aplica también a los
  **sistemas automatizados de decisión**, aunque no aprendan de los datos.

## 004. Cuatro políticas, 30 semillas y análisis de sensibilidad

- **Contexto:** una auditoría útil no solo detecta un daño: compara alternativas para reducirlo.
  Además, una simulación con azar puede dar conclusiones que dependan de un sorteo afortunado.
- **Decisión:** comparar cuatro políticas (A Ofqual, B mezcla 50/50, C solo profesor,
  D Ofqual con apelación), repetir el experimento con **30 semillas** y probar **10 escenarios**
  de sensibilidad. El diseño se escribió en [`design.md`](design.md) **antes** del código.
- **Alternativas descartadas:**
  - Evaluar solo la política A: no permite proponer mitigaciones con evidencia.
  - Una sola ejecución: los resultados podrían ser fruto del azar.
- **Consecuencias:** las conclusiones se presentan con media y rango, y se distingue lo sólido
  (la brecha por colegio en Portugués) de lo frágil (la brecha por educación de los padres).

## 005. Métrica principal: suspensos injustos por grupo

- **Contexto:** hay varias métricas posibles de error y de equidad, y no se pueden cumplir
  todas a la vez.
- **Decisión:** priorizar los **suspensos injustos** (estudiantes que habrían aprobado y el
  sistema suspende), comparados por grupo. Se informan también el error absoluto medio, el
  sesgo medio, la tasa de rebaja y los aprobados injustos.
- **Alternativas descartadas:** usar solo el sesgo medio. Los resultados muestran que puede ser
  casi igual entre colegios mientras los suspensos injustos se multiplican de 2,7 a 3,2 veces.
- **Consecuencias:** el análisis se centra en el daño más grave para la persona (perder un curso
  o una plaza), que equivale a un falso negativo.

## 006. Informe en Markdown convertido a Word con formato APA 7

- **Contexto:** el informe se entrega en Word con formato APA 7, y las cifras deben coincidir
  con las del código.
- **Decisión:** escribir el informe en [`report.md`](report.md) y generar el Word con
  `scripts/export_report_docx.js`. Los datos de la portada se escriben una sola vez en el
  encabezado de `report.md`, y `scripts/check_metadata.py` comprueba en la integración
  continua que coinciden en el resto de archivos. La versión entregada es **solo el Word**.
- **Alternativas descartadas:**
  - Escribir el Word a mano: los cambios no quedarían registrados en Git y sería fácil que el
    texto y los resultados se desincronizaran.
  - Entregar también PDF: exige exportarlo de nuevo con cada cambio y se desactualizó una vez.
- **Consecuencias:** el Word se puede regenerar en segundos. Si se necesita un PDF, se exporta
  desde el Word en el momento de usarlo.

## 007. Interfaz en HTML y JavaScript sin dependencias

- **Contexto:** la interfaz se usa en la presentación y debe funcionar en cualquier computadora,
  incluso sin internet.
- **Decisión:** una página en `dashboard/` hecha con HTML, CSS y JavaScript sin librerías. No
  recalcula nada: muestra datos ya calculados (`dashboard/data.js`) por el código probado.
- **Alternativas descartadas:** Streamlit o Gradio. Son cómodos para programar, pero exigen
  instalar Python y las librerías en el equipo donde se presenta.
- **Consecuencias:** se abre con doble clic y se puede publicar como sitio estático. A cambio,
  si cambia el experimento hay que regenerar `data.js` con `scripts/export_dashboard_data.py`.

## 008. Repositorio privado y sitio público aparte

- **Contexto:** el código se mantiene privado, pero el informe y la interfaz deben poder
  compartirse con un enlace. GitHub Pages gratuito solo publica repositorios públicos.
- **Decisión:** mantener este repositorio privado y publicar un repositorio público aparte
  (`ofqual-audit-site`) que solo contiene la portada, la interfaz y el informe en Word,
  montados con `scripts/build_site.ps1`.
- **Alternativas descartadas:** hacer público todo el repositorio, o pagar un plan de GitHub
  que permita publicar desde repositorios privados.
- **Consecuencias:** el sitio no se actualiza solo. Después de cambiar el informe o la interfaz
  hay que volver a montarlo y subirlo.

## 009. Artículo de revista generado sobre su plantilla de Word

- **Contexto:** el trabajo se publica como artículo científico con un formato de revista concreto:
  plantilla de Word, título trilingüe, resúmenes de 200 palabras, Introducción, Metodología,
  Resultados y discusión, y Conclusiones, porcentajes con su conteo absoluto, de 10 a 50
  referencias y declaraciones finales.
- **Decisión:** escribir una versión nueva y más breve del trabajo en `docs/article.md`, sin
  modificar el informe completo, y generar el Word con `scripts/export_article_docx.py`, que
  parte de la plantilla (`docs/template/`) y sustituye su contenido. Los conteos se calculan con
  `scripts/export_case_counts.py`, y `scripts/check_article.py` comprueba en la integración
  continua las reglas que se pueden verificar automáticamente.
- **Alternativas descartadas:**
  - Reutilizar el generador del informe (paquete npm `docx`): solo crea documentos nuevos y no
    puede partir de una plantilla, así que se perderían sus estilos.
  - Recortar `report.md`: se perdería el informe completo, que sigue siendo la referencia.
  - Copiar el texto a mano en la plantilla: las cifras podrían desincronizarse del código.
- **Consecuencias:** los porcentajes del artículo se calculan con los casos acumulados en
  30 repeticiones, por lo que algunos difieren en una décima de las medias del informe (por
  ejemplo, 11,2 % frente a 11,1 %). La revisión visual final (paginación, saltos de página) se
  hace abriendo el Word, porque el proyecto no tiene un conversor a PDF automático.
