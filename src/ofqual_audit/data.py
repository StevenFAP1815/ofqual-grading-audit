"""Carga del dataset Student Performance (UCI).

Este módulo es el único punto del proyecto que sabe dónde están los datos
y en qué formato vienen. El resto del código llama a `load_students()`
y recibe una tabla limpia, sin preocuparse de rutas ni separadores.
"""

from pathlib import Path

import pandas as pd

# Carpeta raíz del proyecto: dos niveles por encima de este archivo
# (src/ofqual_audit/data.py -> src/ofqual_audit -> src -> raíz).
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

SUBJECT_FILES = {
    "portuguese": "student-por.csv",
    "math": "student-mat.csv",
}

GRADE_COLUMNS = ["G1", "G2", "G3"]
PASSING_GRADE = 10  # En Portugal se aprueba con 10 sobre 20.


def load_students(subject: str = "portuguese") -> pd.DataFrame:
    """Carga los datos de una asignatura y devuelve un DataFrame.

    Args:
        subject: "portuguese" (649 estudiantes) o "math" (395 estudiantes).

    Returns:
        Tabla con una fila por estudiante y las notas G1, G2 y G3 como enteros.

    Raises:
        ValueError: si la asignatura no existe.
        FileNotFoundError: si el archivo de datos no está en data/raw/.
    """
    if subject not in SUBJECT_FILES:
        valid = ", ".join(SUBJECT_FILES)
        raise ValueError(f"Asignatura desconocida: {subject!r}. Opciones: {valid}")

    path = RAW_DATA_DIR / SUBJECT_FILES[subject]
    if not path.exists():
        raise FileNotFoundError(
            f"No se encontró {path}. Consulta data/README.md para descargar los datos."
        )

    students = pd.read_csv(path, sep=";")

    # En el CSV original G1 y G2 vienen entre comillas (como texto);
    # los convertimos a enteros para poder operar con ellos.
    students[GRADE_COLUMNS] = students[GRADE_COLUMNS].astype(int)
    return students
