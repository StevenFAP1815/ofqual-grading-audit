"""Tests de la ejecución con varias semillas."""

import pandas as pd

from ofqual_audit.data import load_students
from ofqual_audit.experiment import BASE_SEED, run_seeds, summarize


def test_run_seeds_produces_one_block_per_seed():
    by_seed = run_seeds(load_students(), n_seeds=2)
    assert set(by_seed["seed"]) == {BASE_SEED, BASE_SEED + 1}
    assert set(by_seed["policy"]) == {
        "A_ofqual", "B_blend", "C_teacher", "D_appeal_equal", "D_appeal_unequal"
    }


def test_run_seeds_is_reproducible():
    students = load_students()
    pd.testing.assert_frame_equal(run_seeds(students, n_seeds=2), run_seeds(students, n_seeds=2))


def test_summarize_mean_is_between_min_and_max():
    summary = summarize(run_seeds(load_students(), n_seeds=3))
    assert (summary[("mae", "min")] <= summary[("mae", "mean")]).all()
    assert (summary[("mae", "mean")] <= summary[("mae", "max")]).all()
