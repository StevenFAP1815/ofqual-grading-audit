"""Análisis de sensibilidad: ¿se mantienen las conclusiones si cambian los supuestos?

Repite el experimento (30 semillas cada vez) cambiando UN supuesto por escenario
y compara los indicadores clave. Ver docs/design.md, sección 5.

Uso (desde la raíz del proyecto, en PowerShell):
    $env:PYTHONPATH = "src"
    .\\.venv\\Scripts\\python.exe scripts\\run_sensitivity.py

Salidas:
    - reports/tables/sensitivity.csv
    - reports/figures/06_sensitivity_unfair_fail_school.png
"""

from dataclasses import dataclass, field

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from ofqual_audit.data import PROJECT_ROOT, load_students  # noqa: E402
from ofqual_audit.experiment import run_seeds  # noqa: E402
from ofqual_audit.simulation import SimulationConfig  # noqa: E402

TABLES_DIR = PROJECT_ROOT / "reports" / "tables"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"


@dataclass(frozen=True)
class Scenario:
    name: str
    description: str
    config: SimulationConfig = field(default_factory=SimulationConfig)
    subject: str = "portuguese"
    unequal_appeal_probability: dict | None = None


SCENARIOS = [
    Scenario("base", "Supuestos por defecto"),
    Scenario("optimism_0", "Profesor sin optimismo (0)", SimulationConfig(teacher_optimism=0.0)),
    Scenario("optimism_2", "Profesor muy optimista (+2)", SimulationConfig(teacher_optimism=2.0)),
    Scenario(
        "optimism_unequal",
        "Más optimismo con padres sin secundaria (+1,5 / +0,5)",
        SimulationConfig(teacher_optimism=0.5, teacher_optimism_low_parent_education=1.5),
    ),
    Scenario("include_zero_g3", "Incluir estudiantes con G3 = 0",
             SimulationConfig(exclude_zero_g3=False)),
    Scenario("small_classes", "Solo clases pequeñas (5, 10, 15)",
             SimulationConfig(class_sizes=(5, 10, 15))),
    Scenario("large_classes", "Solo clases grandes (20, 30)",
             SimulationConfig(class_sizes=(20, 30))),
    Scenario("appeal_low_0.2", "Apelación desigual extrema (0,8 / 0,2)",
             unequal_appeal_probability={"high": 0.8, "low": 0.2}),
    Scenario("appeal_low_0.6", "Apelación desigual leve (0,8 / 0,6)",
             unequal_appeal_probability={"high": 0.8, "low": 0.6}),
    Scenario("math", "Asignatura de Matemáticas", subject="math"),
]


def pick(by_seed: pd.DataFrame, policy: str, variable: str, group: str, metric: str) -> pd.Series:
    """Valores de una métrica para un grupo, uno por semilla."""
    rows = by_seed[
        (by_seed["policy"] == policy) & (by_seed["variable"] == variable) & (by_seed["group"] == group)
    ]
    return rows.set_index("seed")[metric]


def key_indicators(by_seed: pd.DataFrame) -> dict:
    """Indicadores que resumen las conclusiones de docs/results.md (en %)."""
    fail = "unfair_fail_rate"
    a_ms = pick(by_seed, "A_ofqual", "school", "MS", fail)
    a_gp = pick(by_seed, "A_ofqual", "school", "GP", fail)
    c_ms = pick(by_seed, "C_teacher", "school", "MS", fail)
    c_gp = pick(by_seed, "C_teacher", "school", "GP", fail)
    a_low = pick(by_seed, "A_ofqual", "parent_education", "low", fail)
    a_high = pick(by_seed, "A_ofqual", "parent_education", "high", fail)
    d_eq_gap = (pick(by_seed, "D_appeal_equal", "parent_education", "low", fail)
                - pick(by_seed, "D_appeal_equal", "parent_education", "high", fail))
    d_uneq_gap = (pick(by_seed, "D_appeal_unequal", "parent_education", "low", fail)
                  - pick(by_seed, "D_appeal_unequal", "parent_education", "high", fail))
    # % de semillas en las que el algoritmo añade más daño a MS que a GP.
    excess_ms_larger = ((a_ms - c_ms) > (a_gp - c_gp)).mean()
    return {
        "A_susp_injustos_GP": 100 * a_gp.mean(),
        "A_susp_injustos_MS": 100 * a_ms.mean(),
        "C_susp_injustos_GP": 100 * c_gp.mean(),
        "C_susp_injustos_MS": 100 * c_ms.mean(),
        "daño_añadido_GP_(A-C)": 100 * (a_gp - c_gp).mean(),
        "daño_añadido_MS_(A-C)": 100 * (a_ms - c_ms).mean(),
        "semillas_con_más_daño_en_MS_%": 100 * excess_ms_larger,
        "A_brecha_educ_padres": 100 * (a_low - a_high).mean(),
        "D_igual_brecha_educ_padres": 100 * d_eq_gap.mean(),
        "D_desigual_brecha_educ_padres": 100 * d_uneq_gap.mean(),
        "A_MAE": pick(by_seed, "A_ofqual", "all", "all", "mae").mean(),
        "C_MAE": pick(by_seed, "C_teacher", "all", "all", "mae").mean(),
    }


def plot_sensitivity(table: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))
    y = range(len(table))
    ax.scatter(table["A_susp_injustos_GP"], y, label="A: Ofqual, GP", color="#2b6cb0", marker="o")
    ax.scatter(table["A_susp_injustos_MS"], y, label="A: Ofqual, MS", color="#c53030", marker="o")
    ax.scatter(table["C_susp_injustos_GP"], y, label="C: Profesor, GP", color="#2b6cb0",
               marker="x")
    ax.scatter(table["C_susp_injustos_MS"], y, label="C: Profesor, MS", color="#c53030",
               marker="x")
    ax.set_yticks(list(y), table["descripción"])
    ax.invert_yaxis()
    ax.set_xlabel("Suspensos injustos (% de los que aprobaban), media de 30 semillas")
    ax.set_title("Sensibilidad: suspensos injustos por colegio en cada escenario")
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "06_sensitivity_unfair_fail_school.png", dpi=120)
    plt.close(fig)


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    students_by_subject = {s: load_students(s) for s in ("portuguese", "math")}

    rows = []
    for scenario in SCENARIOS:
        print(f"Escenario: {scenario.description} ...")
        by_seed = run_seeds(
            students_by_subject[scenario.subject],
            scenario.config,
            unequal_appeal_probability=scenario.unequal_appeal_probability,
        )
        rows.append({"escenario": scenario.name, "descripción": scenario.description,
                     **key_indicators(by_seed)})

    table = pd.DataFrame(rows)
    # lineterminator="\n": mismo archivo en Windows y Linux (si no, Windows usa "\r\n").
    table.round(2).to_csv(TABLES_DIR / "sensitivity.csv", index=False, lineterminator="\n")
    plot_sensitivity(table)
    with pd.option_context("display.width", 250, "display.max_columns", None):
        print(table.drop(columns="descripción").round(1).to_string(index=False))
    print(f"\nTabla en {TABLES_DIR / 'sensitivity.csv'}")


if __name__ == "__main__":
    main()
