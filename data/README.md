# Datos

## Origen

| Campo | Valor |
|---|---|
| Dataset | Student Performance |
| Fuente | UCI Machine Learning Repository |
| URL | https://archive.ics.uci.edu/dataset/320/student+performance |
| Descarga directa | https://archive.ics.uci.edu/static/public/320/student+performance.zip |
| DOI | [10.24432/C5TG7T](https://doi.org/10.24432/C5TG7T) |
| Creador | Paulo Cortez (Universidade do Minho) |
| Licencia | CC BY 4.0 (uso libre citando a los autores) |
| Fecha de descarga | 2026-11-30 |
| Cita original | Cortez, P. y Silva, A. (2008). *Using Data Mining to Predict Secondary School Student Performance*. Proceedings of 5th FUture BUsiness TEChnology Conference (FUBUTEC 2008), pp. 5-12. |

## Archivos en `raw/`

Los archivos de `raw/` **no se modifican nunca**. Cualquier limpieza o transformación
se hace con código y se guarda en otra carpeta (por ejemplo `processed/`).

| Archivo | Contenido | Filas | SHA-256 |
|---|---|---|---|
| `student-por.csv` | Asignatura de Portugués | 649 | `A7594A11D7771C0EFE1A740824E0E833DA9C4CAD07C39A9766A874575563FB3F` |
| `student-mat.csv` | Asignatura de Matemáticas | 395 | `E47F9EE225E1EE6E69B7564E6DAC7123E80B8486677FE111F351964CEF5DEC80` |
| `student.txt` | Descripción de las 33 columnas | — | `F8D3E734E237071312790CA667330C66D75E706317F8D5E2125C479D70E962C1` |

SHA-256 del `.zip` original descargado:
`82AE9D66437B9808DF42E8C89D2BB179C46E9CFBCF06F38ABC1D20B3B747E177`

> El hash (huella digital) permite comprobar que los datos no han cambiado.
> Para verificarlo en PowerShell: `Get-FileHash data\raw\student-por.csv -Algorithm SHA256`

## Formato

- Separador: punto y coma (`;`).
- Notas `G1`, `G2` y `G3` en escala de 0 a 20 (en Portugal se aprueba con 10).
- Unos 382 estudiantes aparecen en ambos archivos (no hay identificador único).

## Consideraciones éticas sobre los datos

- Los datos son **anónimos**: no hay nombres ni identificadores directos.
- Aun así incluyen atributos **sensibles** (consumo de alcohol, relaciones sentimentales,
  salud, situación familiar). No se usarán como variables del modelo de notas,
  y su presencia se analiza en la sección de privacidad del informe.
- Solo hay **2 colegios** (`GP` y `MS`), lo que limita el análisis por colegio.
  Es una limitación que se declara en el informe.
