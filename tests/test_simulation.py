"""Tests de la simulación de la cohorte."""

import numpy as np
import pandas as pd

from ofqual_audit.data import load_students
from ofqual_audit.simulation import (
    SimulationConfig,
    add_parent_education,
    build_cohort,
    round_half_up,
)


def test_round_half_up_rounds_halves_up():
    assert list(round_half_up([12.5, 11.5, 11.4, 0.5])) == [13, 12, 11, 1]


def test_parent_education_uses_highest_parent_level():
    students = pd.DataFrame({"Medu": [1, 3, 0], "Fedu": [2, 0, 4]})
    result = add_parent_education(students)
    assert list(result["parent_education"]) == ["low", "high", "high"]


def test_historical_and_cohort_are_disjoint_and_complete():
    students = load_students()
    historical, cohort = build_cohort(students, SimulationConfig())
    assert set(historical.index).isdisjoint(cohort.index)
    assert len(historical) + len(cohort) == (students["G3"] > 0).sum()


def test_cohort_has_valid_teacher_grades_and_classes():
    _, cohort = build_cohort(load_students(), SimulationConfig())
    assert cohort["teacher_grade"].between(0, 20).all()
    assert (cohort["class_id"] != "").all()
    # Cada clase pertenece a un solo colegio.
    assert (cohort.groupby("class_id")["school"].nunique() == 1).all()


def test_unequal_optimism_raises_teacher_grade_only_for_low_parent_education():
    students = load_students()
    no_noise = dict(teacher_noise_sd=0.0, teacher_optimism=0.0)
    _, equal = build_cohort(students, SimulationConfig(**no_noise))
    _, unequal = build_cohort(
        students, SimulationConfig(**no_noise, teacher_optimism_low_parent_education=2.0)
    )
    difference = (unequal["teacher_grade"] - equal["teacher_grade"]).groupby(
        unequal["parent_education"]
    )
    assert (difference.get_group("high") == 0).all()
    # +2 puntos, salvo quien ya estaba cerca del máximo (20).
    low = difference.get_group("low")
    assert ((low == 2) | (equal.loc[low.index, "teacher_grade"] > 18)).all()


def test_same_seed_gives_same_cohort():
    students = load_students()
    _, first = build_cohort(students, SimulationConfig(seed=7))
    _, second = build_cohort(students, SimulationConfig(seed=7))
    pd.testing.assert_frame_equal(first, second)


def test_different_seed_gives_different_cohort():
    students = load_students()
    _, first = build_cohort(students, SimulationConfig(seed=7))
    _, second = build_cohort(students, SimulationConfig(seed=8))
    assert not np.array_equal(first.index.to_numpy(), second.index.to_numpy())
