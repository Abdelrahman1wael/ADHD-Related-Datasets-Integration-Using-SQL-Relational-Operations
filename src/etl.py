"""ETL pipeline: load the 3 real HYPERAKTIV CSVs into SQLite and export unified datasets."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd

from src.config import (
    AGE_GROUP_MAP,
    CPT_II_CSV,
    CSV_DELIMITER,
    DIAGNOSIS_MAP,
    FEATURES_CSV,
    PATIENT_INFO_CSV,
    PROCESSED_DIR,
    SELECTED_ACC_FEATURES,
    SEX_MAP,
    SQL_DIR,
    SQLITE_DB_PATH,
    UNIFIED_FULL_CSV,
    UNIFIED_INNER_CSV,
    UNIFIED_LEFT_CSV,
)

# Explicit readable mapping for curated tsfresh ACC features
ACC_COL_RENAME: Dict[str, str] = {
    "ID": "id",
    "ACC__mean": "acc_mean",
    "ACC__median": "acc_median",
    "ACC__standard_deviation": "acc_standard_deviation",
    "ACC__variance": "acc_variance",
    "ACC__minimum": "acc_minimum",
    "ACC__maximum": "acc_maximum",
    "ACC__quantile__q_0.2": "acc_q20",
    "ACC__quantile__q_0.8": "acc_q80",
    "ACC__skewness": "acc_skewness",
    "ACC__kurtosis": "acc_kurtosis",
    "ACC__mean_abs_change": "acc_mean_abs_change",
    "ACC__abs_energy": "acc_abs_energy",
    "ACC__sum_values": "acc_sum_values",
    "ACC__length": "acc_length",
    "ACC__variation_coefficient": "acc_variation_coefficient",
    "ACC__sample_entropy": "acc_sample_entropy",
    "ACC__approximate_entropy__m_2__r_0.5": "acc_approximate_entropy",
    "ACC__cid_ce__normalize_True": "acc_cid_ce_norm",
    "ACC__autocorrelation__lag_1": "acc_autocorr_lag_1",
    "ACC__autocorrelation__lag_9": "acc_autocorr_lag_9",
    "ACC__longest_strike_above_mean": "acc_longest_strike_above_mean",
    "ACC__longest_strike_below_mean": "acc_longest_strike_below_mean",
    "ACC__percentage_of_reoccurring_values_to_all_values": "acc_pct_reoccurring_values",
    "ACC__ratio_value_number_to_time_series_length": "acc_ratio_unique_to_length",
}


def _to_snake_case(name: str) -> str:
    """Convert raw CSV header names into clean SQL-safe snake_case."""
    name = name.strip()
    if name == "filter_$":
        return "filter_flag"
    if name == "ADD":
        return "add_flag"
    if name == "LastTrial":
        return "last_trial"
    name = name.replace(" ", "_").replace("-", "_").replace(".", "_")
    name = re.sub(r"[^a-zA-Z0-9_]", "", name)
    name = re.sub(r"_+", "_", name).strip("_").lower()
    return name


def load_patient_info(path: Path = PATIENT_INFO_CSV) -> pd.DataFrame:
    """Load and clean patient_info.csv."""
    df = pd.read_csv(path, sep=CSV_DELIMITER, encoding="utf-8-sig")
    df.columns = [_to_snake_case(c) for c in df.columns]
    df["id"] = pd.to_numeric(df["id"], errors="raise").astype("int64")

    # Convert numeric columns cleanly (empty strings -> NaN)
    text_cols = {"acc_time", "hrv_time"}
    for col in df.columns:
        if col != "id" and col not in text_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Add human-readable decoded categorical labels
    df.insert(df.columns.get_loc("sex") + 1, "sex_label", df["sex"].map(SEX_MAP))
    df.insert(df.columns.get_loc("age") + 1, "age_group_label", df["age"].map(AGE_GROUP_MAP))
    df.insert(
        df.columns.get_loc("adhd") + 1,
        "diagnosis_label",
        df["adhd"].map(DIAGNOSIS_MAP),
    )

    df = df.sort_values("id").reset_index(drop=True)
    return df


def load_cpt_ii_summary(path: Path = CPT_II_CSV) -> pd.DataFrame:
    """Load CPT-II dataset and keep the 66 non-trial clinical summary columns."""
    df = pd.read_csv(path, sep=CSV_DELIMITER, encoding="utf-8-sig")
    summary_cols = [
        c for c in df.columns if not (c.startswith("Trial") or c.startswith("Response"))
    ]
    df = df[summary_cols].copy()
    df.columns = [_to_snake_case(c) for c in df.columns]
    df["id"] = pd.to_numeric(df["id"], errors="raise").astype("int64")

    for col in df.columns:
        if col != "id":
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.sort_values("id").reset_index(drop=True)
    return df


def load_activity_features(path: Path = FEATURES_CSV) -> pd.DataFrame:
    """Load curated core accelerometer features from features.csv."""
    cols_to_read = ["ID"] + SELECTED_ACC_FEATURES
    df = pd.read_csv(path, sep=CSV_DELIMITER, encoding="utf-8-sig", usecols=cols_to_read)
    df = df.rename(columns=ACC_COL_RENAME)
    df["id"] = pd.to_numeric(df["id"], errors="raise").astype("int64")

    for col in df.columns:
        if col != "id":
            df[col] = pd.to_numeric(df[col], errors="coerce")
            # Replace inf/-inf with NaN for clean SQLite & statistical handling
            df[col] = df[col].replace([np.inf, -np.inf], np.nan)

    df = df.sort_values("id").reset_index(drop=True)
    return df


def load_activity_features_full(path: Path = FEATURES_CSV) -> pd.DataFrame:
    """Load all 787 extracted features from features.csv for full-dimensional ML."""
    df = pd.read_csv(path, sep=CSV_DELIMITER, encoding="utf-8-sig")
    df = df.rename(columns={"ID": "id"})
    df["id"] = pd.to_numeric(df["id"], errors="raise").astype("int64")
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.sort_values("id").reset_index(drop=True)
    return df


def build_sqlite_database(db_path: Path = SQLITE_DB_PATH) -> Dict[str, int]:
    """Create SQLite database, load all 3 datasets, apply SQL views, and export CSVs."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    patient_df = load_patient_info()
    cpt_df = load_cpt_ii_summary()
    features_df = load_activity_features()

    conn = sqlite3.connect(db_path)
    try:
        schema_sql = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        patient_df.to_sql("patient_info", conn, if_exists="append", index=False)
        cpt_df.to_sql("cpt_ii_summary", conn, if_exists="append", index=False)
        features_df.to_sql("activity_features", conn, if_exists="replace", index=False)

        # Add index on activity_features.id for fast relational joins
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_activity_features_id ON activity_features(id)"
        )

        joins_sql = (SQL_DIR / "joins_and_views.sql").read_text(encoding="utf-8")
        conn.executescript(joins_sql)

        # Export unified SQL views as CSV datasets
        inner_df = pd.read_sql_query("SELECT * FROM v_unified_inner ORDER BY id", conn)
        left_df = pd.read_sql_query("SELECT * FROM v_unified_left ORDER BY id", conn)
        full_df = pd.read_sql_query("SELECT * FROM v_unified_full ORDER BY id", conn)

        inner_df.to_csv(UNIFIED_INNER_CSV, index=False)
        left_df.to_csv(UNIFIED_LEFT_CSV, index=False)
        full_df.to_csv(UNIFIED_FULL_CSV, index=False)

        counts = {
            "patient_info": len(patient_df),
            "cpt_ii_summary": len(cpt_df),
            "activity_features": len(features_df),
            "v_unified_inner": len(inner_df),
            "v_unified_left": len(left_df),
            "v_unified_full": len(full_df),
        }
        conn.commit()
    finally:
        conn.close()

    return counts


if __name__ == "__main__":
    summary = build_sqlite_database()
    print("Built SQLite database and exported unified datasets:")
    for name, count in summary.items():
        print(f"  {name}: {count} rows")
