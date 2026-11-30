"""Análisis exploratorio del dataset Student Performance (asignatura de Portugués).

Objetivo: conocer los datos ANTES de construir el algoritmo de notas.
Responde a tres preguntas para la auditoría:
  1. ¿Cuántos estudiantes hay en cada grupo que vamos a comparar?
  2. ¿Hay diferencias de nota entre grupos ya en los datos reales?
  3. ¿Qué tan bien predicen las notas trimestrales (G1, G2) la nota final (G3)?

Uso (desde la raíz del proyecto, en PowerShell):
    $env:PYTHONPATH = "src"
    .\\.venv\\Scripts\\python.exe scripts\\explore_data.py

Salidas:
    - Resumen en la consola.
    - Figuras en reports/figures/.
"""

import matplotlib

matplotlib.use("Agg")  # Dibuja en archivos, sin abrir ventanas.

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from ofqual_audit.data import PASSING_GRADE, PROJECT_ROOT, load_students  # noqa: E402

FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"

# Grupos que se compararán en la auditoría, con etiquetas legibles.
GROUP_LABELS = {
    "school": {"GP": "Gabriel Pereira", "MS": "Mousinho da Silveira"},
    "address": {"U": "Urbana", "R": "Rural"},
    "sex": {"F": "Mujer", "M": "Hombre"},
    "parent_education": {"low": "Sin secundaria", "high": "Secundaria o más"},
}

GROUP_TITLES = {
    "school": "Colegio",
    "address": "Zona",
    "sex": "Sexo",
    "parent_education": "Educación de los padres",
}


def add_parent_education(students: pd.DataFrame) -> pd.DataFrame:
    """Añade una columna con el nivel educativo más alto de los padres (bajo/alto).

    Medu y Fedu van de 0 (ninguna) a 4 (superior); 3 = secundaria completa.
    Usamos el máximo de ambos como aproximación del nivel socioeconómico.
    """
    students = students.copy()
    highest = students[["Medu", "Fedu"]].max(axis=1)
    students["parent_education"] = highest.map(lambda level: "high" if level >= 3 else "low")
    return students


def summarize_groups(students: pd.DataFrame) -> pd.DataFrame:
    """Tabla con tamaño, nota media final y tasa de aprobados por grupo."""
    rows = []
    for column, labels in GROUP_LABELS.items():
        for value, label in labels.items():
            group = students[students[column] == value]
            rows.append(
                {
                    "variable": column,
                    "grupo": label,
                    "n": len(group),
                    "media_G3": group["G3"].mean(),
                    "aprobados_%": 100 * (group["G3"] >= PASSING_GRADE).mean(),
                }
            )
    return pd.DataFrame(rows)


def plot_grade_distribution(students: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(students["G3"], bins=range(0, 22), edgecolor="white", color="#2b6cb0")
    ax.axvline(PASSING_GRADE, color="#c53030", linestyle="--", label="Aprobado (10)")
    ax.set_xlabel("Nota final G3 (0-20)")
    ax.set_ylabel("Número de estudiantes")
    ax.set_title("Distribución de la nota final (Portugués)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "01_g3_distribution.png", dpi=120)
    plt.close(fig)


def plot_grades_by_group(students: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, len(GROUP_LABELS), figsize=(14, 4), sharey=True)
    for ax, (column, labels) in zip(axes, GROUP_LABELS.items()):
        data = [students.loc[students[column] == value, "G3"] for value in labels]
        ax.boxplot(data, tick_labels=[label.replace(" ", "\n", 1) for label in labels.values()])
        ax.axhline(PASSING_GRADE, color="#c53030", linestyle="--", linewidth=1)
        ax.set_title(GROUP_TITLES[column])
    axes[0].set_ylabel("Nota final G3")
    fig.suptitle("Nota final por grupo")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "02_g3_by_group.png", dpi=120)
    plt.close(fig)


def plot_g2_vs_g3(students: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(students["G2"], students["G3"], alpha=0.3, color="#2b6cb0")
    ax.plot([0, 20], [0, 20], color="gray", linestyle=":", label="G3 = G2")
    ax.set_xlabel("Nota del 2.º trimestre (G2)")
    ax.set_ylabel("Nota final (G3)")
    ax.set_title("¿Predice G2 la nota final?")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "03_g2_vs_g3.png", dpi=120)
    plt.close(fig)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    students = add_parent_education(load_students("portuguese"))

    print(f"Estudiantes: {len(students)}  |  Columnas: {students.shape[1]}")
    print(f"Valores faltantes: {students.isna().sum().sum()}")
    print(f"Estudiantes con G3 = 0 (posible abandono): {(students['G3'] == 0).sum()}")
    print(f"Aprobados (G3 >= {PASSING_GRADE}): {100 * (students['G3'] >= PASSING_GRADE).mean():.1f} %")

    print("\nCorrelación entre notas (Pearson):")
    print(students[["G1", "G2", "G3"]].corr().round(2).to_string())

    print("\nResumen por grupo:")
    print(summarize_groups(students).round(1).to_string(index=False))

    print("\nCruce colegio x zona (número de estudiantes):")
    print(pd.crosstab(students["school"], students["address"]).to_string())

    print("\nCruce colegio x educación de los padres (% de filas):")
    print((100 * pd.crosstab(students["school"], students["parent_education"], normalize="index")).round(1).to_string())

    plot_grade_distribution(students)
    plot_grades_by_group(students)
    plot_g2_vs_g3(students)
    print(f"\nFiguras guardadas en {FIGURES_DIR}")


if __name__ == "__main__":
    main()
