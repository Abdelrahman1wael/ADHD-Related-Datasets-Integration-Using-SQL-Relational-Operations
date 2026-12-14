"""Tests validating exported unified CSVs, labels, and analytical queries."""

import numpy as np
import pandas as pd

from src.config import SQLITE_DB_PATH, UNIFIED_FULL_CSV, UNIFIED_INNER_CSV, UNIFIED_LEFT_CSV
from src.etl import build_sqlite_database
from src.queries import get_diagnosis_summary, run_query


def _ensure_built():
    if not SQLITE_DB_PATH.exists():
        build_sqlite_database()


def test_exported_csvs_match_sqlite_views():
    _ensure_built()

    inner_csv = pd.read_csv(UNIFIED_INNER_CSV)
    left_csv = pd.read_csv(UNIFIED_LEFT_CSV)
    full_csv = pd.read_csv(UNIFIED_FULL_CSV)

    inner_sql = run_query("SELECT * FROM v_unified_inner ORDER BY id")
    left_sql = run_query("SELECT * FROM v_unified_left ORDER BY id")
    full_sql = run_query("SELECT * FROM v_unified_full ORDER BY id")

    assert inner_csv.shape == inner_sql.shape == (81, inner_sql.shape[1])
    assert left_csv.shape == left_sql.shape == (103, left_sql.shape[1])
    assert full_csv.shape == full_sql.shape == (134, full_sql.shape[1])


def test_decoded_labels_and_no_infinities():
    _ensure_built()

    inner_df = pd.read_csv(UNIFIED_INNER_CSV)
    assert set(inner_df["sex_label"].dropna().unique()).issubset({"Female", "Male"})
    assert set(inner_df["diagnosis_label"].dropna().unique()) == {"Control", "ADHD"}

    numeric_cols = inner_df.select_dtypes(include=[np.number])
    assert not np.isinf(numeric_cols.to_numpy()).any()


def test_diagnosis_summary_query():
    _ensure_built()

    summary = get_diagnosis_summary()
    assert len(summary) == 2
    assert set(summary["diagnosis_label"]) == {"ADHD", "Control"}
    assert summary["n_patients"].sum() == 81
    adhd_asrs = summary.loc[summary["diagnosis_label"] == "ADHD", "avg_asrs"].iloc[0]
    ctrl_asrs = summary.loc[summary["diagnosis_label"] == "Control", "avg_asrs"].iloc[0]
    # Real clinical sanity check: ADHD cohort should score higher on ASRS self-report
    assert adhd_asrs > ctrl_asrs
