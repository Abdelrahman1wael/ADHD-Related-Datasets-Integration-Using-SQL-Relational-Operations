"""Reusable SQL query helpers for exploring and validating the unified ADHD database."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

import pandas as pd

from src.config import SQLITE_DB_PATH


def run_query(sql: str, db_path: Path = SQLITE_DB_PATH) -> pd.DataFrame:
    """Execute a SQL query against the SQLite database and return a DataFrame."""
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def get_join_comparison(db_path: Path = SQLITE_DB_PATH) -> pd.DataFrame:
    """Return row counts and distinct ID counts for all join strategies."""
    sql = """
    SELECT 'patient_info (base)' AS query_name, COUNT(*) AS row_count, COUNT(DISTINCT id) AS unique_ids
    FROM patient_info
    UNION ALL
    SELECT 'cpt_ii_summary (base)', COUNT(*), COUNT(DISTINCT id)
    FROM cpt_ii_summary
    UNION ALL
    SELECT 'activity_features (base)', COUNT(*), COUNT(DISTINCT id)
    FROM activity_features
    UNION ALL
    SELECT 'INNER JOIN (P ∩ C ∩ F)', COUNT(*), COUNT(DISTINCT id)
    FROM v_unified_inner
    UNION ALL
    SELECT 'LEFT JOIN (anchored on P)', COUNT(*), COUNT(DISTINCT id)
    FROM v_unified_left
    UNION ALL
    SELECT 'FULL OUTER JOIN (P ∪ C ∪ F)', COUNT(*), COUNT(DISTINCT id)
    FROM v_unified_full
    UNION ALL
    SELECT 'ANTI JOIN (F not in P)', COUNT(*), COUNT(DISTINCT id)
    FROM v_orphan_activity_ids;
    """
    return run_query(sql, db_path=db_path)


def get_diagnosis_summary(db_path: Optional[Path] = None) -> pd.DataFrame:
    """Summarize clinical, CPT-II, and activity metrics by ADHD diagnosis."""
    target = db_path or SQLITE_DB_PATH
    sql = """
    SELECT
        diagnosis_label,
        COUNT(*) AS n_patients,
        ROUND(AVG(asrs), 2) AS avg_asrs,
        ROUND(AVG(wurs), 2) AS avg_wurs,
        ROUND(AVG(hads_a), 2) AS avg_hads_a,
        ROUND(AVG(hads_d), 2) AS avg_hads_d,
        ROUND(AVG(adhd_confidence_index), 2) AS avg_cpt_adhd_conf,
        ROUND(AVG(general_tscore_omissions), 2) AS avg_tscore_omissions,
        ROUND(AVG(general_tscore_commissions), 2) AS avg_tscore_commissions,
        ROUND(AVG(general_tscore_hitse), 2) AS avg_tscore_hitse,
        ROUND(AVG(acc_mean), 2) AS avg_acc_mean,
        ROUND(AVG(acc_standard_deviation), 2) AS avg_acc_std
    FROM v_unified_inner
    GROUP BY diagnosis_label
    ORDER BY diagnosis_label;
    """
    return run_query(sql, db_path=target)
