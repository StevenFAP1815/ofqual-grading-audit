# Auditoría ética de un sistema de inteligencia artificial

Proyecto final de la materia *Aspectos Éticos y Sociales de la Inteligencia Artificial*
(docente: Edgar Jaldin), Universidad Católica Boliviana "San Pablo".
El objetivo es seleccionar un sistema de IA (real o hipotético) y realizar una
auditoría ética completa que termine con una conclusión sobre si debería desplegarse.

> **Estado:** prototipo, informe e interfaz completos.
> **Sistema auditado:** algoritmo de asignación de notas tipo Ofqual (Inglaterra, 2020),
> simulado sobre el dataset público *Student Performance* (UCI, colegios de Portugal).
> No es una réplica exacta del sistema británico: es una simulación de su mecanismo.

## Alcance de la auditoría

La auditoría cubre los criterios de la rúbrica de evaluación (100 puntos):

| Criterio | Puntos |
|---|---|
| Descripción del sistema y objetivo | 10 |
| Stakeholders y datos utilizados | 10 |
| Sesgos y análisis de fairness | 15 |
| Privacidad y explicabilidad | 15 |
| Supervisión humana, seguridad y responsabilidad | 20 |
| Impacto social y riesgos | 15 |
| Medidas de mitigación y conclusión final | 15 |

## Por dónde empezar

- **Para leer la auditoría:** el artículo científico en [`docs/article.md`](docs/article.md) (o su
  versión en Word, `docs/Ética de la inteligencia artificial.docx`), o el informe completo en
  [`docs/report.md`](docs/report.md) (en Word, `docs/ofqual_audit_report.docx`).
- **Para verla funcionar:** abre `dashboard/index.html` con doble clic, o entra al
  [sitio público](https://stevenfap1815.github.io/ofqual-audit-site/).
- **Para reproducir los resultados:** sigue en orden las secciones [Instalación](#instalación-windows-powershell),
  [Ejecutar los tests](#ejecutar-los-tests) y [Experimento](#experimento).

## Estructura del repositorio

```
proyecto-etica-ia/
├── dashboard/             # Interfaz interactiva (abrir index.html)
├── data/
│   ├── README.md          # Origen, licencia y hashes de los datos
│   └── raw/               # Datos originales (no se modifican nunca)
├── docs/
│   ├── eda.md             # Hallazgos del análisis exploratorio
│   ├── design.md          # Diseño de las 4 políticas y las métricas
│   ├── decisions.md       # Registro de decisiones clave (por qué se hizo así)
│   ├── results.md         # Resultados, sensibilidad y comparación con Ofqual
│   ├── report.md          # Informe final según la rúbrica
│   ├── article.md         # Artículo científico (versión de revista del informe)
│   ├── template/          # Plantilla de Word del artículo
│   └── references.bib     # Referencias (importables en Zotero)
├── reports/
│   ├── figures/           # Gráficos generados por los scripts
│   └── tables/            # Tablas de métricas (CSV)
├── scripts/
│   ├── explore_data.py    # Análisis exploratorio
│   ├── run_experiment.py  # Experimento: 4 políticas x 30 semillas
│   ├── run_sensitivity.py # Análisis de sensibilidad (10 escenarios)
│   ├── export_dashboard_data.py # Datos para la interfaz interactiva
│   ├── export_report_docx.js    # Informe Markdown -> Word
│   ├── export_report_pdf.ps1    # Informe Word -> PDF
│   ├── export_case_counts.py    # Conteos absolutos de casos para el artículo
│   ├── export_article_docx.py   # Artículo Markdown -> Word sobre la plantilla
│   ├── check_metadata.py        # Comprueba autor, docente, materia y fecha en todos los archivos
│   ├── check_article.py         # Comprueba las reglas de formato del artículo
│   └── build_site.ps1           # Monta el sitio público
├── site/                  # Portada del sitio público
├── src/ofqual_audit/      # Código del prototipo
│   ├── data.py            # Carga del dataset
│   ├── simulation.py      # Historial, nota del profesor y clases simuladas
│   ├── policies.py        # Políticas A, B, C y D
│   ├── experiment.py      # Repetición con varias semillas
│   └── metrics.py         # Métricas de precisión y fairness
├── tests/                 # Tests automáticos (pytest)
├── .github/workflows/     # Integración continua (tests en cada push)
├── pytest.ini             # Configuración de pytest
├── requirements.txt       # Dependencias con versiones fijas
├── README.md              # Este archivo
└── .gitignore             # Archivos que Git no debe guardar
```

## Instalación (Windows, PowerShell)

Requiere Python 3.13.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Ejecutar los tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Análisis exploratorio

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe scripts\explore_data.py
```

Hallazgos en [`docs/eda.md`](docs/eda.md). Diseño del experimento en [`docs/design.md`](docs/design.md).

## Experimento

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe scripts\run_experiment.py
.\.venv\Scripts\python.exe scripts\run_sensitivity.py   # unos 30 segundos
```

Resultados, sensibilidad y comparación con el informe oficial de Ofqual en
[`docs/results.md`](docs/results.md).

## Informe final

[`docs/report.md`](docs/report.md): auditoría completa organizada según las 7 secciones de la rúbrica,
con **formato APA 7.ª edición** (trabajo de estudiante). El Markdown es la fuente; el generador aplica
en Word la portada, los niveles de título, las tablas y figuras con su número y título, el doble
espacio y la sangría francesa de las referencias. Si hace falta marcar un dato pendiente, se escribe
`==texto==` y aparece resaltado en amarillo en Word (la versión entregada no tiene ninguno).
El informe se entrega en Word (`docs/ofqual_audit_report.docx`). Si se necesita en PDF, se exporta
desde el Word con Microsoft Word: si cambia el Word, hay que volver a exportarlo para que ambos coincidan.

```powershell
node scripts/export_report_docx.js          # Markdown -> Word (requiere Node.js y el paquete npm "docx")
powershell -File scripts/export_report_pdf.ps1   # Word -> PDF, opcional (requiere Microsoft Word)
```

Los datos de la portada (autor, docente, materia, afiliación y fecha) se escriben **solo** en el
encabezado de `docs/report.md`. Si cambian, hay que regenerar el Word, actualizar a mano el
README, la portada del sitio y la presentación, y comprobarlo con:

```powershell
.\.venv\Scripts\python.exe scripts\check_metadata.py
```

La integración continua ejecuta esta misma comprobación en cada push.

## Artículo científico

[`docs/article.md`](docs/article.md) es la versión del trabajo en formato de artículo de revista:
título en español, inglés y portugués, resúmenes de 200 palabras como máximo, Introducción,
Metodología, Resultados y discusión, Conclusiones, referencias APA 7 y declaraciones finales. Cada
porcentaje de la simulación va acompañado de su conteo absoluto, calculado con
`scripts/export_case_counts.py` (casos acumulados en las 30 repeticiones; por eso algunas cifras
difieren en una décima de las medias del informe).

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe scripts\export_case_counts.py   # reports/tables/case_counts.csv
.\.venv\Scripts\python.exe scripts\check_article.py        # reglas de formato y citas
.\.venv\Scripts\python.exe scripts\export_article_docx.py  # docs/Ética de la inteligencia artificial.docx
```

El Word se genera sobre la plantilla de `docs/template/`, con sus estilos, y solo usa la biblioteca
estándar de Python.

## Sitio público

🔗 **https://stevenfap1815.github.io/ofqual-audit-site/** (portada, interfaz e informe).

Este repositorio es privado y GitHub Pages gratuito solo funciona con repositorios públicos, así
que el sitio se publica desde un repositorio público aparte
([ofqual-audit-site](https://github.com/StevenFAP1815/ofqual-audit-site)) que solo contiene los
archivos publicados. Para actualizarlo:

```powershell
powershell -File scripts/build_site.ps1      # monta _site/ (portada + dashboard + informe)
cd _site; git add -A; git commit -m "Actualizar sitio"; git push
```

## Interfaz interactiva (para la presentación)

Abre `dashboard/index.html` con doble clic: funciona sin internet y sin instalar nada.

- **Una clase paso a paso:** animación de cómo el algoritmo asigna las notas en una clase de cada colegio.
- **Explorador de escenarios:** cambia los supuestos (optimismo del profesor, tamaño de clases,
  acceso a la apelación) y observa cómo cambia el daño por grupo.
- **Conclusiones:** resumen para cerrar la presentación.

Se puede abrir directamente en un paso concreto, por ejemplo
`dashboard/index.html#tab=classroom&school=MS&step=4`.

La interfaz no recalcula nada: muestra los datos de `dashboard/data.js`, generados con el código
probado del proyecto. Para regenerarlos (unos 2 minutos):

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe scripts\export_dashboard_data.py
```

## Licencia

- **Código:** MIT (ver [`LICENSE`](LICENSE)).
- **Datos:** *Student Performance* de Paulo Cortez (UCI), CC BY 4.0,
  [doi:10.24432/C5TG7T](https://doi.org/10.24432/C5TG7T). Ver [`data/README.md`](data/README.md).

## Fuentes y citación

Las referencias se gestionan con [Zotero](https://www.zotero.org/).
Toda afirmación del informe debe apoyarse en una fuente primaria verificable.

## Autor

Steven Cuellar Justiniano

Para la elaboración de este proyecto se utilizó Claude Code como asistente técnico en la programación.
