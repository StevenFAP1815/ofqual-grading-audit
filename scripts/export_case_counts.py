"""Conteos absolutos de casos por política y grupo, acumulados en las 30 repeticiones.

El artículo presenta cada porcentaje con su conteo absoluto entre paréntesis. Las tasas de
reports/tables/metrics_summary.csv son medias de las tasas de cada repetición; aquí se
cuentan los casos (numerador y denominador) sumados en las 30 repeticiones, con el mismo
código de simulación y políticas que el experimento principal.

Uso (desde la raíz del proyecto, en PowerShell):
    $env:PYTHONPATH = "src"
    .\\.venv\\Scripts\\python.exe scripts\\export_case_counts.py

Salida:
    - reports/tables/case_counts.csv
"""

from dataclasses import replace

import pandas as pd

from ofqual_audit.data import PASSING_GRADE, PROJECT_ROOT, load_students
from ofqual_audit.experiment import BASE_SEED, N_SEEDS
from ofqual_audit.metrics import GROUP_COLUMNS
from ofqual_audit.policies import run_policies
from ofqual_audit.simulation import SimulationConfig, build_cohort

OUTPUT = PROJECT_ROOT / "reports" / "tables" / "case_counts.csv"


def count_cases(true: pd.Series, assigned: pd.Series, teacher: pd.Series) -> dict:
    """Numeradores y denominadores de las tasas de docs/design.md (sección 4)."""
    true_pass = true >= PASSING_GRADE
    assigned_pass = assigned >= PASSING_GRADE
    return {
        "n": len(true),
        "downgraded": int((assigned < teacher).sum()),
        "true_pass": int(true_pass.sum()),
        "unfair_fail": int((true_pass & ~assigned_pass).sum()),
        "true_fail": int((~true_pass).sum()),
        "unfair_pass": int((~true_pass & assigned_pass).sum()),
    }


def main() -> None:
    students = load_students("portuguese")
    rows = []
    for seed in range(BASE_SEED, BASE_SEED + N_SEEDS):
        historical, cohort = build_cohort(students, replace(SimulationConfig(), seed=seed))
        grades = run_policies(cohort, historical, seed)
        for policy in grades.columns:
            assigned = grades[policy]
            rows.append({"policy": policy, "variable": "all", "group": "all",
                         **count_cases(cohort["G3"], assigned, cohort["teacher_grade"])})
            for column in GROUP_COLUMNS:
                for value, members in cohort.groupby(column, sort=True):
                    rows.append({"policy": policy, "variable": column, "group": value,
                                 **count_cases(members["G3"], assigned.loc[members.index],
                                               members["teacher_grade"])})
    counts = (pd.DataFrame(rows)
              .groupby(["policy", "variable", "group"], sort=False).sum().reset_index())
    # lineterminator="\n": mismo archivo en Windows y Linux.
    counts.to_csv(OUTPUT, index=False, lineterminator="\n")
    print(counts.to_string(index=False))
    print(f"\nConteos en {OUTPUT}")


if __name__ == "__main__":
    main()
