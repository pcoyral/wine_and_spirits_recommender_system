import numpy as np
import pytest

from sensoryrec.embedding_diagnosis import accuracy_by_group, length_summary, norm_row, overlap_groups


def test_length_summary_counts_truncated_notes():
    row = length_summary([100, 200, 300, 400], limit=256, model="m")
    assert row["max_tokens"] == 400 and row["pct_truncated"] == 50.0 and row["p50"] == 250.0


def test_norm_row():
    row = norm_row("m", "stored", np.array([[3.0, 4.0], [1.0, 0.0]]))
    assert row["min_norm"] == 1.0 and row["max_norm"] == 5.0


def test_overlap_groups_are_equal_size_and_ordered():
    groups = overlap_groups([0.9, 0.1, 0.5, 0.2, 0.8, 0.4])
    assert groups == ["high", "low", "medium", "low", "high", "medium"]


def test_accuracy_by_group():
    rows = accuracy_by_group([[1, 2], [3, 4], [5, 6]], [2, 9, 5], ["low", "low", "high"], "m", k=2)
    by = {r["overlap_group"]: r for r in rows}
    assert by["low"]["hr@2"] == 0.5 and by["high"]["hr@2"] == 1.0
    assert by["all"]["hr@2"] == pytest.approx(2 / 3) and by["all"]["n_queries"] == 3
