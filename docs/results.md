# Resultados del experimento

> Resultados del escenario base (30 semillas) más el análisis de sensibilidad
> (10 escenarios × 30 semillas). Ver la sección "Análisis de sensibilidad" al final:
> **algunas conclusiones son sólidas y otras dependen de los supuestos.**

Script: `scripts/run_experiment.py` · Tablas: `reports/tables/` · Figuras: `reports/figures/`.
Cohorte simulada por repetición: unos 317 estudiantes (la otra mitad hace de historial).
Los valores son **medias de 30 semillas**.

## Resultado global

| Política | Error medio (MAE) | Sesgo medio | Rebajados respecto al profesor | Suspensos injustos |
|---|---|---|---|---|
| A: Ofqual | 1,18 | +0,15 | 43,6 % | 5,8 % |
| B: Mezcla 50/50 | 1,15 | +0,59 | 12,2 % | 4,1 % |
| C: Solo profesor | 1,14 | +0,58 | 0,0 % | 4,7 % |
| D: Apelación (igual) | 1,16 | +0,42 | 31,4 % | 4,7 % |
| D: Apelación (desigual) | 1,17 | +0,32 | 35,8 % | 5,2 % |

**Lectura:** en precisión media todas las políticas son casi iguales (MAE ≈ 1,15 puntos).
El algoritmo A **no es más preciso** que el profesor, pero rebaja la nota a 4 de cada 10
estudiantes. Mirar solo la precisión global ocultaría el problema.

## Hallazgo principal: el daño se concentra en ciertos grupos

Suspensos injustos (estudiantes que aprobaban según G3 y la política suspende):

| Grupo | A: Ofqual | C: Solo profesor | Daño atribuible al algoritmo (A − C) |
|---|---|---|---|
| Colegio GP | 3,7 % | 3,5 % | +0,2 pp |
| Colegio **MS** | **11,1 %** | 7,7 % | **+3,4 pp** |
| Zona urbana | 5,2 % | 4,3 % | +0,9 pp |
| Zona **rural** | **7,5 %** | 5,7 % | **+1,8 pp** |
| Padres con secundaria o más | 3,7 % | 3,0 % | +0,7 pp |
| Padres **sin secundaria** | **8,6 %** | 6,9 % | **+1,7 pp** |

*pp = puntos porcentuales.*

![Suspensos injustos por grupo](../reports/figures/05_unfair_fail_by_group.png)

1. **Con el algoritmo de Ofqual, un buen estudiante de MS tiene unas 3 veces más
   probabilidad de ser suspendido injustamente que uno de GP** (11,1 % frente a 3,7 %).
2. **Parte de esa brecha existe sin algoritmo** (C: 7,7 % frente a 3,5 %), porque MS tiene
   más estudiantes cerca del aprobado y cualquier error los hace caer. Por eso la columna
   "A − C" es la más honesta: mide el daño **añadido** por el algoritmo, que recae casi
   entero en MS.
3. **El efecto proxy se confirma:** el algoritmo nunca usa la zona ni la educación de los
   padres, pero estudiantes rurales y de familias con menos estudios salen más perjudicados.

## Hallazgo sobre supervisión humana: apelar no corrige igual a todos

| Grupo | D: apelación igual | D: apelación desigual |
|---|---|---|
| Padres con secundaria o más | 3,0 % | 3,1 % |
| Padres sin secundaria | 6,9 % | **7,9 %** |
| Brecha | 4,0 pp | **4,8 pp** |

Si apelar es más difícil para las familias con menos estudios (supuesto del escenario
"desigual"), la revisión humana **corrige menos a quien más lo necesita** y la brecha crece.
La supervisión humana solo protege si es igual de accesible para todos.

## Observaciones adicionales

- **El sesgo medio por colegio es casi igual** (A: +0,14 GP, +0,16 MS). En esta simulación
  el historial sale de la misma población que la cohorte, así que el algoritmo está
  "calibrado" en promedio. El daño aparece en **individuos concretos** cerca del umbral de
  aprobado, no en la media. Es una lección importante: **una métrica media puede parecer
  justa mientras perjudica a personas concretas.**
- **Los aprobados injustos son altos en todas las políticas** (≈ 45 %) porque el profesor
  simulado es optimista (+1 punto) y hay pocos suspensos reales. Hay que interpretarlo con
  cuidado: la base es pequeña.

## Límites de estos resultados

- **Incertidumbre alta:** las barras de la figura (mínimo-máximo entre semillas) son
  anchas. MS tiene unos 106 estudiantes en la cohorte simulada, y solo unos 76 aprueban.
- **La exclusión de G3 = 0 no es neutral:** 14 de los 15 estudiantes excluidos son de MS.
  Probablemente abandonaron, y el abandono es en sí un dato de desigualdad que este
  experimento no mide. Su efecto se mide en el análisis de sensibilidad (más abajo).
- Es una simulación sobre datos de Portugal, no una réplica de Ofqual; ver `docs/design.md`.

## Análisis de sensibilidad

Script: `scripts/run_sensitivity.py` · Tabla: `reports/tables/sensitivity.csv`.
Cada escenario cambia **un solo supuesto** respecto al base y repite las 30 semillas.

![Sensibilidad](../reports/figures/06_sensitivity_unfair_fail_school.png)

| Escenario | A: susp. injustos GP | A: susp. injustos MS | Daño añadido en MS (A − C) | Brecha educ. padres (A) | Brecha D igual → desigual |
|---|---|---|---|---|---|
| Base | 3,7 % | 11,1 % | +3,4 pp | +4,9 pp | 4,0 → 4,8 pp |
| Profesor sin optimismo | 4,3 % | 12,9 % | **−6,0 pp** | +5,2 pp | 5,0 → 5,1 pp |
| Profesor muy optimista (+2) | 3,3 % | 9,7 % | +8,1 pp | +4,6 pp | 2,3 → 4,3 pp |
| Optimismo desigual (+1,5 / +0,5) | 3,7 % | 11,0 % | +3,9 pp | **−1,2 pp** | −1,2 → −0,6 pp |
| Incluir G3 = 0 | 4,0 % | 12,7 % | +5,5 pp | +5,2 pp | 4,5 → 5,3 pp |
| Solo clases pequeñas | 3,6 % | 9,8 % | +2,1 pp | +4,7 pp | 4,1 → 4,6 pp |
| Solo clases grandes | 3,8 % | 12,0 % | +4,3 pp | +4,8 pp | 4,2 → 5,1 pp |
| Apelación desigual extrema (0,2) | 3,7 % | 11,1 % | +3,4 pp | +4,9 pp | 4,0 → 5,1 pp |
| Apelación desigual leve (0,6) | 3,7 % | 11,1 % | +3,4 pp | +4,9 pp | 4,0 → 4,5 pp |
| **Matemáticas** | 9,8 % | 10,5 % | +3,9 pp | +8,4 pp | 7,7 → 8,7 pp |

### Conclusiones sólidas (se mantienen en todos los escenarios de Portugués)

1. **Con la política A, los estudiantes de MS sufren entre 2,7 y 3,2 veces más suspensos
   injustos que los de GP.**
2. **Las clases grandes agravan el daño en MS** (12,0 % frente a 9,8 % con solo clases
   pequeñas). Confirma que la excepción de clases pequeñas protege, y que el algoritmo
   estadístico puro es lo que más perjudica.
3. **Cuanto menos accesible es la apelación para las familias con menos estudios, mayor es
   la brecha** (4,0 → 4,5 → 4,8 → 5,1 pp). La dirección es constante, aunque el efecto es
   moderado.
4. **Incluir a los estudiantes con G3 = 0 aumenta el daño en MS** (+5,5 pp). Excluirlos,
   como en el escenario base, hace que el resultado principal sea **conservador**
   (subestima el daño).

### Conclusiones que dependen de los supuestos (hay que matizarlas en el informe)

1. **"El algoritmo añade daño respecto al profesor" depende del optimismo del profesor.**
   Si el profesor no sobreestima (optimismo 0), sus errores suspenden a más gente que el
   algoritmo, y A **reduce** los suspensos injustos. El daño añadido solo aparece si los
   profesores son optimistas. **Ofqual (2020) afirma que los CAG fueron, en general,
   optimistas**, lo que apoya el escenario base, pero la conclusión es condicional.
   Además, MS sale peor que GP solo en el 73 % de las semillas del escenario base: el
   resultado tiene incertidumbre real.
2. **La brecha por educación de los padres se invierte** si los profesores sobreestiman
   más a los estudiantes desfavorecidos (algo que la literatura citada por Ofqual sugiere).
   Este resultado es **frágil**: no conviene afirmarlo sin esa salvedad.
3. **En Matemáticas desaparece la diferencia entre colegios** (9,8 % frente a 10,5 %),
   aunque la brecha por educación de los padres es mayor. El efecto "colegio" encontrado
   en Portugués **no se generaliza** a todas las asignaturas.

## Comparación con el informe oficial de Ofqual (Annex Q)

El Annex Q de Ofqual (2020) compara, por nivel socioeconómico (SES), el porcentaje de
estudiantes que alcanzan cada nota con la nota del profesor (CAG) y con la nota final del
algoritmo. Su conclusión (resumen ejecutivo): *"The analyses show no evidence that this
year's process of awarding grades has introduced bias."*

Sus propias tablas muestran, sin embargo, que **en las notas bajas la rebaja fue mayor para
los estudiantes de SES bajo**:

| Umbral (A level) | SES bajo (cambio del CAG a la nota final) | SES alto (cambio del CAG a la nota final) |
|---|---|---|
| A* | −4,20 pp | −5,86 pp |
| C o superior | **−10,42 pp** | −8,34 pp |
| D o superior | **−4,77 pp** | −3,38 pp |
| E o superior | **−1,69 pp** | −1,00 pp |

*Fuente: Ofqual (2020), Annex Q, tablas Q.1, Q.4, Q.5 y Q.6.*

**Relación con nuestro experimento:**

- **Ofqual midió diferencias agregadas por grupo** y concluyó que no había sesgo. En nuestra
  simulación, el **sesgo medio** por colegio también es casi igual (+0,14 frente a +0,16),
  pero los **suspensos injustos individuales** se triplican en MS. Las métricas agregadas
  pueden no detectar daños que se concentran en personas concretas.
- El patrón de Ofqual (más rebaja en los umbrales bajos para SES bajo) se parece al nuestro:
  **el daño se concentra cerca del aprobado** y en los grupos con más estudiantes cerca de él.
- El propio Annex Q reconoce que *"it is difficult to draw firm conclusions"*, entre otras
  razones porque los centros fueron más o menos generosos con los CAG y porque los
  profesores tienden a sobreestimar más a los estudiantes desfavorecidos, el mismo supuesto
  que en nuestro análisis de sensibilidad invierte la brecha por educación de los padres.
- **Diferencia clave:** Ofqual no tenía la "nota verdadera" (no hubo examen), así que solo
  podía comparar con el CAG. Nuestra simulación sí la tiene (G3) y por eso puede medir
  suspensos injustos. Es una ventaja de la simulación, pero también un límite: G3 no es un
  examen de 2020.
