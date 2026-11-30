# Diseño del experimento: 4 políticas de asignación de notas

Este documento define **qué se va a programar y cómo se va a medir** antes de escribir
el código. Si un resultado no gusta, no se cambia el diseño a escondidas: cualquier
cambio se registra aquí con su motivo (evita el "ajustar hasta que salga lo que quiero").

## 1. Pregunta de la auditoría

> ¿Un algoritmo que asigna notas según el historial del colegio perjudica de forma
> desigual a ciertos grupos de estudiantes, y qué medidas reducen ese daño?

## 2. Cómo funcionó Ofqual (2020) y qué simulamos

| Ofqual real | Nuestra simulación |
|---|---|
| Sin exámenes por la pandemia | La nota real G3 hace de "lo que el alumno habría sacado en el examen" (**verdad de referencia**) |
| El profesor propone una nota (*Centre Assessment Grade*, CAG) | **Nota del profesor** = G2 + optimismo del profesor + ruido, redondeada y limitada a 0-20 |
| El profesor ordena a sus alumnos del mejor al peor (*rank order*) | **Ranking** de cada clase según la nota del profesor |
| Se usa la distribución de notas del colegio en años anteriores | **Historial del colegio**: una parte de los estudiantes de cada colegio (elegida al azar con semilla fija) hace de "años anteriores"; el resto es la "cohorte 2020" |
| Grupos pequeños (≤ 5) usan la nota del profesor; de 5 a 15 se mezclan; > 15 algoritmo puro | Clases simuladas de distintos tamaños dentro de cada colegio, aplicando la misma regla |

## 3. Las 4 políticas

| Política | Nombre | Regla |
|---|---|---|
| **A** | Ofqual 2020 | Algoritmo estadístico: el ranking del profesor se "encaja" en la distribución histórica del colegio. Excepción por tamaño de clase (≤ 5 nota del profesor; 5-15 mezcla lineal; > 15 algoritmo puro) |
| **B** | Mezcla 50/50 | Nota final = 0,5 × resultado del algoritmo de A + 0,5 × nota del profesor, para todas las clases |
| **C** | Solo profesor | Nota final = nota del profesor. Referencia "sin algoritmo". (Tras retirar el algoritmo, el 17-08-2020 el Gobierno y Ofqual anunciaron que cada estudiante recibiría su CAG, salvo que la nota calculada fuera más alta) |
| **D** | Ofqual + apelación | Igual que A, pero si la nota del algoritmo queda **2 o más puntos** por debajo de la del profesor, el estudiante puede apelar y una revisión humana le asigna la nota del profesor |

### Detalle del "encaje" en la distribución histórica (políticas A, B y D)

1. Se ordena a los estudiantes de la clase según la nota del profesor.
2. Se calcula el percentil de cada uno dentro de su clase (0 = el peor, 1 = el mejor).
3. Su nota es el **cuantil de ese percentil en las notas históricas de su colegio**.

Consecuencia esperada: nadie puede superar la nota más alta que haya sacado su colegio
en el pasado, por bueno que sea.

### Apelaciones en la política D (supervisión humana)

- **Escenario D-igual:** todos los estudiantes con derecho a apelar lo hacen.
- **Escenario D-desigual:** apelan el 80 % de los estudiantes con padres con secundaria
  o más, y solo el 40 % de los demás. Representa que apelar cuesta tiempo, información
  y confianza en la institución. Los porcentajes son **supuestos** y se declaran como tales;
  el análisis de robustez prueba otros valores.

## 4. Métricas

Se calculan para la cohorte completa y **por grupo**: colegio, zona, sexo, educación de
los padres y tamaño de clase (pequeña ≤ 15 / grande > 15).

| Métrica | Qué mide | Por qué importa |
|---|---|---|
| **Error absoluto medio (MAE)** frente a G3 | Precisión general | Un sistema justo pero impreciso tampoco sirve |
| **Sesgo medio** (nota asignada − G3) | Si un grupo recibe sistemáticamente más o menos de lo que merece | Es la medida de injusticia más directa |
| **Tasa de rebaja** (nota asignada < nota del profesor) | Lo que vivieron los estudiantes en 2020 | Fue lo que provocó las protestas |
| **Suspensos injustos** (G3 ≥ 10 pero nota asignada < 10) | El daño más grave | Equivale a un falso negativo: perder un curso o una plaza universitaria |
| **Aprobados injustos** (G3 < 10 pero nota asignada ≥ 10) | El error contrario | Muestra el coste de la "inflación" de notas |
| **Brecha entre grupos** | Diferencia de cada métrica entre el grupo más y el menos favorecido | Resume el fairness en un número |

## 5. Reproducibilidad y robustez

- **Semilla aleatoria fija** (`SEED = 2020`) para la división histórico/cohorte, el ruido del
  profesor y las clases.
- El experimento se repite con **30 semillas** distintas y se informa la media y el rango,
  para que las conclusiones no dependan de un sorteo afortunado.
- **Análisis de sensibilidad:** optimismo del profesor (0, +1, +2 puntos), tamaños de clase,
  porcentajes de apelación en D-desigual, incluir o no a los estudiantes con G3 = 0 y repetir
  con la asignatura de Matemáticas.

## 6. Límites declarados

- Es una **simulación del mecanismo** de Ofqual sobre datos de Portugal, no una réplica.
- La "nota del profesor" es **simulada** a partir de G2; los profesores reales tienen sesgos
  que aquí no se modelan (por ejemplo, de género o de origen).
- Solo hay **2 colegios** reales; las clases son simuladas.
- G3 se trata como verdad de referencia, pero un examen también tiene error de medida.
- Los resultados muestran **asociaciones dentro de la simulación**; no prueban causalidad
  en el mundo real.

## Registro de cambios del diseño

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-11-30 | Versión inicial | — |
| 2026-11-30 | Corregida la descripción de C: la solución real fue el máximo entre nota del profesor y del algoritmo, no solo la del profesor. Las reglas de las 4 políticas no cambian | Precisión histórica tras revisar la documentación oficial de Ofqual |
| 2026-11-30 | Las sensibilidades de la sección 5 (optimismo, tamaños de clase, apelación, G3 = 0, Matemáticas) quedan **pendientes**; la primera versión solo varía la semilla | Se implementan en un paso posterior |
| 2026-11-30 | Sensibilidades implementadas (`scripts/run_sensitivity.py`). Añadido el escenario **"optimismo desigual"** (+1,5 para estudiantes con padres sin secundaria, +0,5 para el resto), no previsto en la versión inicial | El Annex Q de Ofqual cita investigación según la cual los profesores sobreestiman más a los estudiantes desfavorecidos |
| 2026-11-30 | Precisión sobre la regla de clases pequeñas: el resumen ejecutivo de Ofqual solo confirma que con **menos de 15 estudiantes** (sumando cohorte actual e historial) se dio más peso al CAG. Los umbrales exactos ≤ 5 y la transición lineal de 6 a 15 son una **aproximación nuestra**, pendiente de verificar en el informe completo | Distinguir lo verificado de lo supuesto |
| 2026-11-30 | **Regla verificada** en el informe completo (Ofqual, 2020, sección 8.4, págs. 101-112): n_thresh = 5 y n_small = 15. Si la "media armónica" n_H de la matrícula actual e histórica es < 5 se usa la distribución de los CAG; si es > 15, la predicción estadística; entre ambos, una mezcla lineal con peso del CAG = (15 − n_H) / (15 − 5). Nuestra regla es **idéntica** si se supone que la matrícula histórica de cada clase es igual a la actual (entonces n_H = tamaño de la clase). Diferencia que se mantiene: Ofqual mezcla **distribuciones de notas del centro**; nosotros mezclamos **notas individuales**, una simplificación declarada | Fidelidad al sistema real |
| 2026-11-30 | Corrección de reporte: la brecha por educación de los padres con apelación igual es **4,0 pp**, no 3,9 pp | La cifra anterior se obtuvo restando valores ya redondeados |
| 2026-11-30 | Las figuras se generan **sin título interno** | Formato APA 7: el número y el título de la figura van en el texto, encima de la imagen |
| 2026-11-30 | Corrección histórica: la sustitución de las notas del 17-08-2020 la anunciaron el Gobierno (Department for Education) y Ofqual; se mantuvo la nota calculada solo cuando era más alta que el CAG | Verificación en la fuente oficial (GOV.UK) |
