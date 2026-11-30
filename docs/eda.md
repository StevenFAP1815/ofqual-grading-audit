# Análisis exploratorio de datos (EDA)

Dataset: *Student Performance*, asignatura de Portugués (649 estudiantes).
Script: `scripts/explore_data.py` · Figuras: `reports/figures/`.

## Resumen general

| Dato | Valor |
|---|---|
| Estudiantes | 649 |
| Valores faltantes | 0 |
| Estudiantes con G3 = 0 | 15 (probable abandono, no un examen real) |
| Aprobados (G3 ≥ 10) | 84,6 % |

![Distribución de G3](../reports/figures/01_g3_distribution.png)

## Hallazgo 1: las notas trimestrales predicen muy bien la nota final

| | G1 | G2 | G3 |
|---|---|---|---|
| **G1** | 1,00 | 0,86 | 0,83 |
| **G2** | 0,86 | 1,00 | **0,92** |
| **G3** | 0,83 | 0,92 | 1,00 |

La correlación entre G2 y G3 es 0,92. Esto hace razonable usar G2 como base de la
**nota estimada por el profesor** en la simulación: es la información que un docente
tendría antes del examen.

![G2 frente a G3](../reports/figures/03_g2_vs_g3.png)

## Hallazgo 2: ya existen diferencias entre grupos en los datos reales

| Variable | Grupo | n | Media G3 | Aprobados |
|---|---|---|---|---|
| Colegio | Gabriel Pereira (GP) | 423 | 12,6 | 92,4 % |
| Colegio | Mousinho da Silveira (MS) | 226 | 10,7 | **69,9 %** |
| Zona | Urbana | 452 | 12,3 | 87,6 % |
| Zona | Rural | 197 | 11,1 | 77,7 % |
| Sexo | Mujer | 383 | 12,3 | 86,9 % |
| Sexo | Hombre | 266 | 11,4 | 81,2 % |
| Educación de los padres | Sin secundaria | 292 | 11,2 | 80,5 % |
| Educación de los padres | Secundaria o más | 357 | 12,5 | 88,0 % |

![Nota final por grupo](../reports/figures/02_g3_by_group.png)

## Hallazgo 3: el colegio arrastra desventajas sociales

| Colegio | Rural | Urbana | Padres sin secundaria |
|---|---|---|---|
| GP | 78 (18 %) | 345 | 37,1 % |
| MS | 119 (53 %) | 107 | **59,7 %** |

MS concentra más estudiantes rurales y de familias con menos estudios.
Por eso **"colegio" funciona como *proxy*** (variable sustituta) del nivel
socioeconómico: un algoritmo que use el historial del colegio penalizará indirectamente
a estudiantes rurales y de familias con menos estudios, aunque nunca use esas variables.

## Implicaciones para el diseño del experimento

1. **Es el mismo mecanismo que en Ofqual 2020.** Anclar la nota al historial de MS
   bajará la nota de sus mejores estudiantes. Es la hipótesis principal a medir.
2. **Hay que medir el fairness por varios grupos**, no solo por colegio: la injusticia
   puede aparecer por zona o por educación de los padres a través del colegio.
3. **Los 15 estudiantes con G3 = 0 se excluyen** del análisis principal: probablemente
   no hicieron el examen, así que su G3 no es una "nota verdadera". La decisión se
   documenta y se prueba su efecto en el análisis de robustez. **Atención:** 14 de los 15
   son de MS (1 de GP), así que la exclusión afecta casi solo a un colegio.
4. **Limitación:** con solo 2 colegios, el análisis por colegio tiene poca variedad.
   Lo compensamos con varios grupos y con clases simuladas de distintos tamaños.
5. **Los atributos sensibles** (alcohol, salud, relaciones sentimentales) **no se usan**
   en ningún modelo; su existencia en el dataset se discute en la sección de privacidad.
