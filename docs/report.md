# Auditoría ética de un sistema de asignación automática de notas

**Caso:** algoritmo de estandarización de Ofqual (Inglaterra, 2020), simulado sobre datos reales
**Autor:** Steven Cuéllar · **Fecha:** noviembre de 2026
**Repositorio:** código, datos, pruebas y resultados reproducibles en este mismo proyecto
**Interfaz interactiva:** `dashboard/index.html`

---

## Resumen

En 2020 la pandemia canceló los exámenes finales en Inglaterra y el regulador Ofqual asignó las
notas con un algoritmo que combinaba la nota propuesta por cada profesor con el historial de
resultados de su centro. Esta auditoría reconstruye el mecanismo en un prototipo y lo aplica a
notas reales de 649 estudiantes de dos colegios portugueses (dataset *Student Performance*).
Comparamos cuatro políticas de asignación y medimos su efecto por grupo, con 30 simulaciones por
escenario y un análisis de sensibilidad de 10 escenarios.

**Resultado principal:** con el algoritmo tipo Ofqual, los estudiantes del colegio con peores
resultados históricos sufren entre 2,7 y 3,2 veces más **suspensos injustos** (aprobaban en la
realidad y el algoritmo los suspende) que los del otro colegio, mientras que el **sesgo medio** por
colegio es prácticamente el mismo. El daño se concentra en personas concretas cerca del aprobado y
las métricas agregadas, como las que usó Ofqual, no lo detectan.

**Conclusión:** el sistema **no debería desplegarse** en la forma evaluada. Solo sería defendible
con la nota del profesor como suelo, revisión humana accesible y obligatoria antes de suspender a
alguien, y métricas de daño individual por grupo publicadas antes del despliegue.

---

## Metodología en breve

| Elemento | Decisión | Justificación |
|---|---|---|
| Datos | *Student Performance* (UCI), Portugués, 649 estudiantes | Notas reales con contexto socioeconómico; licencia abierta (Cortez, 2008) |
| "Verdad" | Nota final real G3 | Es la nota que el estudiante obtuvo realmente |
| Nota del profesor | G2 + optimismo (+1 de media) + error aleatorio | G2 predice G3 con correlación 0,92; Ofqual documenta que los profesores fueron optimistas |
| Historial del colegio | La mitad de cada colegio, al azar, hace de "años anteriores" | Simula la distribución histórica que usó Ofqual |
| Clases | Tamaños simulados de 5 a 30 | Permite reproducir la regla de grupos pequeños (umbrales 5 y 15, verificados en Ofqual, 2020a, §8.4) |
| Repeticiones | 30 semillas por escenario; 10 escenarios de sensibilidad | Evita conclusiones basadas en un sorteo afortunado |
| Calidad | 34 pruebas automáticas, integración continua, resultados verificados en Windows y Linux | Reproducibilidad y trazabilidad |

Los detalles están en `docs/design.md` (diseño y registro de cambios), `docs/eda.md` (análisis
exploratorio) y `docs/results.md` (resultados completos).

---

## 1. Descripción del sistema y objetivo

### 1.1 El sistema real

El 18 de marzo de 2020 el Gobierno británico canceló los exámenes de verano. El Secretario de
Estado pidió que los resultados se basaran en un rango de evidencias y que la distribución de notas
siguiera un patrón similar al de otros años (Ofqual, 2020b). Ofqual pidió a los centros dos
informaciones por estudiante y asignatura: una **nota estimada por el profesor** (*Centre
Assessment Grade*, CAG) y un **ranking** de los estudiantes. Los centros enviaron más de 5 millones
de CAG (Ofqual, 2020b).

El modelo elegido, *Direct Centre Performance* (DCP), predecía la distribución de notas de cada
centro a partir de su historial y reasignaba las notas siguiendo el ranking del profesor. En los
centros con pocos estudiantes se daba más peso al CAG. Según el informe técnico, si la media
armónica del número de estudiantes (actual e histórico) era menor que 5 se usaban los CAG, si era
mayor que 15 la predicción estadística, y entre ambos una mezcla lineal (Ofqual, 2020a, págs.
101-112).

Tras la publicación de resultados y las críticas, Ofqual decidió el 17 de agosto de 2020 otorgar a
cada estudiante la **más alta** entre la nota del profesor y la calculada (Ofqual, 2020d).

### 1.2 Objetivo declarado

Ofqual buscaba (1) que las notas de 2020 tuvieran un valor comparable a las de otros años y (2)
ser justo entre centros, porque cada centro podía ser más o menos optimista al estimar notas
(Ofqual, 2020b). Si se hubieran usado solo los CAG, el porcentaje de A* en A level habría subido
del 7,7 % al 13,9 % (Ofqual, 2020b).

### 1.3 El sistema auditado (nuestra simulación)

Simulamos el mecanismo con cuatro políticas:

| Política | Regla |
|---|---|
| **A: Ofqual** | Ranking del profesor encajado en la distribución histórica del colegio, con la regla de clases pequeñas |
| **B: Mezcla 50/50** | Mitad resultado de A, mitad nota del profesor |
| **C: Solo profesor** | Nota del profesor, sin algoritmo (referencia) |
| **D: Ofqual + apelación** | A, pero quien pierde 2 puntos o más puede apelar y recibe la nota del profesor. Dos escenarios: todos apelan (D-igual) o apelan menos las familias con menos estudios (D-desigual) |

**Límite importante:** es una simulación del mecanismo sobre datos de Portugal, no una réplica del
sistema británico. Ofqual mezclaba *distribuciones* de notas del centro y nosotros mezclamos notas
*individuales*; usamos dos colegios y clases simuladas.

---

## 2. Stakeholders y datos utilizados

### 2.1 Stakeholders (partes interesadas)

| Stakeholder | Interés | Poder sobre el sistema | Cómo le afecta |
|---|---|---|---|
| **Estudiantes** | Una nota justa que les permita seguir estudiando o trabajar | Casi ninguno; solo apelar | Directamente: la nota decide su acceso a la universidad |
| Estudiantes de centros con peor historial, rurales o de familias con menos estudios | Lo mismo | Aún menor (menos recursos para apelar) | **Grupo más expuesto** según nuestros resultados |
| Familias | Futuro de sus hijos | Bajo | Indirectamente |
| Profesores | Que se respete su criterio profesional | Proponen CAG y ranking | Su juicio es corregido por el algoritmo |
| Centros educativos | Reputación y equidad | Envían los datos | Su historial "pesa" sobre sus estudiantes |
| Ofqual y juntas examinadoras | Mantener estándares y legitimidad | **Diseñan y ejecutan** el sistema | Responsables institucionales |
| Gobierno | Estabilidad del sistema educativo | Encarga el sistema | Responsabilidad política |
| Universidades y empleadores | Notas comparables para seleccionar | Usan las notas | Dependen de su validez |
| Sociedad | Confianza en las instituciones | Indirecto | Pérdida de legitimidad si el sistema falla |

### 2.2 Datos del sistema real

Ofqual usó los CAG, los rankings, el historial de cada centro (varios años) y el rendimiento previo
de los estudiantes (Ofqual, 2020b). Para su análisis de equidad usó un indicador de privación del
barrio (IDACI) de la base de datos nacional de estudiantes (Ofqual, 2020c).

### 2.3 Datos de esta auditoría

| Aspecto | Detalle |
|---|---|
| Fuente | *Student Performance*, UCI Machine Learning Repository (Cortez, 2008; Cortez y Silva, 2008) |
| Licencia | CC BY 4.0 |
| Contenido | 649 estudiantes de Portugués de 2 colegios (GP y MS); 33 variables: notas G1, G2, G3 (0-20) y contexto familiar y social |
| Integridad | Huellas SHA-256 de cada archivo en `data/README.md`; pruebas automáticas que verifican los datos |
| Exclusiones | 15 estudiantes con G3 = 0 (probable abandono). **14 de ellos son de MS**, así que la exclusión no es neutral; su efecto se analiza en la sección 3 |

Hallazgos del análisis exploratorio relevantes para la auditoría (`docs/eda.md`):

- El colegio MS tiene un 69,9 % de aprobados frente al 92,4 % de GP.
- MS concentra un 53 % de estudiantes rurales (GP: 18 %) y un 59,7 % con padres sin secundaria
  (GP: 37,1 %). **El colegio funciona como *proxy*** (variable sustituta) del nivel socioeconómico.

---

## 3. Sesgos y análisis de fairness

### 3.1 Fuentes de sesgo identificadas

| Sesgo | Mecanismo | En el sistema |
|---|---|---|
| **Sesgo histórico** | El pasado del centro limita el futuro del estudiante | Nadie puede superar la nota máxima histórica de su centro |
| **Sesgo por proxy** | Una variable "neutral" arrastra desigualdades | El historial del colegio refleja su composición socioeconómica |
| **Sesgo de agregación** | Se trata a un grupo como si todos fueran iguales | La nota depende del puesto en la clase, no del rendimiento propio |
| **Sesgo de medición** | El dato de entrada no mide bien lo que se quiere | El CAG es optimista, y no por igual en todos los centros (Ofqual, 2020b) |
| **Sesgo por tamaño** | La regla de clases pequeñas da más peso al CAG optimista | Favorece a centros con grupos pequeños; en A level, el 18,5 % de los estudiantes estaba en centros con n ≤ 15 frente al 0,8 % en GCSE fase 1 (Ofqual, 2020a, tabla 8.3) |

### 3.2 Definición de fairness usada

Usamos **igualdad de oportunidades** (*equal opportunity*; Hardt et al., 2016): entre quienes
merecían aprobar, la probabilidad de ser suspendido debería ser la misma en todos los grupos.
La medimos con la **tasa de suspensos injustos**. Es el error más grave para el estudiante y es
medible porque, en la simulación, conocemos la nota real.

Complementamos con: sesgo medio (nota asignada − real), error medio absoluto, tasa de rebajados
respecto al profesor y tasa de aprobados injustos.

### 3.3 Resultados

Escenario base, media de 30 simulaciones (`docs/results.md`):

| Grupo | A: Ofqual | B: Mezcla | C: Profesor | D: Apelación igual | D: Apelación desigual |
|---|---|---|---|---|---|
| Colegio GP | 3,7 % | 2,8 % | 3,5 % | 2,7 % | 3,2 % |
| Colegio **MS** | **11,1 %** | 7,5 % | 7,7 % | 9,4 % | 10,2 % |
| Zona urbana | 5,2 % | 3,9 % | 4,3 % | 4,2 % | 4,6 % |
| Zona **rural** | **7,5 %** | 4,8 % | 5,7 % | 6,0 % | 6,6 % |
| Padres con secundaria o más | 3,7 % | 2,6 % | 3,0 % | 3,0 % | 3,1 % |
| Padres **sin secundaria** | **8,6 %** | 6,2 % | 6,9 % | 6,9 % | 7,9 % |

*Tasa de suspensos injustos: % de quienes aprobaban según G3 a los que la política suspende.*

![Suspensos injustos por grupo](../reports/figures/05_unfair_fail_by_group.png)

**Hallazgos:**

1. **El daño se concentra en MS:** 11,1 % frente a 3,7 %, unas 3 veces más.
2. **El daño añadido por el algoritmo recae casi entero en MS.** Restando la referencia sin
   algoritmo (C), A añade +3,4 puntos porcentuales (pp) de suspensos injustos en MS y solo +0,2 pp
   en GP. Parte de la brecha existe sin algoritmo, porque MS tiene más estudiantes cerca del
   aprobado.
3. **El efecto proxy se confirma:** sin usar nunca la zona ni la educación de los padres, el
   algoritmo perjudica más a estudiantes rurales y de familias con menos estudios.
4. **La media no detecta el problema:** el sesgo medio con A es +0,14 puntos en GP y +0,16 en MS.
   Una auditoría basada solo en promedios concluiría que el sistema es justo.

### 3.4 Comparación con el análisis oficial

Ofqual comparó, por nivel socioeconómico, el porcentaje de estudiantes en cada nota con el CAG y
con la nota final, y concluyó que no había evidencia de que el proceso introdujera sesgo (Ofqual,
2020b). Sus propias tablas muestran, sin embargo, que **en las notas bajas la rebaja fue mayor para
los estudiantes de nivel socioeconómico bajo**: −10,42 pp frente a −8,34 pp en "C o superior" y
−4,77 pp frente a −3,38 pp en "D o superior" (Ofqual, 2020c, tablas Q.4 y Q.5). Es el mismo patrón
de nuestra simulación: el daño aparece cerca del umbral de aprobado.

El propio anexo reconoce que *"it is difficult to draw firm conclusions"* (es difícil sacar
conclusiones firmes), entre otras razones porque los centros fueron más o menos generosos y porque
los profesores tienden a sobreestimar más a los estudiantes desfavorecidos (Ofqual, 2020c). Ofqual
no podía medir suspensos injustos porque no había examen. Nuestra simulación sí puede hacerlo, a
cambio de no ser el sistema real.

### 3.5 Solidez de los resultados (análisis de sensibilidad)

| Conclusión | ¿Se mantiene? |
|---|---|
| MS sufre más suspensos injustos con A que GP | **Sí**, entre 2,7 y 3,2 veces en todos los escenarios de Portugués |
| Las clases grandes agravan el daño en MS | **Sí** (12,0 % con solo clases grandes frente a 9,8 % con solo pequeñas) |
| Excluir G3 = 0 no infla el resultado | **Sí**: incluirlos **aumenta** el daño en MS (+5,5 pp añadidos). El resultado base es conservador |
| El algoritmo añade daño respecto al profesor | **Depende** del optimismo del profesor: sin optimismo, A reduce los suspensos injustos |
| La brecha por educación de los padres | **Frágil**: se invierte si los profesores sobreestiman más a los desfavorecidos |
| La brecha entre colegios aparece en otras asignaturas | **No** en Matemáticas (9,8 % frente a 10,5 %) |

![Sensibilidad](../reports/figures/06_sensitivity_unfair_fail_school.png)

---

## 4. Privacidad y explicabilidad

### 4.1 Privacidad

**En el sistema real.** El sistema procesaba datos personales de millones de menores (notas,
rankings, centro) para tomar una decisión con efectos significativos sobre su futuro. En el marco
europeo y británico de protección de datos, el artículo 22 del RGPD reconoce el derecho a no ser
objeto de decisiones basadas únicamente en tratamiento automatizado con efectos significativos
(Reglamento (UE) 2016/679). Si el proceso de Ofqual era "únicamente automatizado" es discutible,
porque intervenían los profesores, pero el algoritmo podía anular su juicio sin revisión humana
individual. Es precisamente el tipo de situación que esa norma busca proteger.

**En el dataset usado.** Los datos son anónimos (sin nombres ni identificadores), pero:

- Incluyen **atributos sensibles**: consumo de alcohol, salud, relaciones sentimentales y situación
  familiar. **Nuestro prototipo no los usa** (minimización de datos): solo usa notas, colegio, zona,
  sexo y educación de los padres.
- La combinación de variables como colegio, edad, sexo, zona y tamaño de familia podría permitir
  **reidentificar** a estudiantes en colegios pequeños (cuasi-identificadores). Por eso no publicamos
  resultados a nivel individual con esas variables y la interfaz muestra estudiantes simulados de
  una clase ficticia.

### 4.2 Explicabilidad

| Pregunta | Sistema de Ofqual | Valoración |
|---|---|---|
| ¿Se publicó cómo funcionaba? | Sí, un informe técnico de 319 páginas (Ofqual, 2020a), **el mismo día de los resultados** | Transparencia técnica, pero tardía |
| ¿Podía un estudiante entender *su* nota? | No: dependía del ranking, del historial del centro y de la regla de tamaño | **Explicación individual insuficiente** |
| ¿Era auditable antes de usarse? | El modelo se probó con datos de 2019 (Ofqual, 2020b), pero no hubo revisión pública previa | Rendición de cuentas limitada |

El modelo es **simple y determinista**, pero simplicidad no equivale a explicabilidad para el
afectado. Una explicación útil para un estudiante sería: *"tu profesor te situó en el puesto 12 de
30; en los años anteriores, el estudiante en ese puesto obtuvo un 9; por eso tu nota es 9, aunque
tu profesor propuso un 10"*. Esa explicación revela el problema ético: la nota depende de otros, no
del propio estudiante.

La interfaz de este proyecto (`dashboard/index.html`, pestaña 1) muestra exactamente este proceso
paso a paso para una clase, como ejemplo de **explicabilidad orientada al afectado**.

---

## 5. Supervisión humana, seguridad y responsabilidad

### 5.1 Supervisión humana

En el sistema de Ofqual la supervisión humana existía **antes** del algoritmo (el profesor propone
y ordena) y **después** (apelaciones), pero el algoritmo podía corregir el juicio del profesor sin
que nadie revisara caso a caso. Evaluamos la apelación con la política D:

| | Suspensos injustos con padres con secundaria+ | Suspensos injustos con padres sin secundaria | Brecha |
|---|---|---|---|
| D: todos apelan | 3,0 % | 6,9 % | 4,0 pp |
| D: apelan el 80 % frente al 60 % | — | — | 4,5 pp |
| D: apelan el 80 % frente al 40 % | 3,1 % | 7,9 % | 4,8 pp |
| D: apelan el 80 % frente al 20 % | — | — | 5,1 pp |

**Hallazgos:**

1. **La apelación reduce el daño, pero no lo elimina** (MS: del 11,1 % con A al 9,4 % con D-igual).
2. **Si apelar es más difícil para las familias con menos estudios, la brecha crece de forma
   sostenida** (4,0 → 5,1 pp). La supervisión humana solo protege si es **igual de accesible para
   todos**.
3. **El criterio de apelación tiene un punto ciego.** Solo puede apelar quien pierde 2 puntos o más.
   Un estudiante al que el algoritmo baja de 10 a 9 **cruza la línea del aprobado sin poder
   apelar**. En la interfaz (paso 5, colegio MS) se ve un caso así. La revisión debería activarse
   por el **impacto** (cruzar el aprobado), no solo por la magnitud del cambio.

### 5.2 Seguridad y robustez

En este contexto, seguridad significa que el sistema **no cause daños graves de forma inesperada**
y se comporte de forma estable ante cambios razonables.

- **Precisión aparente frente a daño real.** Ofqual informó de que, con datos de 2019, 51 de 55
  asignaturas de A level tenían más del 90 % de estudiantes dentro de ±1 nota (Ofqual, 2020b).
  Para un estudiante en el umbral, sin embargo, "±1 nota" es la diferencia entre entrar o no a la
  universidad. En nuestra simulación, todas las políticas tienen un error medio parecido (≈ 1,15
  puntos) pero un daño muy distinto por grupo.
- **Dependencia de supuestos.** El análisis de sensibilidad muestra que conclusiones importantes
  cambian con el optimismo del profesor (sección 3.5). Un sistema con efectos así de graves
  necesita una evaluación de robustez **antes** del despliegue, publicada.
- **Discontinuidades.** La regla de clases pequeñas crea tratamientos distintos según el tamaño
  del grupo. Ofqual lo reconoce y eligió aceptar notas más altas en centros pequeños para no
  perjudicar a los grandes (Ofqual, 2020a, §8.4.2). Esa decisión favoreció estructuralmente a los
  centros con grupos pequeños.

### 5.3 Responsabilidad (*accountability*)

La cadena de decisión estaba repartida: el Gobierno encargó el sistema, Ofqual lo diseñó, las juntas
examinadoras lo ejecutaron y los centros aportaron los datos. Cuando la responsabilidad se reparte
así, aparece un **vacío de responsabilidad**: cada actor puede señalar a otro.

Mecanismos de responsabilidad recomendados, todos aplicados en este proyecto a pequeña escala:

| Mecanismo | En este proyecto |
|---|---|
| Diseño documentado **antes** de ver resultados, con registro de cambios | `docs/design.md` |
| Resultados reproducibles por terceros | Semillas fijas, versiones fijadas, integración continua que regenera y compara resultados |
| Pruebas de las propiedades del sistema | 34 pruebas automáticas (p. ej. "una apelación nunca baja la nota") |
| Declaración explícita de límites | Secciones de límites en el diseño, los resultados y este informe |

En el marco europeo actual, el Reglamento de IA clasifica como **de alto riesgo** los sistemas
destinados a evaluar los resultados del aprendizaje (Reglamento (UE) 2024/1689, anexo III, punto 3).
Un sistema como este exigiría hoy, entre otros, gestión de riesgos, calidad de datos, documentación
técnica, transparencia y supervisión humana.

---

## 6. Impacto social y riesgos

### 6.1 Impacto social

- **Individual:** una nota injusta puede costar una plaza universitaria, una beca o un año de vida.
  El daño es concreto, inmediato y difícil de revertir.
- **Grupal:** el daño se concentra en estudiantes de centros con peor historial, que en nuestros
  datos son más rurales y de familias con menos estudios. El sistema **reproduce la desigualdad
  existente** y la convierte en un resultado "objetivo".
- **Ético:** juzga a cada estudiante por el rendimiento de **otros** estudiantes del pasado. Viola
  la idea de que cada persona debe ser evaluada por su propio mérito (equidad individual).
- **Institucional:** la retirada del sistema días después de publicar los resultados (Ofqual,
  2020d) muestra la pérdida de confianza que puede causar un algoritmo mal evaluado.

### 6.2 Matriz de riesgos

| Riesgo | Probabilidad | Impacto | Evidencia |
|---|---|---|---|
| Suspensos injustos concentrados en grupos desfavorecidos | Alta | Muy alto | Sección 3.3: 11,1 % frente a 3,7 % |
| Métricas agregadas que ocultan el daño | Alta | Alto | Sesgo medio casi idéntico por colegio; conclusión oficial de "no sesgo" |
| Apelación inaccesible para quien más la necesita | Media | Alto | Sección 5.1: la brecha crece de 4,0 a 5,1 pp |
| Estudiantes excelentes limitados por el techo histórico de su centro | Media | Alto | Por diseño: nadie supera el máximo histórico |
| Ventaja estructural de centros con grupos pequeños | Alta | Medio | Ofqual (2020a, §8.4); nuestra sensibilidad por tamaño de clase |
| Conclusiones que dependen de supuestos no verificados | Media | Medio | Sección 3.5 |
| Pérdida de confianza pública | Alta | Alto | Retirada del sistema (Ofqual, 2020d) |

---

## 7. Medidas de mitigación y conclusión final

### 7.1 Medidas de mitigación

Ordenadas de mayor a menor prioridad. Cada una se basa en un resultado de esta auditoría.

| # | Medida | Evidencia de que ayuda |
|---|---|---|
| 1 | **La nota del profesor como suelo cerca del aprobado:** el algoritmo no puede suspender a quien el profesor aprueba sin revisión humana individual | Ataca directamente los suspensos injustos; corrige el punto ciego de la apelación (sección 5.1) |
| 2 | **Mezclar algoritmo y profesor** en lugar de sustituir al profesor | B reduce los suspensos injustos en MS de 11,1 % a 7,5 % y tiene la tasa global más baja (4,1 %) |
| 3 | **Apelación gratuita, proactiva y acompañada:** el centro apela de oficio, sin depender de la familia | La brecha baja de 4,8 pp (desigual) a 4,0 pp (igual) |
| 4 | **Medir daño individual por grupo**, no solo promedios, y publicarlo antes del despliegue | Las métricas medias no detectaron el problema (sección 3.3) |
| 5 | **Análisis de sensibilidad público** de los supuestos clave | Varias conclusiones cambian con los supuestos (sección 3.5) |
| 6 | **Explicación individual** de cada nota (puesto, historial, regla aplicada) | Permite detectar errores y ejercer el derecho a impugnar |
| 7 | **Revisión externa independiente** antes del despliegue | Reparte la responsabilidad de forma clara y añade control |

### 7.2 Conclusión: ¿debería desplegarse?

**No en la forma evaluada (política A).** El sistema cumple su objetivo agregado, mantener la
distribución histórica de notas, pero lo hace trasladando el error a estudiantes concretos y
concentrándolo en grupos ya desfavorecidos. Las métricas que usó su diseñador no podían detectarlo.

**Sería defendible solo con condiciones:** la nota del profesor como suelo cerca del aprobado,
revisión humana accesible y de oficio, métricas de daño individual por grupo publicadas antes de su
uso y un análisis de sensibilidad independiente. Con esas condiciones el sistema deja de ser
"un algoritmo que decide la nota" y pasa a ser "una herramienta que ayuda a revisar notas
optimistas", que es un papel mucho más fácil de justificar éticamente.

---

## Limitaciones de esta auditoría

1. **Simulación, no réplica:** datos de Portugal, dos colegios, clases simuladas y mezcla de notas
   individuales en lugar de distribuciones.
2. **La "nota del profesor" es simulada** a partir de G2; los profesores reales pueden tener sesgos
   de género u origen que no modelamos.
3. **G3 no es un examen de 2020**: también tiene error de medida.
4. **Muestra pequeña:** unos 106 estudiantes de MS por simulación; la incertidumbre entre semillas
   es amplia (ver barras en las figuras).
5. **Las probabilidades de apelación son supuestos**, no datos medidos.
6. **Los resultados muestran asociaciones dentro de la simulación**, no causalidad en el mundo real.

---

## Referencias

Cortez, P. (2008). *Student Performance* [Conjunto de datos]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5TG7T

Cortez, P., y Silva, A. (2008). Using data mining to predict secondary school student performance.
En *Proceedings of 5th FUture BUsiness TEChnology Conference (FUBUTEC 2008)* (pp. 5-12).

Hardt, M., Price, E., y Srebro, N. (2016). Equality of opportunity in supervised learning. En
*Advances in Neural Information Processing Systems 29 (NIPS 2016)*.

Ofqual. (2020a). *Awarding GCSE, AS, A level, advanced extension awards and extended project
qualifications in summer 2020: Interim report* (Ofqual/20/6656/1).
https://www.gov.uk/government/publications/awarding-gcse-as-a-levels-in-summer-2020-interim-report

Ofqual. (2020b). *Executive summary. Awarding GCSE, AS, A level, advanced extension awards and
extended project qualifications in summer 2020: Interim report* (Ofqual/20/6656/2).

Ofqual. (2020c). *Annex Q: Differences between CAGs and final grades by socio-economic group*
(Ofqual/20/6656/3).

Ofqual. (2020d). *Awarding qualifications in summer 2020*.
https://www.gov.uk/government/publications/awarding-qualifications-in-summer-2020

Reglamento (UE) 2016/679 del Parlamento Europeo y del Consejo, de 27 de abril de 2016, relativo a
la protección de las personas físicas en lo que respecta al tratamiento de datos personales
(Reglamento General de Protección de Datos).

Reglamento (UE) 2024/1689 del Parlamento Europeo y del Consejo, de 13 de junio de 2024, por el que
se establecen normas armonizadas en materia de inteligencia artificial (Reglamento de Inteligencia
Artificial).
