"""Exporta los datos que usa la interfaz interactiva (dashboard/index.html).

La interfaz NO recalcula nada: muestra resultados calculados aquí con el mismo código
probado del paquete `ofqual_audit`. Así lo que se ve en la presentación coincide
exactamente con el informe.

Genera `dashboard/data.js` (un archivo JavaScript en lugar de JSON para que la página
funcione abriéndola con doble clic, sin servidor web).

Uso (desde la raíz del proyecto, en PowerShell; tarda unos 2 minutos):
    $env:PYTHONPATH = "src"
    .\\.venv\\Scripts\\python.exe scripts\\export_dashboard_data.py
"""

import json
import sys
from itertools import product

import numpy as np
import pandas as pd

from ofqual_audit.data import PASSING_GRADE, PROJECT_ROOT, load_students
from ofqual_audit.experiment import BASE_SEED, N_SEEDS, run_seeds
from ofqual_audit.metrics import METRIC_NAMES
from ofqual_audit.policies import run_policies, statistical_grades, teacher_weight
from ofqual_audit.simulation import SimulationConfig, build_cohort

OUTPUT = PROJECT_ROOT / "dashboard" / "data.js"

OPTIMISM_OPTIONS = [0.0, 1.0, 2.0]
CLASS_SIZE_OPTIONS = {"small": (5, 10, 15), "mixed": (5, 10, 15, 20, 30), "large": (20, 30)}
APPEAL_LOW_OPTIONS = [0.2, 0.4, 0.6, 0.8]
APPEAL_HIGH = 0.8


def scenario_key(optimism: float, class_sizes: str, appeal_low: float) -> str:
    return f"opt{optimism:g}|{class_sizes}|app{appeal_low:g}"


def build_scenarios(students: pd.DataFrame) -> dict:
    """Media de las métricas (30 semillas) para cada combinación de supuestos."""
    scenarios = {}
    combos = list(product(OPTIMISM_OPTIONS, CLASS_SIZE_OPTIONS, APPEAL_LOW_OPTIONS))
    for i, (optimism, sizes_name, appeal_low) in enumerate(combos, start=1):
        print(f"  escenario {i}/{len(combos)}: optimismo={optimism}, clases={sizes_name}, "
              f"apelación baja={appeal_low}")
        config = SimulationConfig(teacher_optimism=optimism,
                                  class_sizes=CLASS_SIZE_OPTIONS[sizes_name])
        by_seed = run_seeds(students, config,
                            unequal_appeal_probability={"high": APPEAL_HIGH, "low": appeal_low})
        means = by_seed.groupby(["policy", "variable", "group"])[METRIC_NAMES].mean()
        table = {}
        for (policy, variable, group), row in means.iterrows():
            table.setdefault(policy, {}).setdefault(variable, {})[group] = {
                metric: round(float(row[metric]), 4) for metric in METRIC_NAMES
            }
        scenarios[scenario_key(optimism, sizes_name, appeal_low)] = table
    return scenarios


def pick_example_class(cohort: pd.DataFrame, grades: pd.DataFrame, school: str) -> str:
    """Elige una clase grande del colegio, preferiblemente con algún suspenso injusto."""
    candidates = cohort[(cohort["school"] == school) & (cohort["class_size"] > 15)]
    best, best_score = None, -1
    for class_id, members in candidates.groupby("class_id"):
        unfair = ((members["G3"] >= PASSING_GRADE)
                  & (grades.loc[members.index, "A_ofqual"] < PASSING_GRADE)).sum()
        downgraded = (grades.loc[members.index, "A_ofqual"] < members["teacher_grade"]).sum()
        score = 100 * unfair + downgraded
        if score > best_score:
            best, best_score = class_id, score
    return best


def build_classroom_examples(students: pd.DataFrame) -> dict:
    """Una clase de cada colegio, alumno por alumno, para la animación paso a paso.

    Usa la primera semilla (desde BASE_SEED) en la que ambos colegios tienen alguna
    clase grande (> 15), donde el algoritmo se aplica sin mezclar con el profesor.
    """
    for seed in range(BASE_SEED, BASE_SEED + 100):
        historical, cohort = build_cohort(students, SimulationConfig(seed=seed))
        large = cohort[cohort["class_size"] > 15]
        if set(large["school"]) == {"GP", "MS"}:
            break
    else:
        raise RuntimeError("Ninguna semilla produjo clases grandes en ambos colegios")

    grades = run_policies(cohort, historical, seed)
    # Mismo generador que usa run_policies para el ranking -> mismas notas estadísticas.
    statistical = statistical_grades(cohort, historical, np.random.default_rng([seed, 1]))

    examples = {"seed": seed}
    for school in ("GP", "MS"):
        class_id = pick_example_class(cohort, grades, school)
        # Orden del ranking: nota del profesor y, en empates, la nota estadística
        # (que ya refleja el desempate aleatorio del algoritmo).
        members = (
            cohort[cohort["class_id"] == class_id]
            .assign(statistical=statistical)
            .sort_values(["teacher_grade", "statistical"], ascending=False)
        )
        history = historical.loc[historical["school"] == school, "G3"]
        examples[school] = {
            "class_id": class_id,
            "class_size": int(len(members)),
            "teacher_weight": teacher_weight(len(members)),
            "history_counts": [int((history == g).sum()) for g in range(21)],
            "history_max": int(history.max()),
            "students": [
                {
                    "rank": rank,
                    "teacher": int(row["teacher_grade"]),
                    "statistical": int(statistical.loc[idx]),
                    "assigned": int(grades.loc[idx, "A_ofqual"]),
                    "real": int(row["G3"]),
                    "rural": row["address"] == "R",
                    "low_parent_education": row["parent_education"] == "low",
                }
                for rank, (idx, row) in enumerate(members.iterrows(), start=1)
            ],
        }
    return examples


def main() -> None:
    students = load_students("portuguese")
    print("Generando ejemplos de clase...")
    examples = build_classroom_examples(students)
    if "--skip-scenarios" in sys.argv and OUTPUT.exists():
        # Atajo para desarrollo: reutiliza los escenarios ya exportados.
        previous = OUTPUT.read_text(encoding="utf-8")
        scenarios = json.loads(previous[previous.index("=") + 1:].strip().rstrip(";"))["scenarios"]
    else:
        print("Generando escenarios (unos 2 minutos)...")
        scenarios = build_scenarios(students)

    data = {
        "meta": {
            "dataset": "Student Performance (UCI), asignatura de Portugués",
            "n_seeds": N_SEEDS,
            "passing_grade": PASSING_GRADE,
            "appeal_high": APPEAL_HIGH,
            "default_scenario": scenario_key(1.0, "mixed", 0.4),
        },
        "options": {
            "optimism": OPTIMISM_OPTIONS,
            "class_sizes": list(CLASS_SIZE_OPTIONS),
            "appeal_low": APPEAL_LOW_OPTIONS,
        },
        "classrooms": examples,
        "scenarios": scenarios,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    OUTPUT.write_text(
        "// Archivo generado por scripts/export_dashboard_data.py. No editar a mano.\n"
        f"window.DASHBOARD_DATA = {payload};\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Datos exportados a {OUTPUT} ({OUTPUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
