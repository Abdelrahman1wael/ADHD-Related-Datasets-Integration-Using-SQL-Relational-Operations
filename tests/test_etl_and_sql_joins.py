"""Tests verifying SQLite schema creation, ETL loading, and SQL JOIN views."""

import sqlite3

import pandas as pd

from src.etl import build_sqlite_database
from src.queries import get_join_comparison, run_query


def test_etl_build_and_table_counts(tmp_path):
    db_path = tmp_path / "test_adhd.db"
    counts = build_sqlite_database(db_path=db_path)

    assert counts["patient_info"] == 103
    assert counts["cpt_ii_summary"] == 99
    assert counts["activity_features"] == 116
    assert counts["v_unified_inner"] == 81
    assert counts["v_unified_left"] == 103
    assert counts["v_unified_full"] == 134


def test_join_views_have_no_duplicate_fanout(tmp_path):
    db_path = tmp_path / "test_adhd.db"
    build_sqlite_database(db_path=db_path)

    comparison = get_join_comparison(db_path=db_path)
    for _, row in comparison.iterrows():
        assert row["row_count"] == row["unique_ids"], (
            f"Duplicate fanout detected in {row['query_name']}"
        )


def test_anti_join_and_modality_coverage_matrix(tmp_path):
    db_path = tmp_path / "test_adhd.db"
    build_sqlite_database(db_path=db_path)

    orphans = run_query("SELECT * FROM v_orphan_activity_ids", db_path=db_path)
    assert len(orphans) == 31

    coverage = run_query("SELECT * FROM v_modality_coverage", db_path=db_path)
    assert coverage["participant_count"].sum() == 134
    assert abs(coverage["pct_of_union"].sum() - 100.0) < 0.1


def test_subset_relationships_between_join_views(tmp_path):
    db_path = tmp_path / "test_adhd.db"
    build_sqlite_database(db_path=db_path)

    with sqlite3.connect(db_path) as conn:
        inner_ids = set(pd.read_sql_query("SELECT id FROM v_unified_inner", conn)["id"])
        left_ids = set(pd.read_sql_query("SELECT id FROM v_unified_left", conn)["id"])
        full_ids = set(pd.read_sql_query("SELECT id FROM v_unified_full", conn)["id"])

    assert inner_ids.issubset(left_ids)
    assert left_ids.issubset(full_ids)
    assert len(full_ids - left_ids) == 31
