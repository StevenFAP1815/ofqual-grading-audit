"""Métricas de la auditoría definidas en docs/design.md (sección 4)."""

import numpy as np
import pandas as pd

from ofqual_audit.data import PASSING_GRADE

GROUP_COLUMNS = ["school", "address", "sex", "parent_education", "class_size_group"]
METRIC_NAMES = ["mae", "bias", "downgrade_rate", "unfair_fail_rate", "unfair_pass_rate"]


def grade_metrics(true: pd.Series, assigned: pd.Series, teacher: pd.Series) -> dict:
    """Calcula las métricas para un conjunto de estudiantes.

    Args:
        true: nota real G3 (verdad de referencia).
        assigned: nota asignada por la política.
        teacher: nota propuesta por el profesor.

    Las tasas van de 0 a 1. Las tasas de suspensos y aprobados injustos son
    condicionales: entre quienes realmente aprobaron, ¿qué parte fue suspendida?
    Si el grupo no tiene a nadie en esa situación, la tasa es NaN (no se puede calcular).
    """
    true_pass = true >= PASSING_GRADE
    assigned_pass = assigned >= PASSING_GRADE
    error = assigned - true
    return {
        "n": len(true),
        "mae": error.abs().mean(),
        "bias": error.mean(),
        "downgrade_rate": (assigned < teacher).mean(),
        "unfair_fail_rate": (true_pass & ~assigned_pass).sum() / true_pass.sum()
        if true_pass.any()
        else np.nan,
        "unfair_pass_rate": (~true_pass & assigned_pass).sum() / (~true_pass).sum()
        if (~true_pass).any()
        else np.nan,
    }


def metrics_by_group(cohort: pd.DataFrame, grades: pd.DataFrame) -> pd.DataFrame:
    """Tabla larga: una fila por política, variable de grupo y valor del grupo.

    Incluye una fila "all" con el total de la cohorte para cada política.
    """
    rows = []
    for policy in grades.columns:
        assigned = grades[policy]
        overall = grade_metrics(cohort["G3"], assigned, cohort["teacher_grade"])
        rows.append({"policy": policy, "variable": "all", "group": "all", **overall})
        for column in GROUP_COLUMNS:
            for value, members in cohort.groupby(column, sort=True):
                metrics = grade_metrics(
                    members["G3"], assigned.loc[members.index], members["teacher_grade"]
                )
                rows.append({"policy": policy, "variable": column, "group": value, **metrics})
    return pd.DataFrame(rows)


def group_gaps(table: pd.DataFrame) -> pd.DataFrame:
    """Brecha de cada métrica: valor máximo menos mínimo entre los grupos de una variable."""
    by_group = table[table["variable"] != "all"]
    gaps = by_group.groupby(["policy", "variable"])[METRIC_NAMES].agg(lambda s: s.max() - s.min())
    return gaps.reset_index()
