"""Tests de la carga de datos.

Comprueban que los datos son los esperados. Si alguien reemplaza o
corrompe un CSV, estos tests fallan antes de que se calcule nada.
"""

import pytest

from ofqual_audit.data import GRADE_COLUMNS, load_students


@pytest.mark.parametrize(("subject", "expected_rows"), [("portuguese", 649), ("math", 395)])
def test_load_students_has_expected_rows(subject, expected_rows):
    students = load_students(subject)
    assert len(students) == expected_rows
    assert students.shape[1] == 33


def test_grades_are_integers_between_0_and_20():
    students = load_students()
    for column in GRADE_COLUMNS:
        assert students[column].dtype.kind == "i"
        assert students[column].between(0, 20).all()


def test_only_two_schools():
    students = load_students()
    assert set(students["school"]) == {"GP", "MS"}


def test_unknown_subject_raises_error():
    with pytest.raises(ValueError):
        load_students("history")
