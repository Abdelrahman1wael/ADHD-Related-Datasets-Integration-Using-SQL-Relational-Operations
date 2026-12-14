"""Tests validating raw HYPERAKTIV source CSV files and relational keys."""

import csv

from src.config import CPT_II_CSV, CSV_DELIMITER, FEATURES_CSV, PATIENT_INFO_CSV


def _read_ids(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        rows = list(csv.reader(f, delimiter=CSV_DELIMITER))
    header = rows[0]
    ids = [r[0].strip() for r in rows[1:] if r]
    return header, ids


def test_raw_files_exist_and_nonempty():
    for path in (PATIENT_INFO_CSV, CPT_II_CSV, FEATURES_CSV):
        assert path.exists(), f"Missing raw dataset: {path}"
        assert path.stat().st_size > 1000, f"Raw dataset unexpectedly small: {path}"


def test_raw_primary_key_uniqueness_and_counts():
    p_header, p_ids = _read_ids(PATIENT_INFO_CSV)
    c_header, c_ids = _read_ids(CPT_II_CSV)
    f_header, f_ids = _read_ids(FEATURES_CSV)

    assert p_header[0] == "ID"
    assert c_header[0] == "ID"
    assert f_header[0] == "ID"

    assert len(p_ids) == 103
    assert len(set(p_ids)) == 103

    assert len(c_ids) == 99
    assert len(set(c_ids)) == 99

    assert len(f_ids) == 116
    assert len(set(f_ids)) == 116


def test_relational_key_overlaps():
    _, p_ids = _read_ids(PATIENT_INFO_CSV)
    _, c_ids = _read_ids(CPT_II_CSV)
    _, f_ids = _read_ids(FEATURES_CSV)

    p_set, c_set, f_set = set(p_ids), set(c_ids), set(f_ids)

    # Every CPT-II participant has a clinical patient_info record
    assert c_set.issubset(p_set)
    assert len(p_set & c_set & f_set) == 81
    assert len(p_set | c_set | f_set) == 134
    assert len(p_set & f_set) == 85
    assert len(f_set - p_set) == 31
    assert len(p_set - c_set - f_set) == 0
