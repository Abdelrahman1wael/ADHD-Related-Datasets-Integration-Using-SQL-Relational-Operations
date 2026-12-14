# Unified ADHD Multi-Dataset Analysis via SQL JOINs (HYPERAKTIV)

A reproducible data engineering, SQL analytics, EDA, testing, and baseline machine learning project that combines **three real, published ADHD-related datasets** from the **HYPERAKTIV** repository (Simula Research Laboratory) using the shared relational key `ID` and SQLite `JOIN` operations.

---

## 1. Real Data Sources

All three datasets were downloaded directly from the official Open Science Framework (OSF) archive ([https://osf.io/3agwr/](https://osf.io/3agwr/)) and stored in `data/raw/`:

| File | Rows | Columns | Key | Delimiter | Description |
|---|---:|---:|---|---|---|
| `patient_info.csv` | 103 | 33 | `ID` | `;` | Clinical demographics (`SEX`, `AGE`), diagnosis (`ADHD`), comorbidities (`ADD`, `BIPOLAR`, `UNIPOLAR`, `ANXIETY`, `SUBSTANCE`), rating scales (`WURS`, `ASRS`, `MADRS`, `HADS_A`, `HADS_D`), and medications. |
| `CPT_II_ConnersContinuousPerformanceTest.csv` | 99 | 786 | `ID` | `;` | Conners' Continuous Performance Test II (66 clinical summary/T-score/index metrics + 720 raw trial columns). ETL curates the 66 summary columns. |
| `features.csv` | 116 | 788 | `ID` | `;` | Pre-extracted `tsfresh` wrist-accelerometer activity features. ETL curates 24 interpretable core time-series features into `activity_features`. |

> **Citation:** Hicks, S. A., et al. (2021). *HYPERAKTIV: An Activity Dataset from Patients with Attention-Deficit/Hyperactivity Disorder (ADHD)*. ACM Multimedia Systems Conference (MMSys '21).

---

## 2. Relational Schema (ERD)

All three tables share the unique integer participant identifier `id` (zero duplicate keys in any raw table):

```mermaid
erDiagram
    patient_info {
        INTEGER id PK
        INTEGER sex
        TEXT sex_label
        INTEGER age
        TEXT age_group_label
        INTEGER adhd
        TEXT diagnosis_label
        REAL wurs
        REAL asrs
        REAL madrs
        REAL hads_a
        REAL hads_d
        INTEGER med
    }
    cpt_ii_summary {
        INTEGER id PK
        REAL adhd_confidence_index
        REAL neuro_confidence_index
        REAL general_tscore_omissions
        REAL general_tscore_commissions
        REAL general_tscore_hitrt
        REAL general_tscore_hitse
        REAL general_tscore_varse
        REAL general_tscore_dprime
    }
    activity_features {
        INTEGER id PK
        REAL acc_mean
        REAL acc_median
        REAL acc_standard_deviation
        REAL acc_mean_abs_change
        REAL acc_sample_entropy
        REAL acc_approximate_entropy
        REAL acc_ratio_unique_to_length
    }
    patient_info ||--o| cpt_ii_summary : "id = id"
    patient_info ||--o| activity_features : "id = id (31 orphans in F)"
```

---

## 3. SQL JOIN Results & Modality Coverage

Because the three real datasets cover **different subsets of participants**, choosing the right SQL `JOIN` matters:

| Query / SQL View | Row Count | Unique IDs | Fanout Check | Purpose |
|---|---:|---:|---|---|
| `patient_info` (base) | 103 | 103 | PASS | Clinical anchor table |
| `cpt_ii_summary` (base) | 99 | 99 | PASS | Neuropsychological test summaries |
| `activity_features` (base) | 116 | 116 | PASS | Curated accelerometer features |
| `v_unified_inner` (`INNER JOIN`) | **81** | 81 | PASS | Complete multimodal cohort (`P ∩ C ∩ F`) |
| `v_unified_left` (`LEFT JOIN`) | **103** | 103 | PASS | All clinical patients with optional CPT-II & ACC |
| `v_unified_full` (`FULL OUTER JOIN`) | **134** | 134 | PASS | Complete union (`P ∪ C ∪ F`) via CTE + `UNION` |
| `v_orphan_activity_ids` (`ANTI JOIN`) | **31** | 31 | PASS | Activity records with no `patient_info` row (`F \ P`) |

**Modality Coverage Matrix (`v_modality_coverage`):**

| In `patient_info` | In `cpt_ii_summary` | In `activity_features` | Participants | % of Union (134) |
|:---:|:---:|:---:|---:|---:|
| 1 | 1 | 1 | 81 | 60.45% |
| 0 | 0 | 1 | 31 | 23.13% |
| 1 | 1 | 0 | 18 | 13.43% |
| 1 | 0 | 1 | 4 | 2.99% |

---

## 4. Key Empirical Findings

### Complete Multimodal Cohort (`v_unified_inner`, `n = 81`: 44 ADHD, 37 Control)

| Metric | ADHD Mean | Control Mean |
|---|---:|---:|
| ASRS Self-Report Score | 47.49 | 33.94 |
| WURS Score | 51.42 | 28.94 |
| CPT-II ADHD Confidence Index | 63.28 | 42.30 |
| CPT-II Commissions T-Score | 60.39 | 51.33 |
| CPT-II Hit RT SE T-Score | 59.60 | 45.59 |
| Accelerometer Mean (`acc_mean`) | 244.57 | 223.01 |

### Top Mann–Whitney U Hypothesis Tests (ADHD vs Control, `n = 81`)

| Feature | ADHD Median | Control Median | *p*-value | Rank-Biserial `r` |
|---|---:|---:|---:|---:|
| `general_tscore_varse` | 60.122 | 45.132 | <0.0001 | -0.572 |
| `adhd_confidence_index` | 59.883 | 49.631 | 0.0002 | -0.485 |
| `general_tscore_perseverations` | 58.081 | 45.910 | 0.0002 | -0.475 |
| `general_tscore_hitse` | 55.639 | 45.149 | 0.0003 | -0.464 |
| `general_tscore_commissions` | 60.844 | 50.683 | 0.0022 | -0.398 |
| `general_tscore_omissions` | 57.107 | 49.124 | 0.0126 | -0.324 |
| `acc_ratio_unique_to_length` | 0.015 | 0.015 | 0.0215 | -0.299 |

### Baseline 5-Fold Stratified CV Modeling (`n = 81`)

| Modality | Model | ROC-AUC | F1 | Accuracy |
|---|---|---:|---:|---:|
| Clinical Scales (`sex`, `age`, `wurs`, `asrs`, `madrs`, `hads_*`) | Logistic Regression | **0.794** | 0.756 | 0.728 |
| CPT-II Only | Logistic Regression | **0.752** | 0.736 | 0.716 |
| CPT-II + Activity | Random Forest | **0.719** | 0.696 | 0.654 |
| CPT-II + Activity | Gradient Boosting | **0.709** | 0.667 | 0.642 |
| Activity Only (curated 22 features) | Logistic Regression | 0.407 | 0.489 | 0.407 |

---

## 5. Project Structure

```text
├── data/
│   ├── raw/                     # Downloaded real HYPERAKTIV CSV files
│   └── processed/               # SQLite DB + exported unified CSVs (inner, left, full)
├── notebooks/
│   ├── 01_data_ingestion_and_quality_audit.ipynb
│   ├── 02_sqlite_schema_and_sql_joins.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   ├── 04_cpt_and_activity_analysis.ipynb
│   └── 05_adhd_predictive_modeling.ipynb
├── reports/
│   └── figures/                 # 11 saved PNG plots from the executed notebooks
├── scripts/
│   ├── generate_notebooks.py    # Generates the 5 structured notebooks
│   └── run_notebooks.py         # Executes all notebooks & saves outputs + plots
├── sql/
│   ├── schema.sql               # SQLite table DDL
│   └── joins_and_views.sql      # INNER, LEFT, FULL OUTER, ANTI joins & coverage views
├── src/
│   ├── config.py                # Paths, constants, curated feature list, label maps
│   ├── etl.py                   # Cleaning, SQLite loader, CSV exporter
│   └── queries.py               # Reusable SQL query helpers
├── tests/
│   ├── test_data_integrity.py
│   ├── test_etl_and_sql_joins.py
│   └── test_analytics_and_exports.py
├── requirements.txt
└── README.md
```

---

## 6. How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Build SQLite database & export unified CSVs
python -m src.etl

# 3. Run the automated test suite (10 tests)
pytest -v

# 4. Execute all 5 notebooks & regenerate figures
python scripts/run_notebooks.py
```

---

## 7. Automated Test Suite

`pytest -v` validates **10 tests** across three modules (all passing):
- `tests/test_data_integrity.py` — raw file existence, delimiter, primary key uniqueness, and exact ID overlap counts.
- `tests/test_etl_and_sql_joins.py` — SQLite build, zero duplicate fanout across every join view, `ANTI JOIN` orphan count (31), coverage matrix sum (134), and strict subset invariants (`INNER ⊆ LEFT ⊆ FULL`).
- `tests/test_analytics_and_exports.py` — CSV/SQLite parity, decoded categorical labels, absence of `inf` values, and clinical sanity checks (ADHD group mean ASRS > Control).

---

## 8. Generated Figures (`reports/figures/`)

- `01_dataset_audit_overlaps.png` — Raw row counts and ID overlap segments
- `02_sql_join_comparison.png` — SQL table and JOIN row count comparison
- `03_demographics_by_diagnosis.png` — Sex and age-group distributions
- `03_clinical_scales_boxplots.png` — ASRS, WURS, MADRS, HADS-A, HADS-D boxplots
- `03_comorbidities_medications.png` — Comorbidity and medication prevalence
- `03_clinical_cpt_correlation.png` — Correlation heatmap of clinical & CPT-II variables
- `04_cpt_violin_plots.png` — CPT-II T-score distributions by diagnosis
- `04_activity_boxplots.png` — Core accelerometer feature distributions
- `04_multimodal_scatter.png` — ASRS vs CPT-II ADHD Confidence Index (bubble = mean activity)
- `05_roc_curves_multimodal.png` — 5-fold stratified CV ROC curves across modalities
- `05_feature_importances.png` — Top 15 Gini importances for the multimodal fusion model
