"""Experimento principal: aplica las 4 políticas con 30 semillas y mide el fairness.

Ver docs/design.md para la definición de políticas y métricas.

Uso (desde la raíz del proyecto, en PowerShell):
    $env:PYTHONPATH = "src"
    .\\.venv\\Scripts\\python.exe scripts\\run_experiment.py

Salidas:
    - reports/tables/metrics_by_seed.csv   (todas las métricas, por semilla)
    - reports/tables/metrics_summary.csv   (media, mínimo y máximo entre semillas)
    - reports/figures/04_bias_by_group.png
    - reports/figures/05_unfair_fail_by_group.png
"""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from ofqual_audit.data import PROJECT_ROOT, load_students  # noqa: E402
from ofqual_audit.metrics import METRIC_NAMES, metrics_by_group  # noqa: E402
from ofqual_audit.policies import run_policies  # noqa: E402
from ofqual_audit.simulation import SimulationConfig, build_cohort  # noqa: E402

BASE_SEED = 2020
N_SEEDS = 30
TABLES_DIR = PROJECT_ROOT / "reports" / "tables"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"

POLICY_LABELS = {
    "A_ofqual": "A: Ofqual",
    "B_blend": "B: Mezcla 50/50",
    "C_teacher": "C: Solo profesor",
    "D_appeal_equal": "D: Apelación igual",
    "D_appeal_unequal": "D: Apelación desigual",
}
PLOT_VARIABLES = {
    "school": ("Colegio", {"GP": "GP", "MS": "MS"}),
    "address": ("Zona", {"U": "Urbana", "R": "Rural"}),
    "parent_education": ("Educación padres", {"high": "Secundaria+", "low": "Sin secundaria"}),
    "class_size_group": ("Tamaño de clase", {"small": "≤ 15", "large": "> 15"}),
}


def run_all_seeds(students: pd.DataFrame) -> pd.DataFrame:
    tables = []
    for seed in range(BASE_SEED, BASE_SEED + N_SEEDS):
        historical, cohort = build_cohort(students, SimulationConfig(seed=seed))
        grades = run_policies(cohort, historical, seed)
        tables.append(metrics_by_group(cohort, grades).assign(seed=seed))
    return pd.concat(tables, ignore_index=True)


def summarize(by_seed: pd.DataFrame) -> pd.DataFrame:
    grouped = by_seed.groupby(["policy", "variable", "group"], sort=False)[["n", *METRIC_NAMES]]
    return grouped.agg(["mean", "min", "max"]).reset_index()


def plot_metric(summary: pd.DataFrame, metric: str, title: str, ylabel: str, filename: str,
                as_percent: bool = False) -> None:
    scale = 100 if as_percent else 1
    fig, axes = plt.subplots(1, len(PLOT_VARIABLES), figsize=(16, 4.5), sharey=True)
    width = 0.8 / len(POLICY_LABELS)
    for ax, (variable, (var_title, group_labels)) in zip(axes, PLOT_VARIABLES.items()):
        positions = np.arange(len(group_labels))
        for i, (policy, policy_label) in enumerate(POLICY_LABELS.items()):
            rows = summary[(summary["policy"] == policy) & (summary["variable"] == variable)]
            rows = rows.set_index("group").loc[list(group_labels)]
            mean = rows[(metric, "mean")].to_numpy() * scale
            low = mean - rows[(metric, "min")].to_numpy() * scale
            high = rows[(metric, "max")].to_numpy() * scale - mean
            ax.bar(positions + (i - 2) * width, mean, width, yerr=[low, high], capsize=2,
                   label=policy_label)
        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(positions, list(group_labels.values()))
        ax.set_title(var_title)
    axes[0].set_ylabel(ylabel)
    axes[-1].legend(fontsize=8, loc="best")
    fig.suptitle(f"{title} (media de {N_SEEDS} semillas; barras = mínimo-máximo)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / filename, dpi=120)
    plt.close(fig)


def print_key_results(summary: pd.DataFrame) -> None:
    def mean_of(metric):
        return summary[(metric, "mean")]

    view = pd.DataFrame(
        {
            "policy": summary["policy"].map(POLICY_LABELS),
            "variable": summary["variable"],
            "group": summary["group"],
            "MAE": mean_of("mae").round(2),
            "sesgo": mean_of("bias").round(2),
            "rebajados_%": (100 * mean_of("downgrade_rate")).round(1),
            "susp_injustos_%": (100 * mean_of("unfair_fail_rate")).round(1),
            "aprob_injustos_%": (100 * mean_of("unfair_pass_rate")).round(1),
        }
    )
    for variable in ["all", "school", "address", "parent_education", "class_size_group"]:
        print(f"\n=== {variable} ===")
        print(view[view["variable"] == variable].drop(columns="variable").to_string(index=False))


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    by_seed = run_all_seeds(load_students("portuguese"))
    by_seed.to_csv(TABLES_DIR / "metrics_by_seed.csv", index=False)

    summary = summarize(by_seed)
    flat = summary.copy()
    flat.columns = ["_".join(filter(None, col)) for col in flat.columns]
    flat.to_csv(TABLES_DIR / "metrics_summary.csv", index=False)

    print_key_results(summary)
    plot_metric(summary, "bias", "Sesgo medio: nota asignada − nota real",
                "Puntos (0-20)", "04_bias_by_group.png")
    plot_metric(summary, "unfair_fail_rate", "Suspensos injustos (aprobaban y se les suspende)",
                "% de los que aprobaban", "05_unfair_fail_by_group.png", as_percent=True)
    print(f"\nTablas en {TABLES_DIR}\nFiguras en {FIGURES_DIR}")


if __name__ == "__main__":
    main()
