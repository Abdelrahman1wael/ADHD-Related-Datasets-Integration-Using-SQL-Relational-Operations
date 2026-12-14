"""Project paths, constants, and curated feature selections."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

PATIENT_INFO_CSV = RAW_DIR / "patient_info.csv"
CPT_II_CSV = RAW_DIR / "CPT_II_ConnersContinuousPerformanceTest.csv"
FEATURES_CSV = RAW_DIR / "features.csv"

SQLITE_DB_PATH = PROCESSED_DIR / "adhd_unified.db"

UNIFIED_INNER_CSV = PROCESSED_DIR / "adhd_unified_inner.csv"
UNIFIED_LEFT_CSV = PROCESSED_DIR / "adhd_unified_left.csv"
UNIFIED_FULL_CSV = PROCESSED_DIR / "adhd_unified_full.csv"

CSV_DELIMITER = ";"

# Core accelerometer summary features selected from tsfresh output in features.csv
SELECTED_ACC_FEATURES = [
    "ACC__mean",
    "ACC__median",
    "ACC__standard_deviation",
    "ACC__variance",
    "ACC__minimum",
    "ACC__maximum",
    "ACC__quantile__q_0.2",
    "ACC__quantile__q_0.8",
    "ACC__skewness",
    "ACC__kurtosis",
    "ACC__mean_abs_change",
    "ACC__abs_energy",
    "ACC__sum_values",
    "ACC__length",
    "ACC__variation_coefficient",
    "ACC__sample_entropy",
    "ACC__approximate_entropy__m_2__r_0.5",
    "ACC__cid_ce__normalize_True",
    "ACC__autocorrelation__lag_1",
    "ACC__autocorrelation__lag_9",
    "ACC__longest_strike_above_mean",
    "ACC__longest_strike_below_mean",
    "ACC__percentage_of_reoccurring_values_to_all_values",
    "ACC__ratio_value_number_to_time_series_length",
]

# Key clinical label mappings from the HYPERAKTIV documentation
SEX_MAP = {0: "Female", 1: "Male"}
AGE_GROUP_MAP = {1: "17-29", 2: "30-39", 3: "40-49", 4: "50-67"}
DIAGNOSIS_MAP = {0: "Control", 1: "ADHD"}
