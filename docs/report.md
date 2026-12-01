---
title: Auditoría Ética de un Sistema de Asignación Automática de Notas: Simulación del Algoritmo de Ofqual (2020) con Datos Reales
author: Steven Cuellar Justiniano
affiliation: Carrera de Ingeniería en Inteligencia Artificial, Universidad Católica Boliviana "San Pablo"
course: Aspectos Éticos y Sociales de la Inteligencia Artificial
instructor: Edgar Jaldin
date: 2 de diciembre de 2026
---

<!--
  Fuente del informe en formato APA 7.ª edición (trabajo de estudiante).
  scripts/export_report_docx.js lo convierte a Word aplicando el formato APA.
  Convenciones: \newpage = salto de página; **Tabla N** / **Figura N** + *Título* = rótulos APA;
  *Nota.* = nota de tabla o figura; $$ ... $$ = ecuación centrada; ==texto== = dato por completar
  (se resalta en amarillo en Word). Los títulos de nivel 1, 2 y 3 siguen los niveles APA.
-->

\newpage

# Resumen

En 2020, la cancelación de los exámenes en Inglaterra llevó al regulador Ofqual a asignar las notas mediante un algoritmo que combinaba la nota estimada por cada profesor con el historial de resultados de su centro. Esta auditoría ética reconstruyó ese mecanismo en un prototipo de simulación y lo aplicó a las notas reales de 649 estudiantes de dos colegios portugueses (conjunto de datos *Student Performance*). Se compararon cuatro políticas de asignación: el algoritmo de Ofqual, una mezcla al 50 % con la nota del profesor, la nota del profesor sin algoritmo y el algoritmo con un proceso de apelación. Cada política se evaluó por grupo con 30 repeticiones aleatorias y un análisis de sensibilidad de 10 escenarios. Con el algoritmo de Ofqual, los estudiantes del colegio con peores resultados históricos sufrieron entre 2,7 y 3,2 veces más suspensos injustos que los del otro colegio, mientras que el sesgo medio fue prácticamente igual en ambos. El daño se concentró en estudiantes concretos cerca del aprobado, donde las métricas agregadas no lo detectan, y alcanzó indirectamente a estudiantes rurales y de familias con menos estudios. La apelación redujo el daño, pero la brecha creció cuando el acceso a ella fue desigual. Se concluye que el sistema no debería desplegarse en la forma evaluada y se proponen siete medidas de mitigación basadas en la evidencia obtenida.

*Palabras clave:* auditoría algorítmica, equidad, evaluación educativa, supervisión humana, Ofqual

\newpage

# Auditoría Ética de un Sistema de Asignación Automática de Notas: Simulación del Algoritmo de Ofqual (2020) con Datos Reales

Los sistemas automatizados que toman o condicionan decisiones sobre personas plantean una pregunta central para la ética de la inteligencia artificial: quién se beneficia, quién resulta perjudicado y cómo saberlo antes de que el daño ocurra. La evaluación educativa es un ámbito especialmente sensible, porque una nota puede decidir el acceso a la universidad, a una beca o a un empleo.

Este trabajo audita un caso real y documentado: el algoritmo con el que la Office of Qualifications and Examinations Regulation (Ofqual, 2020b) asignó las notas de GCSE, AS y A level en Inglaterra durante el verano de 2020. Como no es posible acceder a los datos individuales de aquel proceso, la auditoría reproduce su mecanismo en un prototipo y lo aplica a datos públicos reales de estudiantes de secundaria (Cortez, 2008). El objetivo es responder a la pregunta: ¿un algoritmo que asigna notas según el historial del centro perjudica de forma desigual a ciertos grupos de estudiantes, y qué medidas reducen ese daño?

Más allá del caso concreto, el trabajo busca mostrar qué debe considerarse para manejar la inteligencia artificial de forma ética: un sistema puede cumplir su objetivo técnico y, al mismo tiempo, causar daños que solo se descubren si se buscan de forma deliberada. Por eso la auditoría combina el análisis ético con prácticas técnicas verificables, como la documentación previa, las pruebas automatizadas y la reproducibilidad de los resultados.

El documento sigue la estructura de la rúbrica de evaluación del curso. Tras los objetivos, describe el sistema y su objetivo, y después los stakeholders y los datos. A continuación detalla el método técnico de la auditoría y presenta el análisis de sesgos y fairness. Luego examina la privacidad y la explicabilidad, la supervisión humana, la seguridad y la responsabilidad, y el impacto social y los riesgos. Por último, propone medidas de mitigación, discute los resultados y las lecciones para la implementación ética de soluciones de IA, y presenta las conclusiones, incluida la decisión sobre el despliegue. Los apéndices documentan la reproducibilidad, las pruebas automatizadas, los cambios realizados al diseño durante el estudio y los resultados completos.

# Objetivos

## Objetivo General

Evaluar, mediante una auditoría ética basada en simulación, los riesgos e impactos de un sistema de inteligencia artificial que asigna notas de forma automática, con el fin de identificar los criterios éticos que deben considerarse al diseñar, evaluar e implementar soluciones de inteligencia artificial que toman decisiones sobre personas.

## Objetivos Específicos

1. Describir el funcionamiento, el objetivo y el contexto del algoritmo de asignación de notas de Ofqual (2020), e identificar a las partes interesadas que afecta.
2. Reproducir el mecanismo del sistema en un prototipo de simulación con datos públicos reales, aplicando prácticas que permitan verificar el trabajo: diseño documentado antes de los resultados, pruebas automatizadas, control de versiones y reproducibilidad.
3. Analizar los sesgos y la equidad del sistema por grupo, con métricas de daño individual y agregado, y contrastar los resultados con el análisis oficial de Ofqual.
4. Evaluar la privacidad, la explicabilidad, la supervisión humana, la seguridad y la responsabilidad del sistema a la luz del marco normativo europeo sobre protección de datos e inteligencia artificial.
5. Valorar el impacto social y los riesgos del sistema, y proponer medidas de mitigación respaldadas por la evidencia obtenida.
6. Emitir una conclusión fundamentada sobre si el sistema debería desplegarse y sintetizar las consideraciones éticas aplicables a la implementación de cualquier solución de inteligencia artificial.

# Descripción del Sistema y Objetivo

## El Sistema Real de Ofqual

El 18 de marzo de 2020, el Gobierno británico anunció la cancelación de los exámenes de verano y pidió que los estudiantes recibieran una nota basada en la evaluación de la nota que con mayor probabilidad habrían obtenido (Ofqual, 2020c, p. 1). Ofqual solicitó a los centros dos datos por estudiante y asignatura: una nota estimada por el profesor, denominada *centre assessment grade* (CAG), y un ranking de los estudiantes. Los centros enviaron más de 5 millones de CAG y posiciones de ranking (Ofqual, 2020c, p. 2).

El modelo elegido, *Direct Centre Performance* (DCP), predecía la distribución de notas de cada centro a partir de su rendimiento histórico en la asignatura y reasignaba las notas siguiendo el ranking del profesor (Ofqual, 2020c, p. 4). Para los centros con pocos estudiantes, el modelo daba más peso a los CAG. Según el informe técnico, se calculaba la media armónica *n*~H~ del número de estudiantes del año actual y de los años históricos; si *n*~H~ era menor que 5 se usaban los CAG, si era mayor que 15 se usaba la predicción estadística, y entre ambos valores se aplicaba una transición lineal (Ofqual, 2020b, pp. 101–112).

Los resultados de A level se publicaron el 13 de agosto de 2020. El 17 de agosto, el Gobierno y Ofqual confirmaron que los estudiantes recibirían su CAG y que, si la nota calculada por el algoritmo era más alta, se mantendría esta última (Department for Education, 2020).

## Objetivo Declarado del Sistema

Ofqual perseguía dos objetivos: que las notas de 2020 tuvieran un valor comparable al de otros años y que el proceso fuera justo entre centros, ya que cada centro podía ser más o menos optimista al estimar las notas (Ofqual, 2020c, pp. 1–3). Su análisis inicial mostró que los CAG eran, en general, optimistas: de haberse usado sin ajuste, el porcentaje de notas A\* en A level habría pasado del 7,7 % en 2019 al 13,9 % en 2020, y el de notas B o superiores, del 51,1 % al 65 % (Ofqual, 2020c, p. 2).

El informe técnico detalla la distribución completa por nota. Con el algoritmo, el porcentaje de notas A\* quedó en el 8,9 % y el de notas B o superiores en el 53,8 %, cerca de los valores de 2019 (Ofqual, 2020b, Tabla 9.1, p. 126; Tabla 9.6, p. 134). Ese ajuste agregado tuvo un coste individual: el 39,1 % de los CAG de A level se rebajó (el 35,6 % en una nota, el 3,3 % en dos y el 0,2 % en tres o más), el 58,7 % no cambió y el 2,2 % subió (Ofqual, 2020b, Tabla 9.8, p. 135).

## El Sistema Auditado: Prototipo de Simulación

La auditoría no evalúa el sistema británico directamente, sino una simulación de su mecanismo aplicada a datos reales de otro país. Se compararon cuatro políticas de asignación de notas, cuya definición formal se presenta en la sección de método:

- **Política A (Ofqual):** el ranking del profesor se encaja en la distribución histórica de notas del colegio, con la regla de clases pequeñas.
- **Política B (mezcla 50/50):** la nota final es la media entre el resultado de la política A y la nota del profesor.
- **Política C (solo profesor):** la nota final es la nota del profesor, sin algoritmo; sirve como referencia.
- **Política D (Ofqual con apelación):** igual que la política A, pero el estudiante que pierde 2 puntos o más respecto a la nota del profesor puede apelar y una revisión humana le asigna la nota del profesor. Se evaluó en dos escenarios: apelación igual para todos y apelación desigual según la educación de los padres.

\newpage

# Stakeholders y Datos Utilizados

## Stakeholders

La Tabla 1 identifica a las partes interesadas del sistema, su interés, su poder sobre las decisiones y la forma en que el sistema les afecta.

**Tabla 1**

*Stakeholders del Sistema de Asignación Automática de Notas*

| Stakeholder | Interés | Poder sobre el sistema | Forma de afectación |
|---|---|---|---|
| Estudiantes | Recibir una nota justa que les permita continuar sus estudios o trabajar | Casi nulo; solo pueden apelar | Directa: la nota decide su acceso a la universidad |
| Estudiantes de centros con peor historial, rurales o de familias con menos estudios | El mismo | Menor que el resto, por tener menos recursos para apelar | Grupo más expuesto según los resultados de esta auditoría |
| Familias | El futuro académico de sus hijos | Bajo | Indirecta |
| Profesores | Que se respete su criterio profesional | Proponen el CAG y el ranking | El algoritmo corrige su juicio |
| Centros educativos | Reputación y equidad | Aportan los datos | Su historial condiciona la nota de sus estudiantes |
| Ofqual y juntas examinadoras | Mantener los estándares y la legitimidad del sistema | Diseñan y ejecutan el sistema | Responsabilidad institucional |
| Gobierno | Estabilidad del sistema educativo | Encarga el sistema y decide su retirada | Responsabilidad política |
| Universidades y empleadores | Notas comparables para seleccionar | Usan las notas | Dependen de su validez |
| Sociedad | Confianza en las instituciones | Indirecto | Pérdida de legitimidad si el sistema falla |

*Nota.* Elaboración propia.

## Datos del Sistema Real

Ofqual utilizó los CAG, los rankings, el historial de notas de cada centro y el rendimiento previo de los estudiantes (Ofqual, 2020c). Para su análisis de equidad por nivel socioeconómico empleó el índice de privación del barrio IDACI, procedente de la base de datos nacional de estudiantes (Ofqual, 2020a, p. 1).

## Datos Utilizados en esta Auditoría

### Origen, Licencia e Integridad

Se utilizó el conjunto de datos *Student Performance* del UCI Machine Learning Repository (Cortez, 2008), introducido por Cortez y Silva (2008). Contiene información de estudiantes de secundaria de dos colegios portugueses, Gabriel Pereira (GP) y Mousinho da Silveira (MS), con 33 variables: las notas de los dos primeros periodos (G1 y G2) y la nota final (G3) en una escala de 0 a 20, junto con variables demográficas, familiares y sociales. Se distribuye con licencia CC BY 4.0, que permite su uso citando la fuente.

El archivo comprimido se descargó el 30 de noviembre de 2026 desde el repositorio oficial. Para garantizar la integridad de los datos se calculó la huella criptográfica SHA-256 de cada archivo (Apéndice A, Tabla A2) y se escribieron pruebas automatizadas que verifican el número de filas, el rango de las notas y la existencia de exactamente dos colegios (Apéndice B). Los archivos originales nunca se modifican: toda transformación se realiza mediante código.

### Preparación de los Datos y Exclusiones

El análisis principal usa la asignatura de Portugués (*n* = 649); la de Matemáticas (*n* = 395) se reservó para el análisis de sensibilidad. Las notas G1 y G2 venían almacenadas como texto en el archivo original y se convirtieron a números enteros. No había valores faltantes.

Se excluyeron del análisis principal los 15 estudiantes con G3 = 0, porque probablemente abandonaron el curso y su nota no representa un examen real. Esta decisión no es neutral: 14 de los 15 estudiantes excluidos pertenecen al colegio MS. Por esa razón, su efecto se evaluó como escenario específico del análisis de sensibilidad.

Para el análisis por nivel socioeconómico se construyó la variable *educación de los padres* a partir del nivel educativo máximo entre la madre (Medu) y el padre (Fedu), que van de 0 (ninguna) a 4 (superior). Se clasificó como *secundaria o más* si el máximo era 3 o superior, y como *sin secundaria* en caso contrario. Los atributos sensibles del conjunto de datos, como el consumo de alcohol, la salud o las relaciones sentimentales, no se utilizaron en ningún cálculo.

### Análisis Exploratorio

El 84,6 % de los estudiantes aprobó (G3 ≥ 10, umbral de aprobado en Portugal). La Figura 1 muestra la distribución de la nota final.

**Figura 1**

*Distribución de la Nota Final (G3) en la Asignatura de Portugués*

![Distribución de la nota final](../reports/figures/01_g3_distribution.png)

*Nota.* *n* = 649. La línea discontinua marca el umbral de aprobado (10 puntos). Los 15 casos con G3 = 0 corresponden probablemente a abandonos.

Las notas de los periodos anteriores predicen bien la nota final: la correlación de Pearson entre G2 y G3 es *r* = ,92, y entre G1 y G3, *r* = ,83 (Figura 2). Por eso G2 resulta una base razonable para simular la nota que propondría un profesor antes del examen.

**Figura 2**

*Relación entre la Nota del Segundo Periodo (G2) y la Nota Final (G3)*

![G2 frente a G3](../reports/figures/03_g2_vs_g3.png)

*Nota.* Cada punto es un estudiante (*n* = 649). La línea punteada indica G3 = G2.

La Tabla 2 muestra que ya existen diferencias entre grupos en los datos reales, y la Figura 3 muestra la distribución completa por grupo. El hallazgo más relevante para la auditoría es que el colegio MS concentra desventajas sociales: el 53 % de sus estudiantes vive en zona rural (frente al 18 % en GP) y el 59,7 % tiene padres sin secundaria (frente al 37,1 % en GP). En consecuencia, el colegio funciona como una variable *proxy* (sustituta) del nivel socioeconómico, y un algoritmo que use el historial del colegio puede perjudicar indirectamente a esos grupos sin usar nunca sus variables.

**Tabla 2**

*Tamaño, Nota Final Media y Tasa de Aprobados por Grupo*

| Variable | Grupo | *n* | *M* de G3 | Aprobados |
|---|---|---|---|---|
| Colegio | Gabriel Pereira (GP) | 423 | 12,6 | 92,4 % |
| Colegio | Mousinho da Silveira (MS) | 226 | 10,7 | 69,9 % |
| Zona | Urbana | 452 | 12,3 | 87,6 % |
| Zona | Rural | 197 | 11,1 | 77,7 % |
| Sexo | Mujer | 383 | 12,3 | 86,9 % |
| Sexo | Hombre | 266 | 11,4 | 81,2 % |
| Educación de los padres | Sin secundaria | 292 | 11,2 | 80,5 % |
| Educación de los padres | Secundaria o más | 357 | 12,5 | 88,0 % |

*Nota.* Asignatura de Portugués, *n* = 649. *M* = media. Aprobado: G3 ≥ 10. Datos de Cortez (2008).

**Figura 3**

*Nota Final (G3) por Colegio, Zona, Sexo y Educación de los Padres*

![Nota final por grupo](../reports/figures/02_g3_by_group.png)

*Nota.* Diagramas de caja: la línea central es la mediana, la caja abarca del primer al tercer cuartil y los círculos son valores atípicos. La línea discontinua marca el aprobado.

\newpage

# Método de la Auditoría

## Diseño General

La auditoría siguió un diseño de simulación experimental. Se reconstruyó el mecanismo de Ofqual, se aplicaron cuatro políticas de asignación a una misma cohorte simulada y se compararon sus efectos por grupo. Como la nota final real (G3) es conocida, puede usarse como verdad de referencia: representa la nota que el estudiante habría obtenido en el examen. Esto permite medir errores que Ofqual no podía medir, porque en 2020 no hubo examen.

El diseño se documentó por escrito antes de programarlo, incluyendo las políticas, las métricas, los análisis de robustez y los límites previstos. Todo cambio posterior se registró con su fecha y su motivo, con el fin de evitar ajustar el experimento hasta obtener un resultado deseado (Apéndice C).

## Simulación de la Cohorte 2020

La Tabla 3 resume los parámetros de la simulación.

**Tabla 3**

*Parámetros de la Simulación en el Escenario Base*

| Parámetro | Valor | Justificación |
|---|---|---|
| Fracción de cada colegio usada como historial | 0,5 | Simula los años anteriores con la misma población |
| Optimismo medio del profesor | +1 punto | Ofqual (2020c, p. 2) documenta que los CAG fueron optimistas |
| Error aleatorio del profesor | Normal con media 0 y desviación típica 1 | Variabilidad del juicio docente |
| Tamaños de clase posibles | 5, 10, 15, 20 y 30 estudiantes | Cubren los tres tramos de la regla de Ofqual |
| Umbrales de clase pequeña | 5 y 15 | Valores oficiales (Ofqual, 2020b, p. 112) |
| Exclusión de G3 = 0 | Sí | Probable abandono (ver sección de datos) |
| Semillas aleatorias | 2020 a 2049 (30 repeticiones) | Evita depender de un único sorteo |

*Nota.* Los parámetros se definen en `src/ofqual_audit/simulation.py` mediante una estructura de configuración inmutable.

### División entre Historial y Cohorte

Dentro de cada colegio, la mitad de los estudiantes se asignó al azar al historial, que representa los años anteriores, y la otra mitad a la cohorte 2020. Tras excluir los casos con G3 = 0, cada repetición tiene una cohorte de 317 estudiantes: 211 de GP y 106 de MS.

### Nota Estimada por el Profesor

La nota que propone el profesor para cada estudiante *i* se simuló según la Ecuación 1, donde *o* es el optimismo, ε*~i~* es un error aleatorio normal con media 0 y desviación típica 1, y el redondeo lleva los valores terminados en 0,5 hacia arriba:

$$ CAG~i~ = mín(20, máx(0, redondeo(G2~i~ + o + ε~i~))) (1) $$

### Asignación de Clases

Los estudiantes de la cohorte de cada colegio se repartieron al azar en clases cuyo tamaño se sorteó entre los valores de la Tabla 3. La última clase de cada colegio recibe a los estudiantes restantes, por lo que puede ser más pequeña. Las clases de 15 estudiantes o menos se clasificaron como *pequeñas* y las demás como *grandes*.

## Políticas de Asignación de Notas

### Política A: Algoritmo de Ofqual

Para cada clase, el algoritmo ordena a los estudiantes por la nota del profesor, de menor a mayor; los empates se resuelven al azar. Al estudiante en la posición *k* (con *k* = 1, …, *n*) se le asigna el percentil de la Ecuación 2 y, con ese percentil, la nota histórica de su colegio en el mismo cuantil. Se usa el método de cuantil por inversión de la función de distribución, que siempre devuelve una nota que existe en el historial:

$$ p~k~ = (k − 0,5) / n (2) $$

Después se aplica la regla de clases pequeñas. El peso de la nota del profesor, *w*, depende del tamaño de la clase *n* según la Ecuación 3, y la nota final se obtiene con la Ecuación 4:

$$ w(n) = 1 si n ≤ 5;  w(n) = (15 − n) / 10 si 5 < n ≤ 15;  w(n) = 0 si n > 15 (3) $$

$$ A~i~ = redondeo(w · CAG~i~ + (1 − w) · Estadística~i~) (4) $$

Esta regla es idéntica a la oficial si se supone que el número de estudiantes de cada clase en los años anteriores es igual al actual, ya que entonces la media armónica *n*~H~ coincide con el tamaño de la clase (Ofqual, 2020b, p. 104). Hay una diferencia que se mantiene como simplificación declarada: Ofqual mezclaba distribuciones de notas de todo el centro, mientras que esta simulación mezcla notas individuales.

### Política B: Mezcla 50/50

La nota final es la media entre el resultado de la política A y la nota del profesor, redondeada al entero más cercano.

### Política C: Solo Profesor

La nota final es la nota del profesor. Funciona como referencia sin algoritmo, lo que permite separar el daño atribuible al algoritmo del que ya existiría sin él.

### Política D: Ofqual con Apelación

Parte del resultado de la política A. Tiene derecho a apelar el estudiante cuya nota en la política A es al menos 2 puntos menor que la nota del profesor. Si apela, una revisión humana le asigna la nota del profesor. Se definieron dos escenarios. En el escenario *D igual*, apelan todos los que tienen derecho. En el escenario *D desigual*, apela el 80 % de los estudiantes con padres con secundaria o más y el 40 % de los demás, para representar que apelar exige tiempo, información y confianza en la institución. Estos porcentajes son supuestos y no datos medidos; por eso se variaron en el análisis de sensibilidad.

## Métricas de Evaluación

Las métricas de la Tabla 4 se calcularon para la cohorte completa y por grupo: colegio, zona, sexo, educación de los padres y tamaño de clase.

**Tabla 4**

*Métricas de la Auditoría*

| Métrica | Definición | Qué mide |
|---|---|---|
| Error absoluto medio (MAE) | Media de \|nota asignada − G3\| | Precisión general |
| Sesgo medio | Media de (nota asignada − G3) | Si un grupo recibe sistemáticamente más o menos de lo que merece |
| Tasa de rebajados | Proporción con nota asignada menor que la nota del profesor | Lo que percibieron los estudiantes en 2020 |
| Tasa de suspensos injustos | Entre quienes aprueban según G3, proporción que la política suspende | El daño más grave para el estudiante |
| Tasa de aprobados injustos | Entre quienes suspenden según G3, proporción que la política aprueba | El coste de la inflación de notas |
| Brecha entre grupos | Diferencia de una métrica entre los grupos de una variable | Resumen de equidad |

*Nota.* Las tasas de suspensos y aprobados injustos son condicionales; si un grupo no tiene estudiantes en la situación de referencia, el valor no se calcula. pp = puntos porcentuales.

El criterio de equidad principal es la igualdad de oportunidades (*equal opportunity*; Hardt et al., 2016): entre quienes merecen aprobar, la probabilidad de ser suspendido debería ser la misma en todos los grupos. Se mide con la tasa de suspensos injustos, que equivale a la tasa de falsos negativos de la decisión de aprobar.

## Procedimiento Experimental

Para cada una de las 30 semillas se construyó una cohorte, se aplicaron las cinco variantes de política (A, B, C, D igual y D desigual) y se calcularon las métricas por grupo. Los resultados se resumieron con la media, el mínimo y el máximo entre semillas. El desempate del ranking y el sorteo de las apelaciones usan generadores aleatorios independientes, derivados de la semilla, para que modificar una parte del experimento no altere los sorteos de la otra.

## Análisis de Sensibilidad

Para comprobar qué conclusiones dependen de los supuestos, se repitió el experimento completo (30 semillas) en 10 escenarios. Cada escenario cambia un único supuesto respecto al base (Tabla 5).

**Tabla 5**

*Escenarios del Análisis de Sensibilidad*

| Escenario | Cambio respecto al escenario base |
|---|---|
| Base | Ninguno |
| Profesor sin optimismo | Optimismo 0 |
| Profesor muy optimista | Optimismo +2 |
| Optimismo desigual | +1,5 para estudiantes con padres sin secundaria y +0,5 para el resto |
| Incluir G3 = 0 | No se excluyen los posibles abandonos |
| Solo clases pequeñas | Tamaños de clase 5, 10 y 15 |
| Solo clases grandes | Tamaños de clase 20 y 30 |
| Apelación desigual extrema | Probabilidad de apelar de 0,8 frente a 0,2 |
| Apelación desigual leve | Probabilidad de apelar de 0,8 frente a 0,6 |
| Matemáticas | Asignatura de Matemáticas (*n* = 395) |

*Nota.* El escenario de optimismo desigual se añadió durante el estudio, porque Ofqual (2020a, p. 1) cita investigación según la cual los profesores sobreestiman más a los estudiantes desfavorecidos (Apéndice C).

## Reproducibilidad, Pruebas y Control de Versiones

El prototipo se programó en Python 3.13.2 con pandas 3.1.1 y NumPy 2.5.5; las figuras se generaron con Matplotlib 3.11.2 y las pruebas, con pytest 9.2.0. Las versiones se fijaron en un archivo de dependencias y el código se organizó en un paquete con módulos separados para los datos, la simulación, las políticas, las métricas y la ejecución de experimentos (Apéndice A).

La corrección del código se verificó con 34 pruebas automatizadas (Apéndice B). Además de ejemplos calculados a mano, las pruebas comprueban propiedades que deben cumplirse siempre, por ejemplo, que la política A nunca asigna una nota superior al máximo histórico del colegio en las clases grandes, o que una apelación nunca baja una nota.

El proyecto se gestionó con Git en un repositorio privado de GitHub, con un *commit* descriptivo por cada paso del trabajo y una etiqueta que identifica la versión entregada. Un sistema de integración continua (GitHub Actions) ejecuta en cada cambio las pruebas, el análisis exploratorio, el experimento, el análisis de sensibilidad y la exportación de datos de la interfaz, y comprueba que las tablas de resultados y los datos de la interfaz regenerados coinciden exactamente con los guardados, y que los datos de identificación del trabajo coinciden en todos los archivos. Esta comprobación garantizó que los resultados son idénticos en Windows y en Linux; en el proceso se detectó y corrigió una diferencia en los saltos de línea de los archivos CSV.

## Interfaz Interactiva

Para comunicar los resultados se desarrolló una interfaz web, que se muestra en la sección de explicabilidad y en el Apéndice D. La interfaz no recalcula los resultados: muestra datos generados por el mismo código probado del análisis, de modo que lo que se presenta coincide con este informe. Incluye una animación paso a paso del algoritmo en una clase de cada colegio, un explorador de 36 combinaciones de supuestos (tres niveles de optimismo, tres configuraciones de tamaño de clase y cuatro probabilidades de apelación), cada una promediada sobre 30 semillas, y un resumen de conclusiones. Se publicó en https://stevenfap1815.github.io/ofqual-audit-site/.

\newpage

# Sesgos y Análisis de Fairness

## Fuentes de Sesgo Identificadas

El análisis del mecanismo permitió identificar cinco fuentes de sesgo (Tabla 6).

**Tabla 6**

*Fuentes de Sesgo en el Sistema de Asignación de Notas*

| Sesgo | Mecanismo | Manifestación en el sistema |
|---|---|---|
| Histórico | El pasado del centro limita el resultado del estudiante | Nadie puede superar la nota máxima histórica de su centro |
| Por *proxy* | Una variable aparentemente neutral arrastra desigualdades | El historial del colegio refleja su composición socioeconómica |
| De agregación | Se trata a un grupo como si todos sus miembros fueran iguales | La nota depende del puesto en la clase, no del rendimiento propio |
| De medición | El dato de entrada no mide bien lo que se pretende | El CAG es optimista y no lo es por igual en todos los centros |
| Por tamaño | La regla de clases pequeñas da más peso al CAG optimista | En A level, el 18,5 % de los estudiantes estaba en centros con *n*~H~ ≤ 15, frente al 0,8 % en GCSE (fase 1) |

*Nota.* Los porcentajes de la última fila proceden de Ofqual (2020b, p. 107, Tabla 8.3).

## Resultados Globales

En precisión media, las cuatro políticas son casi equivalentes, con un error absoluto medio en torno a 1,15 puntos (Tabla 7). La política A no es más precisa que la nota del profesor, pero rebaja la nota del 43,6 % de los estudiantes. Una evaluación basada solo en la precisión global ocultaría el problema.

**Tabla 7**

*Resultados Globales por Política*

| Política | MAE | Sesgo medio | Rebajados | Suspensos injustos | Aprobados injustos |
|---|---|---|---|---|---|
| A: Ofqual | 1,18 | +0,15 | 43,6 % | 5,8 % | 44,1 % |
| B: Mezcla 50/50 | 1,15 | +0,59 | 12,2 % | 4,1 % | 48,7 % |
| C: Solo profesor | 1,14 | +0,58 | 0,0 % | 4,7 % | 43,0 % |
| D: Apelación igual | 1,16 | +0,42 | 31,4 % | 4,7 % | 46,1 % |
| D: Apelación desigual | 1,17 | +0,32 | 35,8 % | 5,2 % | 45,0 % |

*Nota.* Medias de 30 repeticiones; cohorte de 317 estudiantes por repetición. MAE y sesgo en puntos (escala de 0 a 20). Las tasas de aprobados injustos son altas porque el profesor simulado es optimista y hay pocos suspensos reales en la cohorte.

## Resultados por Grupo

La Tabla 8 y la Figura 4 muestran la tasa de suspensos injustos por grupo.

**Tabla 8**

*Tasa de Suspensos Injustos por Grupo y Política*

| Grupo | A: Ofqual | B: Mezcla | C: Profesor | D: Igual | D: Desigual |
|---|---|---|---|---|---|
| Colegio GP | 3,7 % | 2,8 % | 3,5 % | 2,7 % | 3,2 % |
| Colegio MS | 11,1 % | 7,5 % | 7,7 % | 9,4 % | 10,2 % |
| Zona urbana | 5,2 % | 3,9 % | 4,3 % | 4,2 % | 4,6 % |
| Zona rural | 7,5 % | 4,8 % | 5,7 % | 6,0 % | 6,6 % |
| Padres con secundaria o más | 3,7 % | 2,6 % | 3,0 % | 3,0 % | 3,1 % |
| Padres sin secundaria | 8,6 % | 6,2 % | 6,9 % | 6,9 % | 7,9 % |

*Nota.* Porcentaje de estudiantes que aprueban según G3 y que la política suspende. Medias de 30 repeticiones.

**Figura 4**

*Tasa de Suspensos Injustos por Grupo y Política*

![Suspensos injustos por grupo](../reports/figures/05_unfair_fail_by_group.png)

*Nota.* Las barras muestran la media de 30 repeticiones y las líneas de error, el mínimo y el máximo entre repeticiones.

Se observan cuatro hallazgos. Primero, el daño se concentra en el colegio MS: con la política A, el 11,1 % de sus estudiantes que aprobaban fueron suspendidos, frente al 3,7 % en GP, aproximadamente tres veces más. Segundo, el daño añadido por el algoritmo recae casi por completo en MS. Al restar la referencia sin algoritmo (política C), la política A añade 3,4 pp de suspensos injustos en MS y solo 0,2 pp en GP; parte de la brecha existe sin algoritmo, porque MS tiene más estudiantes cerca del aprobado. Tercero, se confirma el efecto *proxy*: sin usar nunca la zona ni la educación de los padres, el algoritmo perjudica más a los estudiantes rurales (7,5 % frente a 5,2 %) y a los de familias sin secundaria (8,6 % frente a 3,7 %).

Cuarto, la media no detecta el problema. Con la política A, el sesgo medio es de +0,14 puntos en GP y +0,16 en MS (Figura 5). Una auditoría basada solo en promedios por grupo concluiría que el sistema es justo, aunque los suspensos injustos se tripliquen en uno de los grupos. Esto ocurre porque, en la simulación, el historial procede de la misma población que la cohorte, de modo que el algoritmo está calibrado en promedio y el daño aparece en estudiantes concretos cerca del umbral.

**Figura 5**

*Sesgo Medio (Nota Asignada Menos Nota Real) por Grupo y Política*

![Sesgo medio por grupo](../reports/figures/04_bias_by_group.png)

*Nota.* Valores positivos indican que la política asigna más nota de la real. Las líneas de error muestran el mínimo y el máximo entre 30 repeticiones.

## Comparación con el Análisis Oficial de Ofqual

Ofqual comparó, por nivel socioeconómico, el porcentaje de estudiantes que alcanzaban cada nota con el CAG y con la nota final, y concluyó: "The analyses show no evidence that this year's process of awarding grades has introduced bias" [los análisis no muestran evidencia de que el proceso de este año haya introducido sesgo] (Ofqual, 2020c, p. 5). Sin embargo, sus propias tablas indican que en las notas bajas la rebaja fue mayor para los estudiantes de nivel socioeconómico bajo (Tabla 9).

**Tabla 9**

*Diferencia entre el CAG y la Nota Final de A Level por Nivel Socioeconómico en 2020*

| Umbral | Nivel socioeconómico bajo | Nivel socioeconómico alto |
|---|---|---|
| A\* | −4,20 pp | −5,86 pp |
| C o superior | −10,42 pp | −8,34 pp |
| D o superior | −4,77 pp | −3,38 pp |
| E o superior | −1,69 pp | −1,00 pp |

*Nota.* Diferencia en el porcentaje de estudiantes que alcanzan cada umbral entre la nota final y el CAG. Adaptado de Ofqual (2020a, pp. 2–3, Tablas Q.1, Q.4, Q.5 y Q.6).

El patrón coincide con el de esta simulación: el daño se concentra cerca de los umbrales bajos y en los grupos con más estudiantes cerca de ellos. El propio anexo reconoce que "it is difficult to draw firm conclusions" [es difícil extraer conclusiones firmes] (Ofqual, 2020a, p. 1), entre otras razones porque los centros fueron más o menos generosos con los CAG y porque los profesores tienden a sobreestimar más a los estudiantes desfavorecidos. La diferencia clave es que Ofqual no disponía de la nota real, ya que no hubo examen, y solo podía comparar con el CAG. Esta simulación sí dispone de ella y por eso puede medir suspensos injustos, a cambio de no ser el sistema real.

## Solidez de los Resultados

La Tabla 10 resume los indicadores clave en cada escenario de sensibilidad y la Figura 6 los muestra gráficamente.

**Tabla 10**

*Indicadores Clave en cada Escenario de Sensibilidad*

| Escenario | A: GP | A: MS | Daño añadido en MS (A − C) | Brecha por educación de los padres (A) | Brecha D igual → D desigual |
|---|---|---|---|---|---|
| Base | 3,7 % | 11,1 % | +3,4 pp | +4,9 pp | 4,0 → 4,8 pp |
| Profesor sin optimismo | 4,3 % | 12,9 % | −6,0 pp | +5,2 pp | 5,0 → 5,1 pp |
| Profesor muy optimista | 3,3 % | 9,7 % | +8,1 pp | +4,6 pp | 2,3 → 4,3 pp |
| Optimismo desigual | 3,7 % | 11,0 % | +3,9 pp | −1,2 pp | −1,2 → −0,6 pp |
| Incluir G3 = 0 | 4,0 % | 12,7 % | +5,5 pp | +5,2 pp | 4,5 → 5,3 pp |
| Solo clases pequeñas | 3,6 % | 9,8 % | +2,1 pp | +4,7 pp | 4,1 → 4,6 pp |
| Solo clases grandes | 3,8 % | 12,0 % | +4,3 pp | +4,8 pp | 4,2 → 5,1 pp |
| Apelación desigual extrema | 3,7 % | 11,1 % | +3,4 pp | +4,9 pp | 4,0 → 5,1 pp |
| Apelación desigual leve | 3,7 % | 11,1 % | +3,4 pp | +4,9 pp | 4,0 → 4,5 pp |
| Matemáticas | 9,8 % | 10,5 % | +3,9 pp | +8,4 pp | 7,7 → 8,7 pp |

*Nota.* A: GP y A: MS son tasas de suspensos injustos con la política A. Las brechas por educación de los padres se calculan como el valor del grupo sin secundaria menos el del grupo con secundaria o más. Medias de 30 repeticiones por escenario.

**Figura 6**

*Tasa de Suspensos Injustos por Colegio en cada Escenario de Sensibilidad*

![Sensibilidad](../reports/figures/06_sensitivity_unfair_fail_school.png)

*Nota.* Los círculos corresponden a la política A y las cruces a la política C. Azul: GP; rojo: MS.

Cuatro conclusiones se mantienen en todos los escenarios de la asignatura de Portugués. La primera es que, con la política A, MS sufre entre 2,7 y 3,2 veces más suspensos injustos que GP. La segunda, que las clases grandes agravan el daño en MS (12,0 % con solo clases grandes frente a 9,8 % con solo clases pequeñas). La tercera, que la brecha crece de forma sostenida cuanto menos accesible es la apelación para las familias con menos estudios. La cuarta, que incluir a los estudiantes con G3 = 0 aumenta el daño en MS, por lo que el resultado base es conservador.

Otras tres conclusiones dependen de los supuestos y deben matizarse. Que el algoritmo añada daño respecto al profesor depende del optimismo de este: sin optimismo, los errores del profesor suspenden a más estudiantes que el algoritmo, y la política A reduce los suspensos injustos. Además, en el escenario base MS sale más perjudicado que GP en el 73 % de las repeticiones, lo que indica una incertidumbre real. La brecha por educación de los padres se invierte si los profesores sobreestiman más a los estudiantes desfavorecidos, por lo que es un resultado frágil. Por último, en Matemáticas desaparece la diferencia entre colegios (9,8 % frente a 10,5 %), de modo que el efecto del colegio encontrado en Portugués no se generaliza a todas las asignaturas.

\newpage

# Privacidad y Explicabilidad

## Privacidad

El sistema real procesaba datos personales de millones de menores, como sus notas, su posición en el ranking y su centro, para tomar una decisión con efectos significativos sobre su futuro. El Reglamento General de Protección de Datos reconoce el derecho a no ser objeto de una decisión basada únicamente en el tratamiento automatizado que produzca efectos jurídicos o que afecte significativamente a la persona (Reglamento [UE] 2016/679, 2016, art. 22). Si el proceso de Ofqual era *únicamente* automatizado es discutible, porque intervenían los profesores; sin embargo, el algoritmo podía anular su juicio sin una revisión humana individual, que es precisamente la situación que esa norma busca evitar.

En los datos usados en esta auditoría, la información es anónima: no contiene nombres ni identificadores directos. Aun así, presenta dos riesgos. Por un lado, incluye atributos sensibles, como el consumo de alcohol, la salud, las relaciones sentimentales y la situación familiar; el prototipo aplica el principio de minimización de datos y no los utiliza, ya que solo emplea las notas, el colegio, la zona, el sexo y la educación de los padres. Por otro lado, la combinación de variables como el colegio, la edad, el sexo, la zona y el tamaño de la familia podría permitir reidentificar a estudiantes de colegios pequeños, porque funcionan como cuasiidentificadores. Por esa razón, los resultados se publican agregados y la interfaz muestra una clase simulada.

## Explicabilidad

La Tabla 11 evalúa la explicabilidad del sistema de Ofqual desde tres perspectivas.

**Tabla 11**

*Evaluación de la Explicabilidad del Sistema de Ofqual*

| Pregunta | Situación en el sistema de Ofqual | Valoración |
|---|---|---|
| ¿Se publicó cómo funcionaba? | Sí, en un informe técnico de 319 páginas, publicado el mismo día que los resultados de A level | Transparencia técnica, pero tardía |
| ¿Podía un estudiante entender su propia nota? | No: dependía del ranking, del historial del centro y de la regla de tamaño | Explicación individual insuficiente |
| ¿Era auditable antes de usarse? | El modelo se probó con datos de 2019, pero sus detalles técnicos se publicaron el mismo día que los resultados | Rendición de cuentas limitada |

*Nota.* Elaboración propia a partir de Ofqual (2020b, 2020c).

El modelo es simple y determinista, pero la simplicidad técnica no equivale a explicabilidad para la persona afectada. Una explicación útil para un estudiante sería: "tu profesor te situó en el puesto 12 de 30; en los años anteriores, el estudiante en ese puesto obtuvo un 9; por eso tu nota es 9, aunque tu profesor propuso un 10". Esa explicación revela el problema ético de fondo: la nota depende de otros estudiantes, no del propio rendimiento. La interfaz desarrollada en este proyecto muestra precisamente este proceso paso a paso, como ejemplo de explicabilidad orientada a la persona afectada (Figura 7).

**Figura 7**

*Interfaz Interactiva: Asignación de Notas en una Clase Simulada del Colegio MS*

![Interfaz, clase paso a paso](../reports/figures/07_dashboard_classroom.png)

*Nota.* Paso 4 de 5 de la animación, clase simulada MS-01 de 30 estudiantes (semilla 2021). Los círculos de color son las notas asignadas por el algoritmo; los círculos vacíos, la nota del profesor; los rombos, la nota real; y los anillos rojos, los suspensos injustos.

\newpage

# Supervisión Humana, Seguridad y Responsabilidad

## Supervisión Humana

En el sistema de Ofqual, la supervisión humana existía antes del algoritmo, porque el profesor proponía la nota y el ranking, y después de él, mediante las apelaciones. No obstante, el algoritmo podía corregir el juicio del profesor sin que nadie revisara cada caso. La política D permitió evaluar el efecto de la apelación (Tabla 12).

**Tabla 12**

*Tasa de Suspensos Injustos y Brecha por Educación de los Padres según el Acceso a la Apelación*

| Escenario de apelación | Padres con secundaria o más | Padres sin secundaria | Brecha |
|---|---|---|---|
| Todos apelan (D igual) | 3,0 % | 6,9 % | 4,0 pp |
| Apelan el 80 % frente al 60 % | — | — | 4,5 pp |
| Apelan el 80 % frente al 40 % (D desigual) | 3,1 % | 7,9 % | 4,8 pp |
| Apelan el 80 % frente al 20 % | — | — | 5,1 pp |

*Nota.* Porcentaje de estudiantes que aprueban según G3 y que la política D suspende, por educación de los padres. La brecha es la diferencia entre ambos grupos; las de los escenarios intermedios y extremo proceden del análisis de sensibilidad. — = no se calculó por separado.

Los resultados muestran tres cosas. La apelación reduce el daño, pero no lo elimina: en MS, los suspensos injustos bajan del 11,1 % con la política A al 9,4 % con la política D igual. Además, si apelar es más difícil para las familias con menos estudios, la brecha crece de forma sostenida, de 4,0 a 5,1 pp; la supervisión humana solo protege si es igualmente accesible para todos. Por último, el criterio de apelación tiene un punto ciego. Como solo puede apelar quien pierde 2 puntos o más, un estudiante al que el algoritmo baja de 10 a 9 cruza el umbral de aprobado sin poder apelar. La interfaz permite observar un caso así en la clase simulada del colegio MS. La revisión debería activarse por el impacto de la decisión, es decir, por cruzar el umbral de aprobado, y no solo por la magnitud del cambio.

## Seguridad y Robustez

En este contexto, la seguridad se entiende como la capacidad del sistema de no causar daños graves de forma inesperada y de comportarse de forma estable ante cambios razonables en sus supuestos. Se identificaron tres problemas.

El primero es la diferencia entre la precisión aparente y el daño real. Ofqual informó de que, en sus pruebas con datos de 2019, 51 de 55 asignaturas de A level situaron a más del 90 % de los estudiantes a una nota o menos de distancia de su resultado (Ofqual, 2020c, p. 4). Para un estudiante situado en un umbral, sin embargo, una nota de diferencia puede decidir su acceso a la universidad. En esta simulación, todas las políticas tienen un error medio parecido, pero un daño muy distinto por grupo.

El segundo es la dependencia de los supuestos: el análisis de sensibilidad mostró que conclusiones relevantes cambian con el optimismo del profesor. Un sistema con efectos de esta gravedad requiere un análisis de robustez publicado antes de su despliegue.

El tercero son las discontinuidades. La regla de clases pequeñas trata de forma distinta a los centros según su tamaño. Ofqual lo reconoció y optó por aceptar notas más altas en los centros pequeños para no perjudicar en términos absolutos a los estudiantes de centros grandes (Ofqual, 2020b, pp. 105–106). Esa decisión favoreció estructuralmente a los centros con grupos pequeños.

## Responsabilidad

La cadena de decisión estaba repartida: el Gobierno encargó el sistema, Ofqual lo diseñó, las juntas examinadoras lo ejecutaron y los centros aportaron los datos. Cuando la responsabilidad se reparte de este modo aparece un vacío de responsabilidad, porque cada actor puede atribuir el resultado a otro. La Tabla 13 recoge mecanismos de responsabilidad que mitigan ese vacío y la forma en que se aplicaron, a pequeña escala, en este proyecto.

**Tabla 13**

*Mecanismos de Responsabilidad Aplicados en esta Auditoría*

| Mecanismo | Aplicación en este proyecto |
|---|---|
| Diseño documentado antes de conocer los resultados, con registro de cambios | Documento de diseño con un registro fechado de cambios y correcciones (Apéndice C) |
| Resultados reproducibles por terceros | Semillas fijas, versiones de software fijadas e integración continua que regenera y compara los resultados |
| Pruebas de las propiedades del sistema | 34 pruebas automatizadas (Apéndice B) |
| Declaración explícita de límites | Límites declarados en el diseño, en los resultados y en este informe |
| Trazabilidad de los datos | Origen, licencia y huellas SHA-256 de cada archivo (Apéndice A) |

*Nota.* Elaboración propia.

En el marco europeo actual, el Reglamento de Inteligencia Artificial clasifica como de alto riesgo los sistemas destinados a evaluar los resultados del aprendizaje (Reglamento [UE] 2024/1689, 2024, anexo III, punto 3). Un sistema como el de Ofqual estaría sujeto hoy, entre otras obligaciones, a gestión de riesgos, gobernanza de datos, documentación técnica, transparencia y supervisión humana.

\newpage

# Impacto Social y Riesgos

## Impacto Social

El impacto del sistema puede analizarse en cuatro niveles. En el nivel individual, una nota injusta puede costar una plaza universitaria, una beca o un año de estudios; el daño es concreto, inmediato y difícil de revertir. En el nivel grupal, el daño se concentra en estudiantes de centros con peor historial que, en los datos analizados, son más a menudo rurales y de familias con menos estudios; el sistema reproduce la desigualdad existente y la presenta como un resultado objetivo. En el nivel ético, evaluar a cada estudiante a partir del rendimiento de otros estudiantes del pasado vulnera la idea de que cada persona debe ser evaluada por su propio mérito. En el nivel institucional, la sustitución de las notas calculadas pocos días después de su publicación (Department for Education, 2020) muestra la pérdida de confianza que puede causar un algoritmo insuficientemente evaluado.

## Matriz de Riesgos

**Tabla 14**

*Matriz de Riesgos del Sistema de Asignación Automática de Notas*

| Riesgo | Probabilidad | Impacto | Evidencia |
|---|---|---|---|
| Suspensos injustos concentrados en grupos desfavorecidos | Alta | Muy alto | 11,1 % en MS frente a 3,7 % en GP (Tabla 8) |
| Métricas agregadas que ocultan el daño | Alta | Alto | Sesgo medio casi idéntico por colegio (Figura 5); conclusión oficial de ausencia de sesgo |
| Apelación inaccesible para quien más la necesita | Media | Alto | La brecha crece de 4,0 a 5,1 pp (Tabla 12) |
| Estudiantes destacados limitados por el techo histórico de su centro | Media | Alto | Por diseño: nadie supera el máximo histórico del centro |
| Ventaja estructural de los centros con grupos pequeños | Alta | Medio | Ofqual (2020b, pp. 105–107); escenarios por tamaño de clase (Tabla 10) |
| Conclusiones que dependen de supuestos no verificados | Media | Medio | Análisis de sensibilidad (Tabla 10) |
| Pérdida de confianza pública | Alta | Alto | Sustitución de las notas calculadas (Department for Education, 2020) |

*Nota.* La probabilidad y el impacto son valoraciones cualitativas del autor basadas en la evidencia indicada.

\newpage

# Medidas de Mitigación

La Tabla 15 presenta las medidas de mitigación propuestas, ordenadas por prioridad. Cada una se apoya en un resultado de esta auditoría.

**Tabla 15**

*Medidas de Mitigación Propuestas y Evidencia que las Respalda*

| Prioridad | Medida | Evidencia |
|---|---|---|
| 1 | Usar la nota del profesor como suelo cerca del aprobado: el algoritmo no puede suspender a quien el profesor aprueba sin revisión humana individual | Ataca directamente los suspensos injustos y corrige el punto ciego de la apelación |
| 2 | Combinar el algoritmo con la nota del profesor en lugar de sustituirla | La política B reduce los suspensos injustos en MS del 11,1 % al 7,5 % y tiene la tasa global más baja (4,1 %) |
| 3 | Apelación gratuita, de oficio y acompañada: el centro apela sin depender de la familia | La brecha baja de 4,8 pp (acceso desigual) a 4,0 pp (acceso igual) |
| 4 | Medir el daño individual por grupo, no solo promedios, y publicarlo antes del despliegue | Las métricas medias no detectaron el problema |
| 5 | Publicar un análisis de sensibilidad de los supuestos clave | Varias conclusiones cambian con los supuestos |
| 6 | Ofrecer una explicación individual de cada nota (puesto, historial y regla aplicada) | Permite detectar errores y ejercer el derecho a impugnar |
| 7 | Someter el sistema a una revisión externa independiente antes del despliegue | Clarifica la responsabilidad y añade un control adicional |

*Nota.* Elaboración propia a partir de los resultados de las Tablas 7 a 12.

\newpage

# Discusión

## Interpretación de los Resultados

El hallazgo central de esta auditoría es que un sistema puede parecer justo cuando se lo evalúa en promedio y, al mismo tiempo, causar daños graves y desiguales a personas concretas. Con la política A, el sesgo medio fue prácticamente idéntico en ambos colegios, pero los suspensos injustos fueron unas tres veces más frecuentes en MS. Este resultado coincide con el patrón de las tablas oficiales de Ofqual (2020a), donde la rebaja fue mayor para los estudiantes de nivel socioeconómico bajo en los umbrales inferiores, y contrasta con su conclusión de que no había evidencia de sesgo (Ofqual, 2020c). La diferencia no se debe a que una de las dos evaluaciones esté mal calculada, sino a la pregunta que cada una hace: comparar distribuciones por grupo no permite ver a quién se perjudica dentro de cada grupo. La elección de la métrica de equidad es, por tanto, una decisión ética y no solo técnica. Medir la igualdad de oportunidades (Hardt et al., 2016), es decir, cuántos estudiantes que merecían aprobar fueron suspendidos, sí revela el daño.

El segundo resultado relevante es la discriminación por *proxy*. El algoritmo no utilizaba la zona de residencia ni el nivel educativo de las familias; aun así, perjudicó más a los estudiantes rurales y a los de familias sin secundaria, porque el historial del colegio arrastra esas desigualdades. Excluir las variables sensibles de un modelo no garantiza, por sí solo, un trato equitativo: es necesario analizar qué información indirecta contienen las variables que sí se usan.

El tercer resultado se refiere a la supervisión humana. La apelación redujo el daño, pero su eficacia dependió de quién podía usarla y de cuándo se activaba. Un mecanismo de revisión que exige iniciativa, tiempo y conocimientos a la persona afectada protege menos a quien más lo necesita. Además, un criterio basado en la magnitud del cambio dejó sin protección a estudiantes que perdieron solo un punto, pero cruzaron el umbral de aprobado. La supervisión humana es una salvaguarda solo si se diseña pensando en el impacto real sobre las personas y en la accesibilidad.

Por último, el análisis de sensibilidad mostró que algunas conclusiones dependen de los supuestos, en particular del optimismo de los profesores. Lejos de debilitar la auditoría, esta comprobación indica qué afirmaciones son sólidas y cuáles deben presentarse con matices. Un sistema con efectos tan graves sobre las personas debería someterse a este tipo de análisis antes de su despliegue y publicar sus resultados.

## Lecciones para la Implementación Ética de Soluciones de Inteligencia Artificial

Aunque el caso estudiado pertenece al ámbito educativo, sus lecciones son aplicables a cualquier solución de inteligencia artificial que tome o condicione decisiones sobre personas, como la concesión de créditos, la selección de personal o la priorización de pacientes. La Tabla 16 sintetiza las consideraciones que se desprenden de esta auditoría y la evidencia que las respalda.

**Tabla 16**

*Consideraciones Éticas para Implementar Soluciones de Inteligencia Artificial*

| Etapa | Consideración | Evidencia en esta auditoría |
|---|---|---|
| Antes de diseñar | Identificar a todas las personas afectadas, en especial a los grupos con menos capacidad para defenderse | Los estudiantes de centros con peor historial fueron el grupo más expuesto |
| Antes de diseñar | Preguntar si el sistema debe decidir o solo apoyar la decisión humana | La política B, que combina algoritmo y profesor, redujo los suspensos injustos |
| Durante el diseño | Analizar las variables *proxy* que pueden reproducir desigualdades | El historial del colegio perjudicó indirectamente a estudiantes rurales y de familias sin secundaria |
| Durante el diseño | Aplicar la minimización de datos y proteger la privacidad | Los atributos sensibles del conjunto de datos no se utilizaron |
| Durante la evaluación | Medir el daño individual por grupo, no solo promedios | El sesgo medio no detectó que los suspensos injustos se triplicaban |
| Durante la evaluación | Comparar con una referencia sin inteligencia artificial | La comparación con la política C permitió aislar el daño añadido por el algoritmo |
| Durante la evaluación | Comprobar la solidez de las conclusiones frente a los supuestos | Algunas conclusiones cambiaron con el optimismo del profesor |
| Antes del despliegue | Documentar el diseño, hacer reproducibles los resultados y verificarlos con pruebas | Diseño previo con registro de cambios, 34 pruebas automatizadas e integración continua |
| Antes del despliegue | Garantizar una supervisión humana accesible y activada por el impacto | La brecha creció con el acceso desigual a la apelación y apareció un punto ciego en el umbral de aprobado |
| Antes del despliegue | Explicar cada decisión a la persona afectada | La nota dependía de otros estudiantes, algo que solo una explicación individual hace visible |
| Antes del despliegue | Verificar el cumplimiento normativo y la clasificación de riesgo | Un sistema así sería hoy de alto riesgo según el Reglamento (UE) 2024/1689 |
| Después del despliegue | Asignar responsabilidades claras y vigilar los efectos de forma continua | El reparto de la cadena de decisión generó un vacío de responsabilidad |

*Nota.* Elaboración propia a partir de los resultados de esta auditoría.

Una lección transversal es que las prácticas técnicas de calidad también son herramientas éticas. Documentar el diseño antes de conocer los resultados evita ajustar el análisis a una conclusión deseada; las pruebas automatizadas y la reproducibilidad permiten que terceros verifiquen las afirmaciones; y declarar los límites evita presentar como ciertas conclusiones que dependen de supuestos. Sin estas prácticas, una auditoría ética no podría sostener sus propias conclusiones.

## Limitaciones

Esta auditoría tiene seis limitaciones. Primero, es una simulación y no una réplica: usa datos de Portugal, dos colegios y clases simuladas, y mezcla notas individuales en lugar de distribuciones de centro. Segundo, la nota del profesor es simulada a partir de G2, por lo que no recoge posibles sesgos reales de los profesores, por ejemplo de género u origen. Tercero, G3 no es un examen de 2020 y también tiene error de medida. Cuarto, la muestra es pequeña, con unos 106 estudiantes de MS por repetición, y la variabilidad entre repeticiones es amplia. Quinto, las probabilidades de apelación son supuestos y no datos medidos. Sexto, los resultados muestran asociaciones dentro de la simulación y no permiten establecer relaciones causales en el mundo real.

## Líneas de Trabajo Futuro

A partir de estas limitaciones se proponen cuatro líneas de trabajo. La primera es simular la solución finalmente adoptada en 2020, en la que cada estudiante recibió su CAG salvo que la nota calculada fuera más alta (Department for Education, 2020). La segunda, evaluar una apelación que se active al cruzar el umbral de aprobado, para comprobar si corrige el punto ciego identificado. La tercera, incorporar sesgos de los profesores por género u origen en la nota simulada. La cuarta, replicar la auditoría con datos de más centros, para que el análisis por centro no dependa de solo dos colegios.

# Conclusiones

En relación con los objetivos planteados, se extraen seis conclusiones:

1. El algoritmo de Ofqual perseguía un objetivo legítimo, mantener el valor de las notas y corregir el optimismo de los profesores, pero lo hizo condicionando la nota de cada estudiante al historial de su centro, una decisión con consecuencias directas para estudiantes, familias, profesores e instituciones.
2. Fue posible reproducir el mecanismo en un prototipo reproducible y verificable con datos públicos reales. Las prácticas aplicadas, como el diseño previo documentado, las 34 pruebas automatizadas, el control de versiones y la integración continua, permitieron sostener cada cifra del informe y corregir los errores detectados durante el estudio.
3. El sistema produce un daño desigual: los estudiantes del colegio con peor historial sufrieron entre 2,7 y 3,2 veces más suspensos injustos, y el perjuicio alcanzó de forma indirecta a estudiantes rurales y de familias con menos estudios. Las métricas agregadas, como las usadas en el análisis oficial, no detectan este daño.
4. El sistema presenta carencias de explicabilidad individual, una supervisión humana cuya protección depende del acceso de cada familia y un reparto de responsabilidades que dificulta la rendición de cuentas. Hoy sería un sistema de alto riesgo según el marco normativo europeo.
5. Su impacto social es alto, porque reproduce desigualdades existentes y las presenta como un resultado objetivo. Las medidas con mayor respaldo en la evidencia son usar la nota del profesor como suelo cerca del aprobado, combinar el algoritmo con el juicio docente y garantizar una apelación de oficio.
6. Implementar inteligencia artificial de forma ética exige considerar a las personas afectadas desde el diseño, medir el daño individual por grupo, analizar las variables *proxy*, comparar con alternativas sin inteligencia artificial, comprobar la solidez de los resultados y asegurar una supervisión humana accesible antes del despliegue.

## ¿Debería Desplegarse el Sistema?

El sistema no debería desplegarse en la forma evaluada (política A). Cumple su objetivo agregado, mantener una distribución de notas similar a la histórica, pero lo hace trasladando el error a estudiantes concretos y concentrándolo en grupos ya desfavorecidos. Las métricas que utilizó su diseñador no podían detectar ese daño.

El sistema solo sería defendible con cuatro condiciones: la nota del profesor como suelo cerca del aprobado, una revisión humana accesible y activada de oficio, métricas de daño individual por grupo publicadas antes de su uso y un análisis de sensibilidad independiente. Con esas condiciones, el sistema dejaría de ser un algoritmo que decide la nota y pasaría a ser una herramienta que ayuda a revisar notas optimistas, un papel mucho más fácil de justificar éticamente.

\newpage

# Referencias

Cortez, P. (2008). *Student performance* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T

Cortez, P., y Silva, A. (2008). Using data mining to predict secondary school student performance. En A. Brito y J. Teixeira (Eds.), *Proceedings of 5th Future Business Technology Conference (FUBUTEC 2008)* (pp. 5–12). EUROSIS-ETI.

Department for Education. (2020, 17 de agosto). *GCSE and A level students to receive centre assessment grades* [Noticia]. GOV.UK. https://www.gov.uk/government/news/gcse-and-a-level-students-to-receive-centre-assessment-grades

Hardt, M., Price, E., y Srebro, N. (2016). Equality of opportunity in supervised learning. En D. Lee, M. Sugiyama, U. Luxburg, I. Guyon y R. Garnett (Eds.), *Advances in Neural Information Processing Systems 29 (NIPS 2016)*. https://proceedings.neurips.cc/paper_files/paper/2016/hash/6a9659feb1216f14f7384ba499518b38-Abstract.html

Office of Qualifications and Examinations Regulation. (2020a). *Annex Q: Differences between CAGs and final grades by socio-economic group* (Ofqual/20/6656/3). https://assets.publishing.service.gov.uk/media/5f36711a8fa8f5174816b25f/6656-3_Annex_Q_-_Awarding_GCSE__AS__A_level__advanced_extension_awards_and_extended_project_qualifications_in_summer_2020_-_interim_report.pdf

Office of Qualifications and Examinations Regulation. (2020b). *Awarding GCSE, AS, A level, advanced extension awards and extended project qualifications in summer 2020: Interim report* (Ofqual/20/6656/1). https://www.gov.uk/government/publications/awarding-gcse-as-a-levels-in-summer-2020-interim-report

Office of Qualifications and Examinations Regulation. (2020c). *Executive summary: Awarding GCSE, AS, A level, advanced extension awards and extended project qualifications in summer 2020: Interim report* (Ofqual/20/6656/2). https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/909035/6656-2_-_Executive_summary.pdf

Reglamento (UE) 2016/679. (2016). Reglamento del Parlamento Europeo y del Consejo, de 27 de abril de 2016, relativo a la protección de las personas físicas en lo que respecta al tratamiento de datos personales y a la libre circulación de estos datos y por el que se deroga la Directiva 95/46/CE (Reglamento general de protección de datos). *Diario Oficial de la Unión Europea*, L 119, 1–88. https://eur-lex.europa.eu/eli/reg/2016/679/oj

Reglamento (UE) 2024/1689. (2024). Reglamento del Parlamento Europeo y del Consejo, de 13 de junio de 2024, por el que se establecen normas armonizadas en materia de inteligencia artificial (Reglamento de Inteligencia Artificial). *Diario Oficial de la Unión Europea*, L, 2024/1689. https://eur-lex.europa.eu/eli/reg/2024/1689/oj

\newpage

# Apéndice A

# Estructura del Proyecto y Reproducibilidad

El código, los datos, las pruebas y los documentos se organizaron como se indica en la Tabla A1. La Tabla A2 recoge las huellas de integridad de los datos y la Tabla A3, la secuencia de comandos que reproduce todos los resultados.

**Tabla A1**

*Estructura del Repositorio del Proyecto*

| Ruta | Contenido |
|---|---|
| `data/raw/` | Datos originales, que no se modifican |
| `data/README.md` | Origen, licencia, fecha de descarga y huellas SHA-256 de los datos |
| `src/ofqual_audit/data.py` | Carga y validación del conjunto de datos |
| `src/ofqual_audit/simulation.py` | Historial, nota del profesor y asignación de clases |
| `src/ofqual_audit/policies.py` | Políticas A, B, C y D |
| `src/ofqual_audit/metrics.py` | Métricas de precisión y de equidad por grupo |
| `src/ofqual_audit/experiment.py` | Repetición del experimento con varias semillas |
| `scripts/explore_data.py` | Análisis exploratorio y Figuras 1 a 3 |
| `scripts/run_experiment.py` | Experimento principal y Figuras 4 y 5 |
| `scripts/run_sensitivity.py` | Análisis de sensibilidad y Figura 6 |
| `scripts/export_dashboard_data.py` | Datos de la interfaz interactiva |
| `scripts/export_report_docx.js` | Conversión de este informe a Word con formato APA |
| `scripts/export_report_pdf.ps1` | Conversión del informe de Word a PDF |
| `scripts/check_metadata.py` | Comprobación de que autor, docente, materia y fecha coinciden en todos los archivos |
| `scripts/build_site.ps1` y `site/` | Montaje y portada del sitio público |
| `tests/` | 34 pruebas automatizadas |
| `reports/` | Tablas (CSV) y figuras generadas |
| `docs/` | Diseño, análisis exploratorio, resultados e informe |
| `dashboard/` | Interfaz interactiva |
| `.github/workflows/tests.yml` | Integración continua |

*Nota.* El repositorio de código es privado; el sitio público solo contiene la interfaz y el informe.

**Tabla A2**

*Huellas SHA-256 de los Archivos de Datos*

| Archivo | Filas | SHA-256 |
|---|---|---|
| `student-por.csv` | 649 | `A7594A11D7771C0EFE1A740824E0E833DA9C4CAD07C39A9766A874575563FB3F` |
| `student-mat.csv` | 395 | `E47F9EE225E1EE6E69B7564E6DAC7123E80B8486677FE111F351964CEF5DEC80` |
| `student.txt` | — | `F8D3E734E237071312790CA667330C66D75E706317F8D5E2125C479D70E962C1` |
| `student+performance.zip` | — | `82AE9D66437B9808DF42E8C89D2BB179C46E9CFBCF06F38ABC1D20B3B747E177` |

*Nota.* Datos descargados el 30 de noviembre de 2026 desde el UCI Machine Learning Repository (Cortez, 2008).

**Tabla A3**

*Comandos para Reproducir los Resultados (Windows, PowerShell)*

| Paso | Comando |
|---|---|
| 1. Crear el entorno virtual | `py -3.13 -m venv .venv` |
| 2. Instalar las dependencias | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` |
| 3. Ejecutar las pruebas | `.\.venv\Scripts\python.exe -m pytest -v` |
| 4. Indicar la ubicación del código | `$env:PYTHONPATH = "src"` |
| 5. Análisis exploratorio | `.\.venv\Scripts\python.exe scripts\explore_data.py` |
| 6. Experimento principal | `.\.venv\Scripts\python.exe scripts\run_experiment.py` |
| 7. Análisis de sensibilidad | `.\.venv\Scripts\python.exe scripts\run_sensitivity.py` |
| 8. Datos de la interfaz | `.\.venv\Scripts\python.exe scripts\export_dashboard_data.py` |
| 9. Informe en Word | `node scripts/export_report_docx.js` |
| 10. Informe en PDF | `powershell -File scripts/export_report_pdf.ps1` |

*Nota.* Los pasos 9 y 10 requieren Node.js con el paquete docx y Microsoft Word, respectivamente.

\newpage

# Apéndice B

# Pruebas Automatizadas

La Tabla B1 describe las 34 pruebas automatizadas, agrupadas por módulo. Todas se ejecutan en cada cambio mediante la integración continua.

**Tabla B1**

*Pruebas Automatizadas del Prototipo*

| Módulo | Pruebas | Qué verifican |
|---|---|---|
| Datos | 5 | Número de filas de cada asignatura (649 y 395) y 33 columnas; notas enteras entre 0 y 20; exactamente dos colegios; error ante una asignatura inexistente |
| Simulación | 7 | Redondeo de los valores terminados en 0,5 hacia arriba; cálculo de la educación de los padres; historial y cohorte disjuntos y completos; notas del profesor válidas y clases de un solo colegio; el optimismo desigual solo afecta al grupo indicado; misma semilla, mismo resultado; distinta semilla, distinto resultado |
| Políticas | 16 | Pesos de la regla de clases pequeñas en seis tamaños; las notas estadísticas no exceden el historial del colegio y respetan el ranking del profesor; la política A usa la nota del profesor en clases de 5 o menos y no supera el máximo histórico en clases grandes; la política B queda entre A y el profesor; la política C es igual a la nota del profesor; con apelación igual se corrigen todas las rebajas de 2 o más puntos; una apelación nunca baja la nota; error ante un escenario de apelación inexistente; reproducibilidad |
| Métricas | 3 | Cálculo de todas las métricas en un ejemplo resuelto a mano; tasa no calculable cuando ningún estudiante suspende; métricas y brechas por grupo |
| Experimento | 3 | Un bloque de resultados por semilla y por política; reproducibilidad; la media queda entre el mínimo y el máximo |

*Nota.* Las pruebas se encuentran en la carpeta `tests/` y se ejecutan con pytest 9.2.0.

\newpage

# Apéndice C

# Registro de Cambios del Diseño y Correcciones

La Tabla C1 recoge los cambios realizados al diseño del experimento y las correcciones de reporte, con su motivo.

**Tabla C1**

*Cambios al Diseño y Correcciones Realizadas Durante el Estudio*

| Cambio | Motivo |
|---|---|
| Versión inicial del diseño: cuatro políticas, seis métricas y análisis de robustez previstos | Definir el experimento antes de ejecutarlo |
| Corrección de la descripción de la política C: el Gobierno no aplicó solo la nota del profesor, sino que mantuvo la nota calculada cuando era más alta | Precisión histórica tras revisar las fuentes oficiales |
| Primera versión de resultados con variación únicamente de la semilla; análisis de sensibilidad pendiente | Implementación por etapas |
| Implementación del análisis de sensibilidad y adición del escenario de optimismo desigual, no previsto inicialmente | Ofqual (2020a) cita investigación sobre la mayor sobreestimación de estudiantes desfavorecidos |
| Precisión sobre la regla de clases pequeñas: los umbrales se marcaron como aproximación pendiente de verificar | Distinguir lo verificado de lo supuesto |
| Verificación de la regla en el informe técnico completo: umbrales 5 y 15 con transición lineal | Fidelidad al sistema real (Ofqual, 2020b, pp. 101–112) |
| Corrección de la brecha con apelación igual de 3,9 a 4,0 pp | La primera cifra se obtuvo restando valores ya redondeados |
| Eliminación de los títulos internos de las figuras | Adecuación al formato APA, en el que el título va en el texto |
| Corrección histórica: la sustitución de las notas la anunciaron el Gobierno y Ofqual, y no solo Ofqual | Verificación en la fuente oficial (Department for Education, 2020) |

*Nota.* El registro completo, con fechas, se encuentra en `docs/design.md`.

\newpage

# Apéndice D

# Resultados Completos y Explorador de Escenarios

La Tabla D1 presenta todas las métricas del escenario base para la cohorte completa y por colegio. La Figura D1 muestra el explorador de escenarios de la interfaz interactiva.

**Tabla D1**

*Métricas del Escenario Base por Política, para la Cohorte Completa y por Colegio*

| Política | Grupo | *n* | MAE | Sesgo | Rebajados | Suspensos injustos | Aprobados injustos |
|---|---|---|---|---|---|---|---|
| A: Ofqual | Todos | 317 | 1,18 | +0,15 | 43,6 % | 5,8 % | 44,1 % |
| A: Ofqual | GP | 211 | 1,17 | +0,14 | 43,3 % | 3,7 % | 50,6 % |
| A: Ofqual | MS | 106 | 1,21 | +0,16 | 44,3 % | 11,1 % | 39,8 % |
| B: Mezcla 50/50 | Todos | 317 | 1,15 | +0,59 | 12,2 % | 4,1 % | 48,7 % |
| B: Mezcla 50/50 | GP | 211 | 1,15 | +0,58 | 10,3 % | 2,8 % | 50,8 % |
| B: Mezcla 50/50 | MS | 106 | 1,17 | +0,61 | 15,9 % | 7,5 % | 47,2 % |
| C: Solo profesor | Todos | 317 | 1,14 | +0,58 | 0,0 % | 4,7 % | 43,0 % |
| C: Solo profesor | GP | 211 | 1,12 | +0,56 | 0,0 % | 3,5 % | 41,4 % |
| C: Solo profesor | MS | 106 | 1,17 | +0,63 | 0,0 % | 7,7 % | 43,9 % |
| D: Apelación igual | Todos | 317 | 1,16 | +0,42 | 31,4 % | 4,7 % | 46,1 % |
| D: Apelación igual | GP | 211 | 1,16 | +0,37 | 33,0 % | 2,7 % | 52,7 % |
| D: Apelación igual | MS | 106 | 1,18 | +0,52 | 28,4 % | 9,4 % | 41,7 % |
| D: Apelación desigual | Todos | 317 | 1,17 | +0,32 | 35,8 % | 5,2 % | 45,0 % |
| D: Apelación desigual | GP | 211 | 1,16 | +0,30 | 36,2 % | 3,2 % | 51,7 % |
| D: Apelación desigual | MS | 106 | 1,18 | +0,37 | 35,0 % | 10,2 % | 40,6 % |

*Nota.* Medias de 30 repeticiones. Las tablas completas por todos los grupos se encuentran en `reports/tables/metrics_summary.csv`.

**Figura D1**

*Explorador de Escenarios de la Interfaz Interactiva*

![Explorador de escenarios](../reports/figures/08_dashboard_explorer.png)

*Nota.* Escenario base (optimismo +1, clases mixtas y 40 % de apelación en familias sin secundaria). Disponible en https://stevenfap1815.github.io/ofqual-audit-site/dashboard/.
