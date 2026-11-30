"""Tests de las métricas con ejemplos pequeños calculados a mano."""

import math

import pandas as pd
import pytest

from ofqual_audit.metrics import grade_metrics, group_gaps, metrics_by_group


def test_grade_metrics_on_hand_made_example():
    true = pd.Series([12, 8, 15, 10])
    assigned = pd.Series([9, 11, 15, 10])
    teacher = pd.Series([13, 11, 15, 12])
    metrics = grade_metrics(true, assigned, teacher)

    assert metrics["n"] == 4
    assert metrics["mae"] == pytest.approx((3 + 3 + 0 + 0) / 4)
    assert metrics["bias"] == pytest.approx((-3 + 3 + 0 + 0) / 4)
    assert metrics["downgrade_rate"] == pytest.approx(2 / 4)  # Alumnos 1 y 4.
    assert metrics["unfair_fail_rate"] == pytest.approx(1 / 3)  # 3 aprobaban; 1 suspendido.
    assert metrics["unfair_pass_rate"] == pytest.approx(1 / 1)  # 1 suspendía; aprobado.


def test_unfair_pass_rate_is_nan_when_nobody_failed():
    series = pd.Series([12, 14])
    metrics = grade_metrics(series, series, series)
    assert math.isnan(metrics["unfair_pass_rate"])


def test_metrics_by_group_and_gaps():
    cohort = pd.DataFrame(
        {
            "G3": [12, 12, 12, 12],
            "teacher_grade": [12, 12, 12, 12],
            "school": ["GP", "GP", "MS", "MS"],
            "address": ["U", "U", "R", "R"],
            "sex": ["F", "M", "F", "M"],
            "parent_education": ["high", "high", "low", "low"],
            "class_size_group": ["large"] * 4,
        }
    )
    grades = pd.DataFrame({"A": [12, 12, 10, 10]})
    table = metrics_by_group(cohort, grades)

    school_bias = table[table["variable"] == "school"].set_index("group")["bias"]
    assert school_bias["GP"] == 0
    assert school_bias["MS"] == -2

    gaps = group_gaps(table).set_index("variable")
    assert gaps.loc["school", "bias"] == 2
    assert gaps.loc["sex", "bias"] == 0
