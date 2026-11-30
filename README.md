# Auditoría ética de un sistema de inteligencia artificial

Proyecto final del curso de ética de la inteligencia artificial.
El objetivo es seleccionar un sistema de IA (real o hipotético) y realizar una
auditoría ética completa que termine con una conclusión sobre si debería desplegarse.

> **Estado:** prototipo en construcción.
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
├── data/
│   ├── README.md          # Origen, licencia y hashes de los datos
│   └── raw/               # Datos originales (no se modifican nunca)
├── docs/                  # Informe y documentación de la auditoría
├── src/ofqual_audit/      # Código del prototipo
│   └── data.py            # Carga del dataset
├── tests/                 # Tests automáticos (pytest)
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

## Fuentes y citación

Las referencias se gestionan con [Zotero](https://www.zotero.org/).
Toda afirmación del informe debe apoyarse en una fuente primaria verificable.

## Autor

Steven Cuéllar
