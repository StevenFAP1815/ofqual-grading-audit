---
title_es: Ética de la inteligencia artificial: auditoría del algoritmo de calificación de Ofqual
title_en: Artificial intelligence ethics: an audit of the Ofqual grading algorithm
title_pt: Ética da inteligência artificial: auditoria do algoritmo de classificação do Ofqual
author: Steven Cuellar Justiniano
affiliation: Departamento de Informática y Robótica
university: Universidad Católica Boliviana "San Pablo"
orcid: https://orcid.org/0009-0000-8114-4564
email: stevencuellarjustiniano523@gmail.com
received: 03-12-2026
keywords_es: inteligencia artificial, ética, algoritmo
keywords_en: artificial intelligence, ethics, algorithm
keywords_pt: inteligência artificial, ética, algoritmo
---

<!--
  Fuente del artículo en formato de revista. scripts/export_article_docx.py lo convierte a
  Word sobre la plantilla de docs/template/. scripts/check_article.py comprueba las reglas
  de extensión, palabras clave y referencias.
  Convenciones: # = título de sección; ## = subtítulo; **Tabla N** / **Figura N** + *Título*
  = rótulos APA; *Nota.* = nota; [[eq:N]] = ecuación N definida en el script.
-->

# Resumen

El objetivo de la investigación fue evaluar desde la ética de la inteligencia artificial el algoritmo con el que Ofqual asignó las notas escolares en Inglaterra en 2020, cuando se cancelaron los exámenes. Se desarrolló una investigación con enfoque cuantitativo y diseño de simulación experimental: el mecanismo del algoritmo se reconstruyó en un prototipo y se aplicó a las notas reales de 649 estudiantes de dos colegios portugueses. Se compararon cuatro políticas de asignación, con 30 repeticiones aleatorias y diez escenarios de sensibilidad, mediante métricas de error y de daño por grupo. Los resultados muestran que, con el algoritmo, el colegio con peor historial acumula el 11,2 % (264/2 355) de suspensos injustos entre quienes merecían aprobar, frente al 3,7 % (216/5 858) del otro colegio, aunque el error medio es casi idéntico en ambos; el daño alcanza también al estudiantado rural y al de familias con menos estudios. La apelación reduce el daño, pero la brecha aumenta cuando el acceso a ella es desigual. En conclusión, el sistema evaluado no debería desplegarse sin una revisión humana accesible y sin métricas que midan el daño individual, porque las métricas agregadas no lo detectan.

*Palabras clave:* inteligencia artificial, ética, algoritmo

# Abstract

The objective of this research was to evaluate, from the perspective of artificial intelligence ethics, the algorithm used by Ofqual to award school grades in England in 2020, when examinations were cancelled. A study with a quantitative approach and an experimental simulation design was conducted: the mechanism of the algorithm was rebuilt in a prototype and applied to the real grades of 649 students from two Portuguese schools. Four grading policies were compared, with 30 random repetitions and ten sensitivity scenarios, using error and group harm metrics. The results show that, under the algorithm, the school with the weaker track record accumulates 11.2% (264/2,355) of unfair fails among students who deserved to pass, compared with 3.7% (216/5,858) at the other school, even though the mean error is almost identical in both; the harm also reaches rural students and those from families with less education. Appeals reduce the harm, but the gap widens when access to them is unequal. In conclusion, the evaluated system should not be deployed without accessible human review and without metrics that measure individual harm, because aggregate metrics do not detect it.

*Keywords:* artificial intelligence, ethics, algorithm

# Resumo

O objetivo desta pesquisa foi avaliar, a partir da ética da inteligência artificial, o algoritmo com que o Ofqual atribuiu as notas escolares na Inglaterra em 2020, quando os exames foram cancelados. Foi desenvolvida uma pesquisa com abordagem quantitativa e delineamento de simulação experimental: o mecanismo do algoritmo foi reconstruído em um protótipo e aplicado às notas reais de 649 estudantes de duas escolas portuguesas. Foram comparadas quatro políticas de atribuição, com 30 repetições aleatórias e dez cenários de sensibilidade, por meio de métricas de erro e de dano por grupo. Os resultados mostram que, com o algoritmo, a escola com pior histórico acumula 11,2% (264/2 355) de reprovações injustas entre quem merecia ser aprovado, contra 3,7% (216/5 858) na outra escola, embora o erro médio seja quase idêntico em ambas; o dano também atinge estudantes da zona rural e de famílias com menor escolaridade. O recurso reduz o dano, mas a diferença aumenta quando o acesso a ele é desigual. Em conclusão, o sistema avaliado não deveria ser implantado sem uma revisão humana acessível e sem métricas que meçam o dano individual, porque as métricas agregadas não o detectam.

*Palavras-chave:* inteligência artificial, ética, algoritmo

# Introducción

Los sistemas automatizados que toman o condicionan decisiones sobre personas plantean una pregunta central para la ética de la inteligencia artificial: quién se beneficia, quién resulta perjudicado y cómo saberlo antes de que el daño ocurra. Los algoritmos pueden producir resultados injustos aunque nadie lo pretenda, ya sea por la evidencia que usan, por la opacidad de sus reglas o por la dificultad de atribuir responsabilidades cuando fallan (Mittelstadt et al., 2016). Un ejemplo conocido es el de un algoritmo sanitario que, al usar el gasto médico como sustituto de la necesidad de atención, asignaba menos recursos a pacientes negros igual de enfermos (Obermeyer et al., 2019).

La evaluación educativa es un ámbito especialmente sensible, porque una nota puede decidir el acceso a la universidad, a una beca o a un empleo. En 2020, la pandemia obligó a cancelar los exámenes en Inglaterra, y el regulador Office of Qualifications and Examinations Regulation (Ofqual) asignó las notas de GCSE, AS y A level mediante un algoritmo que combinaba la nota estimada por el profesorado con el historial de resultados de cada centro (Ofqual, 2020c). Pocos días después de publicarse los resultados, el Gobierno y Ofqual sustituyeron las notas calculadas por las estimadas por el profesorado (Department for Education, 2020), y en Irlanda un sistema similar también retiró el componente basado en el historial de los centros (Kelly, 2021).

El análisis oficial comparó la distribución de notas por nivel socioeconómico y concluyó que no había evidencia de que el proceso hubiera introducido sesgo (Ofqual, 2020c). Ese tipo de análisis, sin embargo, no puede mostrar a qué estudiantes concretos perjudicó el algoritmo, porque en 2020 no existía la nota real de un examen con la que comparar. Este trabajo aborda ese vacío mediante una simulación en la que la nota real sí es conocida. Su objetivo es auditar éticamente un sistema de asignación automática de notas basado en el algoritmo de Ofqual, evaluar sus sesgos, su equidad, su privacidad, su explicabilidad, la supervisión humana, su impacto social y sus riesgos, y determinar con evidencia si debería desplegarse y con qué medidas de mitigación.

El artículo es resultado del trabajo final de la asignatura Aspectos Éticos y Sociales de la Inteligencia Artificial, de la carrera de Ingeniería en Inteligencia Artificial, en el nivel de licenciatura.

# Metodología

La investigación tiene un enfoque cuantitativo y un diseño de simulación experimental, complementado con un análisis documental del funcionamiento del sistema real y del marco normativo europeo sobre protección de datos e inteligencia artificial. Se reconstruyó el mecanismo del algoritmo de Ofqual en un prototipo, se aplicaron varias políticas de asignación a una misma cohorte simulada y se compararon sus efectos por grupo. Como la nota final real es conocida, se usa como verdad de referencia: representa la nota que cada estudiante habría obtenido en el examen.

Se utilizó el conjunto de datos público Student Performance del repositorio UCI Machine Learning Repository, con licencia CC BY 4.0, que contiene las notas de estudiantes de secundaria de dos colegios portugueses, Gabriel Pereira (GP) y Mousinho da Silveira (MS). La muestra principal es la asignatura de Portugués, con 649 estudiantes; la de Matemáticas, con 395, se reservó para el análisis de sensibilidad. Las notas van de 0 a 20 y el aprobado se fija en 10. Se excluyeron del análisis principal los 15 estudiantes con nota final igual a 0, probables abandonos, y su efecto se evaluó como escenario aparte. La variable educación de los padres se construyó con el nivel máximo entre madre y padre: secundaria o más, o sin secundaria. Los atributos sensibles del conjunto, como la salud o el consumo de alcohol, no se usaron.

En cada repetición, la mitad del estudiantado de cada colegio se asignó al azar al historial, que representa los años anteriores, y la otra mitad a la cohorte evaluada, de 317 estudiantes: 211 de GP y 106 de MS. La nota propuesta por el profesorado para cada estudiante *i* se simuló con la Ecuación 1, a partir de la nota del segundo periodo (G2), un optimismo medio *o* de un punto y un error aleatorio normal ε~i~ con media 0 y desviación típica 1. La cohorte se repartió al azar en clases de 5, 10, 15, 20 y 30 estudiantes.

[[eq:1]]

Se compararon cuatro políticas. En la política A, que reproduce el algoritmo de Ofqual, se ordena al estudiantado de cada clase según la nota del profesorado; al estudiante en la posición *k* de una clase de *n* estudiantes se le asigna el percentil de la Ecuación 2 y la nota histórica de su colegio en ese percentil. Después, la Ecuación 3 combina esa nota estadística (*E*~i~) con la del profesorado según el tamaño de la clase: el peso *w* vale 1 si *n* ≤ 5, (15 − *n*)/10 si 5 < *n* ≤ 15 y 0 si *n* > 15, como en la regla oficial para clases pequeñas. La política B es la media entre el resultado de A y la nota del profesorado. La política C es la nota del profesorado sin algoritmo, que sirve como referencia. La política D es la política A con apelación: quien pierde 2 puntos o más respecto a la nota del profesorado puede apelar, y una revisión humana le asigna esa nota. La política D se evaluó con apelación igual para todo el estudiantado y con apelación desigual, en la que apela el 80 % de quienes tienen padres con secundaria o más y el 40 % del resto.

[[eq:2]]

[[eq:3]]

Para cada política y grupo (colegio, zona, sexo, educación de los padres y tamaño de clase) se calcularon el error absoluto medio (MAE) y el sesgo medio respecto a la nota real, la tasa de rebajados respecto a la nota del profesorado, la tasa de suspensos injustos, que es la proporción de estudiantes que aprueban según la nota real y a quienes la política suspende, y la tasa de aprobados injustos. La tasa de suspensos injustos equivale a la tasa de falsos negativos de la decisión de aprobar y es el criterio principal de equidad. El experimento se repitió con 30 semillas aleatorias; los porcentajes se calcularon con los casos acumulados en las 30 repeticiones. Además, se repitió completo en diez escenarios de sensibilidad que cambian un supuesto cada vez: el optimismo del profesorado, el tamaño de las clases, la probabilidad de apelar, la inclusión de las notas iguales a 0 y la asignatura.

El prototipo se programó en Python 3.13 con pandas, NumPy y Matplotlib, con versiones fijadas. El diseño se documentó antes de programarlo y cada cambio posterior se registró con su motivo. El código se verificó con 34 pruebas automatizadas y se gestionó con Git; un sistema de integración continua regenera en cada cambio todos los resultados y comprueba que coinciden con los publicados. Se desarrolló también una interfaz web que muestra el funcionamiento del algoritmo paso a paso.

# Resultados y discusión

## Descripción del sistema y objetivo

El 18 de marzo de 2020 se cancelaron los exámenes de verano en Inglaterra. Ofqual pidió a los centros una nota estimada por el profesorado para cada estudiante, denominada *centre assessment grade* (CAG), y un ranking del estudiantado; los centros enviaron más de 5 millones de notas y posiciones (Ofqual, 2020c, pp. 1–2). El modelo elegido predecía la distribución de notas de cada centro a partir de su rendimiento histórico y reasignaba las notas siguiendo el ranking. En los centros con pocos estudiantes daba más peso a los CAG, con umbrales de 5 y 15 estudiantes (Ofqual, 2020b, pp. 101–112).

El objetivo declarado era que las notas de 2020 tuvieran un valor comparable al de otros años y que el proceso fuera justo entre centros con distinto grado de optimismo. Sin ajuste, el porcentaje de notas A\* en A level habría pasado del 7,7 % en 2019 al 13,9 % en 2020 (Ofqual, 2020c, p. 2); con el algoritmo quedó en el 8,9 % (Ofqual, 2020b, p. 134). Ese ajuste agregado tuvo un coste individual: el 39,1 % de los CAG de A level se rebajó, el 58,7 % no cambió y el 2,2 % subió (Ofqual, 2020b, p. 135). El sistema cumplía así su objetivo estadístico, pero trasladaba la corrección a estudiantes concretos.

## Stakeholders y datos utilizados

Las partes interesadas son el estudiantado, cuya nota decide su acceso a la universidad y que solo puede apelar; las familias; el profesorado, cuyo juicio corrige el algoritmo; los centros, cuyo historial condiciona la nota de su estudiantado; Ofqual y las juntas examinadoras, que diseñan y ejecutan el sistema; el Gobierno, que lo encarga y decide su retirada; y las universidades y empleadores, que usan las notas para seleccionar. El grupo más expuesto es el estudiantado de centros con peor historial, porque su nota depende de un pasado que no controla y porque suele tener menos recursos para apelar.

Los datos de estudiantes de secundaria de Portugal (Cortez, 2008) muestran desigualdades previas al algoritmo (Tabla 1). El 84,6 % (549/649) del estudiantado aprueba, pero la tasa de aprobados es menor en MS, en la zona rural y en las familias sin secundaria. El colegio MS concentra desventajas sociales: el 52,7 % (119/226) de su estudiantado vive en zona rural, frente al 18,4 % (78/423) en GP, y el 59,7 % (135/226) tiene padres sin secundaria, frente al 37,1 % (157/423) en GP. Por eso el colegio funciona como una variable *proxy*, es decir, sustituta, del nivel socioeconómico: un algoritmo que use el historial del colegio puede perjudicar a esos grupos sin usar nunca sus variables. La nota del segundo periodo predice bien la final (*r* = 0,92), lo que la hace una base razonable para simular la nota del profesorado.

**Tabla 1**

*Tamaño, Nota Final Media y Aprobados por Grupo en los Datos Reales*

| Variable | Grupo | *n* | Nota final media | Aprobados |
|---|---|---|---|---|
| Colegio | GP | 423 | 12,6 | 92,4 % (391/423) |
| Colegio | MS | 226 | 10,7 | 69,9 % (158/226) |
| Zona | Urbana | 452 | 12,3 | 87,6 % (396/452) |
| Zona | Rural | 197 | 11,1 | 77,7 % (153/197) |
| Sexo | Mujer | 383 | 12,3 | 86,9 % (333/383) |
| Sexo | Hombre | 266 | 11,4 | 81,2 % (216/266) |
| Educación de los padres | Secundaria o más | 357 | 12,5 | 88,0 % (314/357) |
| Educación de los padres | Sin secundaria | 292 | 11,2 | 80,5 % (235/292) |

*Nota.* Asignatura de Portugués. Aprobado: nota final de 10 o más, en una escala de 0 a 20. Elaboración propia a partir de Cortez (2008).

## Sesgos y análisis de fairness

El análisis del mecanismo identifica cinco fuentes de sesgo. El sesgo histórico impide que un estudiante supere la nota máxima que su centro obtuvo en el pasado. El sesgo por *proxy* hace que el historial del centro arrastre su composición socioeconómica. El sesgo de agregación asigna la nota según el puesto en la clase y no según el rendimiento propio. El sesgo de medición procede de que el CAG es optimista y no lo es por igual en todos los centros. Por último, la regla de clases pequeñas da más peso al CAG optimista en los centros con pocos estudiantes.

En precisión media, las cuatro políticas son casi equivalentes, con un error absoluto medio de entre 1,14 y 1,18 puntos (Tabla 2). La política A no es más precisa que la nota del profesorado, pero rebaja la nota del 43,6 % (4 151/9 510) del estudiantado. Una evaluación basada solo en la precisión global ocultaría el problema.

**Tabla 2**

*Resultados Globales por Política*

| Política | MAE | Sesgo medio | Rebajados | Suspensos injustos | Aprobados injustos |
|---|---|---|---|---|---|
| A: Ofqual | 1,18 | +0,15 | 43,6 % (4 151/9 510) | 5,8 % (480/8 213) | 44,6 % (579/1 297) |
| B: Mezcla 50/50 | 1,15 | +0,59 | 12,2 % (1 161/9 510) | 4,2 % (341/8 213) | 49,0 % (636/1 297) |
| C: Solo profesorado | 1,14 | +0,58 | 0,0 % (0/9 510) | 4,7 % (386/8 213) | 43,0 % (558/1 297) |
| D: Apelación igual | 1,16 | +0,42 | 31,4 % (2 990/9 510) | 4,7 % (384/8 213) | 46,5 % (603/1 297) |
| D: Apelación desigual | 1,17 | +0,32 | 35,8 % (3 403/9 510) | 5,2 % (428/8 213) | 45,5 % (590/1 297) |

*Nota.* Casos acumulados en 30 repeticiones de una cohorte de 317 estudiantes. MAE y sesgo en puntos, en una escala de 0 a 20. Los aprobados injustos son altos porque el profesorado simulado es optimista.

La Tabla 3 y la Figura 1 muestran que el daño se concentra en el colegio MS: con la política A, el 11,2 % (264/2 355) de su estudiantado que merecía aprobar es suspendido, frente al 3,7 % (216/5 858) en GP, unas tres veces más. Parte de esa brecha existe sin algoritmo, porque MS tiene más estudiantes cerca del aprobado, pero el daño añadido por el algoritmo respecto a la política C recae casi por completo en MS: 3,5 puntos porcentuales (pp), frente a 0,2 pp en GP. Estos datos indican además un efecto *proxy*: sin usar nunca la zona ni la educación de los padres, el algoritmo suspende injustamente al 7,6 % (171/2 262) del estudiantado rural, frente al 5,2 % (309/5 951) del urbano, y al 8,6 % (304/3 528) del de familias sin secundaria, frente al 3,8 % (176/4 685) del resto.

**Tabla 3**

*Tasa de Suspensos Injustos por Grupo y Política*

| Grupo | A: Ofqual | B: Mezcla | C: Profesorado | D: Igual | D: Desigual |
|---|---|---|---|---|---|
| Colegio GP | 3,7 % (216/5 858) | 2,8 % (164/5 858) | 3,5 % (205/5 858) | 2,7 % (161/5 858) | 3,2 % (187/5 858) |
| Colegio MS | 11,2 % (264/2 355) | 7,5 % (177/2 355) | 7,7 % (181/2 355) | 9,5 % (223/2 355) | 10,2 % (241/2 355) |
| Zona urbana | 5,2 % (309/5 951) | 3,9 % (232/5 951) | 4,3 % (257/5 951) | 4,2 % (248/5 951) | 4,7 % (277/5 951) |
| Zona rural | 7,6 % (171/2 262) | 4,8 % (109/2 262) | 5,7 % (129/2 262) | 6,0 % (136/2 262) | 6,7 % (151/2 262) |
| Padres con secundaria o más | 3,8 % (176/4 685) | 2,6 % (122/4 685) | 3,0 % (142/4 685) | 3,0 % (139/4 685) | 3,2 % (148/4 685) |
| Padres sin secundaria | 8,6 % (304/3 528) | 6,2 % (219/3 528) | 6,9 % (244/3 528) | 6,9 % (245/3 528) | 7,9 % (280/3 528) |

*Nota.* Estudiantes suspendidos por la política entre quienes aprueban según la nota real, acumulados en 30 repeticiones.

**Figura 1**

*Tasa de Suspensos Injustos por Grupo y Política*

![Suspensos injustos por grupo](../reports/figures/05_unfair_fail_by_group.png)

*Nota.* Las barras muestran la media de 30 repeticiones y las líneas de error, el mínimo y el máximo entre repeticiones.

La media no detecta el problema. Con la política A, el sesgo medio es de +0,14 puntos en GP y de +0,16 en MS (Figura 2). Una auditoría basada solo en promedios por grupo concluiría que el sistema es justo, aunque los suspensos injustos se tripliquen en uno de los grupos. Esto ocurre porque, en la simulación, el historial procede de la misma población que la cohorte: el algoritmo está calibrado en promedio y el daño aparece en estudiantes concretos cerca del umbral de aprobado.

**Figura 2**

*Sesgo Medio (Nota Asignada Menos Nota Real) por Grupo y Política*

![Sesgo medio por grupo](../reports/figures/04_bias_by_group.png)

*Nota.* Los valores positivos indican que la política asigna más nota de la real. Las líneas de error muestran el mínimo y el máximo entre 30 repeticiones.

El patrón coincide con el de las tablas oficiales de Ofqual. Aunque su análisis concluyó que no había evidencia de sesgo (Ofqual, 2020c, p. 5), sus propias cifras muestran que, en los umbrales bajos, la rebaja respecto al CAG fue mayor para el estudiantado de nivel socioeconómico bajo (Tabla 4). La diferencia es que Ofqual solo podía comparar con el CAG, mientras que esta simulación compara con la nota real y por eso puede medir suspensos injustos.

**Tabla 4**

*Diferencia entre el CAG y la Nota Final de A Level por Nivel Socioeconómico en 2020*

| Umbral | Nivel socioeconómico bajo | Nivel socioeconómico alto |
|---|---|---|
| A\* | −4,20 pp | −5,86 pp |
| C o superior | −10,42 pp | −8,34 pp |
| D o superior | −4,77 pp | −3,38 pp |
| E o superior | −1,69 pp | −1,00 pp |

*Nota.* Diferencia en el porcentaje de estudiantes que alcanzan cada umbral entre la nota final y el CAG. Adaptado de Ofqual (2020a, pp. 2–3).

La Tabla 5 y la Figura 3 resumen la solidez de estos resultados. En todos los escenarios de Portugués, MS sufre con la política A entre 2,7 y 3,2 veces más suspensos injustos que GP, las clases grandes agravan el daño en MS y la inclusión de las notas iguales a 0 lo aumenta, por lo que el resultado base es conservador. En cambio, el daño añadido por el algoritmo depende del optimismo del profesorado: sin optimismo, los errores del profesorado suspenden a más estudiantes que el algoritmo. La brecha por educación de los padres se invierte si el profesorado sobreestima más a los grupos desfavorecidos, y en Matemáticas desaparece la diferencia entre colegios. Estas conclusiones deben presentarse con matices.

**Tabla 5**

*Indicadores Clave en cada Escenario de Sensibilidad*

| Escenario | A: GP | A: MS | Daño añadido en MS (A − C) | Brecha por educación de los padres (A) |
|---|---|---|---|---|
| Base | 3,7 % | 11,1 % | +3,4 pp | +4,9 pp |
| Profesorado sin optimismo | 4,3 % | 12,9 % | −6,0 pp | +5,2 pp |
| Profesorado muy optimista | 3,3 % | 9,7 % | +8,1 pp | +4,6 pp |
| Optimismo desigual | 3,7 % | 11,0 % | +3,9 pp | −1,2 pp |
| Incluir notas iguales a 0 | 4,0 % | 12,7 % | +5,5 pp | +5,2 pp |
| Solo clases pequeñas | 3,6 % | 9,8 % | +2,1 pp | +4,7 pp |
| Solo clases grandes | 3,8 % | 12,0 % | +4,3 pp | +4,8 pp |
| Matemáticas | 9,8 % | 10,5 % | +3,9 pp | +8,4 pp |

*Nota.* Tasas de suspensos injustos con la política A, como media de las tasas de 30 repeticiones por escenario; por eso el escenario base difiere en una décima de la Tabla 3. Optimismo desigual: +1,5 puntos para el estudiantado con padres sin secundaria y +0,5 para el resto. Los dos escenarios de apelación no cambian estas columnas y se muestran en la Tabla 6.

**Figura 3**

*Tasa de Suspensos Injustos por Colegio en cada Escenario de Sensibilidad*

![Sensibilidad](../reports/figures/06_sensitivity_unfair_fail_school.png)

*Nota.* Los círculos corresponden a la política A y las cruces a la política C. Azul: GP; rojo: MS.

## Privacidad y explicabilidad

El sistema real procesaba datos personales de millones de menores para tomar una decisión con efectos significativos sobre su futuro. El Reglamento General de Protección de Datos reconoce el derecho a no ser objeto de decisiones basadas únicamente en un tratamiento automatizado que afecten significativamente a la persona (Reglamento [UE] 2016/679, 2016, art. 22). Si el proceso era únicamente automatizado es discutible, porque intervenía el profesorado, pero el algoritmo podía anular su juicio sin revisión individual. Los datos usados en esta auditoría son anónimos, aunque incluyen atributos sensibles que el prototipo no utiliza, y combinaciones como colegio, edad, sexo y zona podrían reidentificar a estudiantes; por eso los resultados se publican agregados.

En explicabilidad, Ofqual publicó un informe técnico extenso, pero el mismo día que los resultados de A level, y un estudiante no podía entender su propia nota. El modelo es simple, pero la simplicidad técnica no equivale a explicabilidad para la persona afectada. Una explicación útil sería: "tu profesor te situó en el puesto 12 de 30; en años anteriores, el estudiante en ese puesto obtuvo un 9; por eso tu nota es 9, aunque tu profesor propuso un 10". Esa explicación revela el problema de fondo: la nota depende de otros estudiantes y no del propio rendimiento. La interfaz desarrollada muestra este proceso paso a paso (Figura 4).

**Figura 4**

*Interfaz Interactiva: Asignación de Notas en una Clase Simulada del Colegio MS*

![Interfaz, clase paso a paso](../reports/figures/07_dashboard_classroom.png)

*Nota.* Clase simulada de 30 estudiantes. Los círculos de color son las notas asignadas por el algoritmo; los círculos vacíos, la nota del profesorado; los rombos, la nota real; y los anillos rojos, los suspensos injustos.

## Supervisión humana, seguridad y responsabilidad

En el sistema de Ofqual, la supervisión humana existía antes del algoritmo, porque el profesorado proponía la nota y el ranking, y después de él, mediante las apelaciones. La política D permite evaluar esta segunda salvaguarda (Tabla 6). La apelación reduce el daño, pero no lo elimina: en MS, los suspensos injustos bajan del 11,2 % (264/2 355) con la política A al 9,5 % (223/2 355) con apelación igual. Si apelar es más difícil para las familias con menos estudios, la brecha crece: en el análisis de sensibilidad pasa de 4,0 pp con acceso igual a 4,5, 4,8 y 5,1 pp cuando la probabilidad de apelar del grupo sin secundaria baja a 0,6, 0,4 y 0,2. Además, el criterio tiene un punto ciego: quien baja de 10 a 9 cruza el umbral de aprobado sin poder apelar, porque solo pierde un punto.

**Tabla 6**

*Suspensos Injustos por Educación de los Padres según el Acceso a la Apelación*

| Escenario | Padres con secundaria o más | Padres sin secundaria | Brecha |
|---|---|---|---|
| A: sin apelación | 3,8 % (176/4 685) | 8,6 % (304/3 528) | 4,9 pp |
| D: apelación igual | 3,0 % (139/4 685) | 6,9 % (245/3 528) | 4,0 pp |
| D: apelación desigual (80 % frente a 40 %) | 3,2 % (148/4 685) | 7,9 % (280/3 528) | 4,8 pp |

*Nota.* Casos acumulados en 30 repeticiones. La brecha es la diferencia entre ambos grupos.

En seguridad, Ofqual informó de que en sus pruebas con datos de 2019 la mayoría de las asignaturas situaron a más del 90 % del estudiantado a una nota o menos de su resultado (Ofqual, 2020c, p. 4), pero para quien está en un umbral una nota decide su futuro. Las conclusiones relevantes cambian con los supuestos, y la regla de clases pequeñas trata de forma distinta a los centros según su tamaño. En responsabilidad, la cadena de decisión estaba repartida entre el Gobierno, Ofqual, las juntas examinadoras y los centros, lo que crea un vacío en el que cada actor puede atribuir el resultado a otro. Hoy, un sistema destinado a evaluar resultados del aprendizaje se considera de alto riesgo en la Unión Europea y debe cumplir obligaciones de gestión de riesgos, documentación, transparencia y supervisión humana (Reglamento [UE] 2024/1689, 2024, anexo III).

## Impacto social y riesgos

El impacto del sistema se manifiesta en cuatro niveles. En el individual, una nota injusta puede costar una plaza universitaria o un año de estudios. En el grupal, el daño se concentra en estudiantes de centros con peor historial, que en los datos analizados son más a menudo rurales y de familias con menos estudios. En el ético, evaluar a cada estudiante a partir del rendimiento de otros vulnera la idea de que cada persona debe ser evaluada por su propio mérito. En el institucional, la retirada de las notas calculadas muestra la pérdida de confianza que puede causar un algoritmo insuficientemente evaluado. La Tabla 7 resume los riesgos principales.

**Tabla 7**

*Matriz de Riesgos del Sistema de Asignación Automática de Notas*

| Riesgo | Probabilidad | Impacto | Evidencia |
|---|---|---|---|
| Suspensos injustos concentrados en grupos desfavorecidos | Alta | Muy alto | 11,2 % en MS frente a 3,7 % en GP (Tabla 3) |
| Métricas agregadas que ocultan el daño | Alta | Alto | Sesgo medio casi idéntico por colegio (Figura 2) |
| Apelación inaccesible para quien más la necesita | Media | Alto | La brecha crece con el acceso desigual (Tabla 6) |
| Techo histórico para estudiantes destacados | Media | Alto | Nadie supera el máximo histórico de su centro |
| Ventaja de los centros con grupos pequeños | Alta | Medio | Regla de clases pequeñas (Tabla 5) |
| Pérdida de confianza pública | Alta | Alto | Retirada de las notas calculadas en 2020 |

*Nota.* La probabilidad y el impacto son valoraciones cualitativas basadas en la evidencia indicada.

## Medidas de mitigación

La medida prioritaria es usar la nota del profesorado como suelo cerca del aprobado, de modo que el algoritmo no pueda suspender a quien el profesorado aprueba sin una revisión humana individual; esto ataca los suspensos injustos y corrige el punto ciego de la apelación. La segunda es combinar el algoritmo con la nota del profesorado en lugar de sustituirla: la política B reduce los suspensos injustos en MS del 11,2 % (264/2 355) al 7,5 % (177/2 355) y tiene la tasa global más baja, del 4,2 % (341/8 213). La tercera es una apelación gratuita y de oficio, iniciada por el centro sin depender de la familia, ya que con acceso igual la brecha baja de 4,8 a 4,0 pp. Se proponen además medir y publicar el daño individual por grupo antes del despliegue, publicar un análisis de sensibilidad de los supuestos, ofrecer una explicación individual de cada nota y someter el sistema a una revisión externa independiente.

## Discusión

El hallazgo central es que un sistema puede parecer justo cuando se evalúa en promedio y, al mismo tiempo, causar daños graves y desiguales a personas concretas. La diferencia entre la conclusión oficial y la de esta auditoría no se debe a un error de cálculo, sino a la pregunta que hace cada una: comparar distribuciones por grupo no permite ver a quién se perjudica dentro de cada grupo. La elección de la métrica de equidad es, por tanto, una decisión ética. Medir la igualdad de oportunidades (Hardt et al., 2016), es decir, cuántos estudiantes que merecían aprobar fueron suspendidos, sí revela el daño. Cuando las tasas base difieren entre grupos, como ocurre entre GP y MS, no es posible igualar a la vez todas las métricas de equidad (Chouldechova, 2017), por lo que quien diseña el sistema debe decidir y justificar qué error considera más grave.

La discriminación por *proxy* confirma que excluir las variables sensibles no garantiza un trato equitativo. El algoritmo no usaba la zona ni la educación de las familias y, aun así, perjudicó más a esos grupos, de forma análoga a como el gasto sanitario sustituía la necesidad de atención en el caso estudiado por Obermeyer et al. (2019). La sensibilidad al optimismo del profesorado es coherente con la evidencia de que las notas estimadas por el profesorado son poco precisas y de que, entre el estudiantado con altas calificaciones, las de origen desfavorecido tienden a ser subestimadas (Murphy y Wyness, 2020). Así, ni el juicio docente ni el algoritmo son neutrales por sí solos, y la combinación de ambos con revisión humana resulta más defendible que cualquiera de los dos por separado.

Los resultados sobre la apelación muestran que la supervisión humana protege solo si es accesible y se activa por el impacto de la decisión, no solo por su magnitud. La comparación entre Inglaterra e Irlanda muestra que ambos países terminaron retirando el componente basado en el historial de los centros (Kelly, 2021), lo que coincide con el riesgo institucional identificado. Las auditorías internas que documentan el diseño, los supuestos y los riesgos antes del despliegue permiten cerrar el vacío de responsabilidad (Raji et al., 2020); en este trabajo, el diseño documentado antes de los resultados, las pruebas automatizadas y la reproducibilidad permitieron sostener cada cifra y distinguir las conclusiones sólidas de las frágiles.

El estudio tiene límites que deben considerarse al interpretar los resultados. Es una simulación con datos de Portugal, dos colegios y clases simuladas, que mezcla notas individuales en lugar de distribuciones de centro. La nota del profesorado se simula a partir de G2, por lo que no recoge posibles sesgos reales de género u origen; la nota final también tiene error de medida, y las probabilidades de apelación son supuestos. Los resultados muestran asociaciones dentro de la simulación y no relaciones causales en el sistema real.

# Conclusiones

El algoritmo de Ofqual perseguía un objetivo legítimo, mantener el valor de las notas y corregir el optimismo del profesorado, pero lo hizo condicionando la nota de cada estudiante al historial de su centro. La auditoría muestra que esa decisión produce un daño desigual: el estudiantado del colegio con peor historial sufre unas tres veces más suspensos injustos, y el perjuicio alcanza de forma indirecta al estudiantado rural y al de familias con menos estudios. Las métricas agregadas, como las del análisis oficial, no detectan este daño, porque el sistema está calibrado en promedio y el error se concentra en personas cercanas al umbral de aprobado.

El sistema presenta además carencias de explicabilidad individual, una supervisión humana cuya protección depende del acceso de cada familia y un reparto de responsabilidades que dificulta la rendición de cuentas. Por ello, no debería desplegarse en la forma evaluada. Solo sería defendible con cuatro condiciones: la nota del profesorado como suelo cerca del aprobado, una revisión humana accesible y activada de oficio, métricas de daño individual por grupo publicadas antes de su uso y un análisis de sensibilidad independiente. Con esas condiciones dejaría de ser un algoritmo que decide la nota y pasaría a ser una herramienta que ayuda a revisar notas optimistas.

Más allá del caso, implementar inteligencia artificial de forma ética exige considerar desde el diseño a las personas afectadas, medir el daño individual por grupo, analizar las variables *proxy*, comparar con una alternativa sin algoritmo, comprobar la solidez de los resultados frente a los supuestos y garantizar una supervisión humana accesible antes del despliegue. Las prácticas técnicas de calidad, como documentar el diseño, probar el código y hacer reproducibles los resultados, son también herramientas éticas, porque permiten que terceros verifiquen cada afirmación.

# Referencias

Chouldechova, A. (2017). Fair prediction with disparate impact: A study of bias in recidivism prediction instruments. *Big Data*, *5*(2), 153–163. https://doi.org/10.1089/big.2016.0047

Cortez, P. (2008). *Student performance* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T

Department for Education. (2020, 17 de agosto). *GCSE and A level students to receive centre assessment grades* [Noticia]. GOV.UK. https://www.gov.uk/government/news/gcse-and-a-level-students-to-receive-centre-assessment-grades

Hardt, M., Price, E., y Srebro, N. (2016). Equality of opportunity in supervised learning. En D. Lee, M. Sugiyama, U. Luxburg, I. Guyon y R. Garnett (Eds.), *Advances in Neural Information Processing Systems 29 (NIPS 2016)*. https://proceedings.neurips.cc/paper_files/paper/2016/hash/6a9659feb1216f14f7384ba499518b38-Abstract.html

Kelly, A. (2021). A tale of two algorithms: The appeal and repeal of calculated grades systems in England and Ireland in 2020. *British Educational Research Journal*, *47*(3), 725–741. https://doi.org/10.1002/berj.3705

Mittelstadt, B. D., Allo, P., Taddeo, M., Wachter, S., y Floridi, L. (2016). The ethics of algorithms: Mapping the debate. *Big Data & Society*, *3*(2). https://doi.org/10.1177/2053951716679679

Murphy, R., y Wyness, G. (2020). Minority report: The impact of predicted grades on university admissions of disadvantaged groups. *Education Economics*, *28*(4), 333–350. https://doi.org/10.1080/09645292.2020.1761945

Obermeyer, Z., Powers, B., Vogeli, C., y Mullainathan, S. (2019). Dissecting racial bias in an algorithm used to manage the health of populations. *Science*, *366*(6464), 447–453. https://doi.org/10.1126/science.aax2342

Office of Qualifications and Examinations Regulation. (2020a). *Annex Q: Differences between CAGs and final grades by socio-economic group* (Ofqual/20/6656/3). https://assets.publishing.service.gov.uk/media/5f36711a8fa8f5174816b25f/6656-3_Annex_Q_-_Awarding_GCSE__AS__A_level__advanced_extension_awards_and_extended_project_qualifications_in_summer_2020_-_interim_report.pdf

Office of Qualifications and Examinations Regulation. (2020b). *Awarding GCSE, AS, A level, advanced extension awards and extended project qualifications in summer 2020: Interim report* (Ofqual/20/6656/1). https://www.gov.uk/government/publications/awarding-gcse-as-a-levels-in-summer-2020-interim-report

Office of Qualifications and Examinations Regulation. (2020c). *Executive summary: Awarding GCSE, AS, A level, advanced extension awards and extended project qualifications in summer 2020: Interim report* (Ofqual/20/6656/2). https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/909035/6656-2_-_Executive_summary.pdf

Raji, I. D., Smart, A., White, R. N., Mitchell, M., Gebru, T., Hutchinson, B., Smith-Loud, J., Theron, D., y Barnes, P. (2020). Closing the AI accountability gap: Defining an end-to-end framework for internal algorithmic auditing. En *Proceedings of the 2020 Conference on Fairness, Accountability, and Transparency* (pp. 33–44). Association for Computing Machinery. https://doi.org/10.1145/3351095.3372873

Reglamento (UE) 2016/679. (2016). Reglamento del Parlamento Europeo y del Consejo, de 27 de abril de 2016, relativo a la protección de las personas físicas en lo que respecta al tratamiento de datos personales y a la libre circulación de estos datos y por el que se deroga la Directiva 95/46/CE (Reglamento general de protección de datos). *Diario Oficial de la Unión Europea*, L 119, 1–88. https://eur-lex.europa.eu/eli/reg/2016/679/oj

Reglamento (UE) 2024/1689. (2024). Reglamento del Parlamento Europeo y del Consejo, de 13 de junio de 2024, por el que se establecen normas armonizadas en materia de inteligencia artificial (Reglamento de Inteligencia Artificial). *Diario Oficial de la Unión Europea*, L, 2024/1689. https://eur-lex.europa.eu/eli/reg/2024/1689/oj

# Sobre el autor

Steven Cuellar Justiniano es estudiante de la licenciatura en Ingeniería en Inteligencia Artificial del Departamento de Informática y Robótica de la Universidad Católica Boliviana "San Pablo". Su formación incluye programación, aprendizaje automático, NLP, y ética de la inteligencia artificial. Este artículo es su primer trabajo de investigación, centrado en la auditoría ética y reproducible de sistemas algorítmicos que toman decisiones sobre personas.

# Financiamiento de la investigación

Con recursos propios.

# Declaración de intereses

Declara no tener ningún conflicto de intereses que pueda haber influido en los resultados obtenidos o las interpretaciones propuestas.

# Declaración de consentimiento informado

El estudio se realizó respetando el Código de ética y buenas prácticas editoriales de publicación. Solo se utilizaron datos públicos y anónimos, distribuidos con una licencia que permite su uso, y documentos oficiales publicados; no participaron personas ni instituciones de forma directa.

# Derechos de uso

Copyright © 2026 por Steven Cuellar Justiniano. Este texto está protegido por la Licencia Creative Commons Atribución 4.0 Internacional.

Usted es libre para compartir, copiar y redistribuir el material en cualquier medio o formato y adaptar el documento, remezclar, transformar y crear a partir del material para cualquier propósito, incluso comercialmente, siempre que cumpla la condición de atribución: usted debe reconocer el crédito de una obra de manera adecuada, proporcionar un enlace a la licencia, e indicar si se han realizado cambios. Puede hacerlo en cualquier forma razonable, pero no de forma tal que sugiera que tiene el apoyo del licenciante o lo recibe por el uso que hace.
