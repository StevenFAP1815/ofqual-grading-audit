# Auditoría ética de un sistema de inteligencia artificial

Proyecto final del curso de ética de la inteligencia artificial.
El objetivo es seleccionar un sistema de IA (real o hipotético) y realizar una
auditoría ética completa que termine con una conclusión sobre si debería desplegarse.

> **Estado:** prototipo, informe e interfaz completos.
> **Sistema auditado:** algoritmo de asignación de notas tipo Ofqual (Reino Unido, 2020),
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
│   ├── results.md         # Resultados, sensibilidad y comparación con Ofqual
│   ├── report.md          # Informe final según la rúbrica
│   └── references.bib     # Referencias (importables en Zotero)
├── reports/
│   ├── figures/           # Gráficos generados por los scripts
│   └── tables/            # Tablas de métricas (CSV)
├── scripts/
│   ├── explore_data.py    # Análisis exploratorio
│   ├── run_experiment.py  # Experimento: 4 políticas x 30 semillas
│   ├── run_sensitivity.py # Análisis de sensibilidad (10 escenarios)
│   └── export_dashboard_data.py # Datos para la interfaz interactiva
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

[`docs/report.md`](docs/report.md): auditoría completa organizada según las 7 secciones de la rúbrica.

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

Steven Cuéllar
