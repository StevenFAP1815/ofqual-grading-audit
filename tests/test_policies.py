"""Tests de las propiedades clave de cada política."""

import numpy as np
import pandas as pd
import pytest

from ofqual_audit.data import load_students
from ofqual_audit.policies import (
    APPEAL_THRESHOLD,
    appeal_probabilities,
    policy_a_ofqual,
    policy_b_blend,
    policy_c_teacher,
    policy_d_appeals,
    run_policies,
    statistical_grades,
    teacher_weight,
)
from ofqual_audit.simulation import SimulationConfig, build_cohort


@pytest.fixture(scope="module")
def simulated():
    """Cohorte simulada compartida por todos los tests del módulo (se calcula una vez)."""
    historical, cohort = build_cohort(load_students(), SimulationConfig())
    return historical, cohort


@pytest.mark.parametrize(
    ("size", "expected"), [(1, 1.0), (5, 1.0), (6, 0.9), (10, 0.5), (15, 0.0), (30, 0.0)]
)
def test_teacher_weight_follows_ofqual_rule(size, expected):
    assert teacher_weight(size) == pytest.approx(expected)


def test_statistical_grades_never_exceed_school_history(simulated):
    historical, cohort = simulated
    grades = statistical_grades(cohort, historical, np.random.default_rng(0))
    for school, members in cohort.groupby("school"):
        history = historical.loc[historical["school"] == school, "G3"]
        assert grades.loc[members.index].max() <= history.max()
        assert grades.loc[members.index].min() >= history.min()


def test_statistical_grades_respect_teacher_ranking(simulated):
    """Dentro de una clase, quien tiene mejor nota del profesor nunca recibe menos."""
    historical, cohort = simulated
    grades = statistical_grades(cohort, historical, np.random.default_rng(0))
    for _, members in cohort.groupby("class_id"):
        ordered = members.assign(grade=grades.loc[members.index]).sort_values("teacher_grade")
        by_teacher = ordered.groupby("teacher_grade")["grade"]
        # La peor nota de un nivel del profesor >= la mejor del nivel anterior.
        assert (by_teacher.min().to_numpy()[1:] >= by_teacher.max().to_numpy()[:-1]).all()


def test_policy_a_uses_teacher_grade_in_tiny_classes(simulated):
    historical, cohort = simulated
    grades = policy_a_ofqual(cohort, historical, np.random.default_rng(0))
    tiny = cohort["class_size"] <= 5
    assert tiny.any(), "La simulación debería producir alguna clase de 5 o menos"
    assert (grades[tiny] == cohort.loc[tiny, "teacher_grade"]).all()


def test_policy_a_is_capped_by_history_in_large_classes(simulated):
    historical, cohort = simulated
    grades = policy_a_ofqual(cohort, historical, np.random.default_rng(0))
    large = cohort["class_size"] > 15
    assert large.any(), "La simulación debería producir alguna clase grande"
    for school in cohort.loc[large, "school"].unique():
        in_school = large & (cohort["school"] == school)
        history_max = historical.loc[historical["school"] == school, "G3"].max()
        assert grades[in_school].max() <= history_max


def test_policy_b_is_between_a_and_teacher(simulated):
    historical, cohort = simulated
    grades_a = policy_a_ofqual(cohort, historical, np.random.default_rng(0))
    grades_b = policy_b_blend(cohort, grades_a)
    low = np.minimum(grades_a, cohort["teacher_grade"])
    high = np.maximum(grades_a, cohort["teacher_grade"])
    assert ((grades_b >= low) & (grades_b <= high)).all()


def test_policy_c_equals_teacher_grade(simulated):
    _, cohort = simulated
    assert (policy_c_teacher(cohort) == cohort["teacher_grade"]).all()


def test_policy_d_with_equal_appeals_fixes_every_large_downgrade(simulated):
    historical, cohort = simulated
    grades_a = policy_a_ofqual(cohort, historical, np.random.default_rng(0))
    grades_d, appealed = policy_d_appeals(
        cohort, grades_a, appeal_probabilities(cohort, "equal"), np.random.default_rng(0)
    )
    eligible = (cohort["teacher_grade"] - grades_a) >= APPEAL_THRESHOLD
    assert (appealed == eligible).all()
    assert (grades_d[eligible] == cohort.loc[eligible, "teacher_grade"]).all()
    assert (grades_d[~eligible] == grades_a[~eligible]).all()


def test_policy_d_never_lowers_a_grade(simulated):
    historical, cohort = simulated
    grades_a = policy_a_ofqual(cohort, historical, np.random.default_rng(0))
    grades_d, _ = policy_d_appeals(
        cohort, grades_a, appeal_probabilities(cohort, "unequal"), np.random.default_rng(0)
    )
    assert (grades_d >= grades_a).all()


def test_unknown_appeal_scenario_raises_error(simulated):
    _, cohort = simulated
    with pytest.raises(ValueError):
        appeal_probabilities(cohort, "random")


def test_run_policies_is_reproducible(simulated):
    historical, cohort = simulated
    pd.testing.assert_frame_equal(
        run_policies(cohort, historical, seed=1), run_policies(cohort, historical, seed=1)
    )
