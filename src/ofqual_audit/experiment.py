"""Ejecución del experimento: repite la simulación con varias semillas.

Lo usan tanto el experimento principal (scripts/run_experiment.py) como el análisis
de sensibilidad (scripts/run_sensitivity.py), así ambos calculan exactamente igual.
"""

from dataclasses import replace

import pandas as pd

from ofqual_audit.metrics import METRIC_NAMES, metrics_by_group
from ofqual_audit.policies import run_policies
from ofqual_audit.simulation import SimulationConfig, build_cohort

BASE_SEED = 2020
N_SEEDS = 30


def run_seeds(
    students: pd.DataFrame,
    config: SimulationConfig = SimulationConfig(),
    n_seeds: int = N_SEEDS,
    unequal_appeal_probability: dict[str, float] | None = None,
) -> pd.DataFrame:
    """Repite simulación, políticas y métricas con `n_seeds` semillas consecutivas.

    La semilla de `config` se sustituye en cada repetición (BASE_SEED, BASE_SEED + 1, ...);
    el resto de parámetros se mantiene.
    """
    tables = []
    for seed in range(BASE_SEED, BASE_SEED + n_seeds):
        historical, cohort = build_cohort(students, replace(config, seed=seed))
        grades = run_policies(cohort, historical, seed, unequal_appeal_probability)
        tables.append(metrics_by_group(cohort, grades).assign(seed=seed))
    return pd.concat(tables, ignore_index=True)


def summarize(by_seed: pd.DataFrame) -> pd.DataFrame:
    """Media, mínimo y máximo de cada métrica entre semillas."""
    grouped = by_seed.groupby(["policy", "variable", "group"], sort=False)[["n", *METRIC_NAMES]]
    return grouped.agg(["mean", "min", "max"]).reset_index()
