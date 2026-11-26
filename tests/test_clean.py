import pandas as pd

from clean import clean

COLS = ["timestamp", "src_ip", "user", "status", "port"]


def raw(*rows):
    return pd.DataFrame(list(rows), columns=COLS)


def test_valid_row_is_kept():
    cleaned, rejected = clean(raw(["2026-11-10 10:00:01", "203.0.113.5", "root", "failed", 22]))
    assert len(cleaned) == 1
    assert rejected.empty


def test_duplicates_are_removed():
    row = ["2026-11-10 10:00:01", "203.0.113.5", "root", "failed", 22]
    cleaned, _ = clean(raw(row, row))
    assert len(cleaned) == 1


def test_missing_ip_is_rejected_with_reason():
    cleaned, rejected = clean(raw(["2026-11-10 10:00:01", None, "root", "failed", 22]))
    assert cleaned.empty
    assert "missing_ip" in rejected["reason"].iloc[0]


def test_unknown_status_is_rejected_with_reason():
    cleaned, rejected = clean(raw(["2026-11-10 10:00:01", "203.0.113.5", "root", "timeout", 22]))
    assert cleaned.empty
    assert "bad_status" in rejected["reason"].iloc[0]


def test_status_is_normalized():
    cleaned, _ = clean(raw(["2026-11-10 10:00:01", "203.0.113.5", "root", " FAILED ", 22]))
    assert cleaned["status"].iloc[0] == "failed"


def test_slash_dates_are_day_first():
    cleaned, _ = clean(raw(["10/11/2026 10:00:05", "203.0.113.5", "root", "failed", 22]))
    assert cleaned["timestamp"].iloc[0].month == 11