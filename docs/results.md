# Resultados preliminares del experimento

> **Preliminar.** Solo se ha variado la semilla aleatoria (30 repeticiones). Los análisis
> de sensibilidad de `docs/design.md` (sección 5) están pendientes.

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
| Brecha | 3,9 pp | **4,8 pp** |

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
  experimento no mide. Su efecto se probará en el análisis de sensibilidad.
- Falta el análisis de sensibilidad (optimismo del profesor, tamaños de clase, porcentajes
  de apelación, incluir a los G3 = 0, asignatura de Matemáticas).
- Es una simulación sobre datos de Portugal, no una réplica de Ofqual; ver `docs/design.md`.
