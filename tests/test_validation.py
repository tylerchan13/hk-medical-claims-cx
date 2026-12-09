import csv
import shutil
from pathlib import Path

import pytest

from src.analyze import analyze
from src.ingest_validate import ValidationError, load_inputs

REPO_DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def data(tmp_path):
    return Path(shutil.copytree(REPO_DATA, tmp_path / "data"))


def change_csv(path, change):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fieldnames, rows = reader.fieldnames, list(reader)
    change(rows)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def test_frozen_sample_is_reconciled(data):
    cases, stats, _ = load_inputs(data)
    result = analyze(cases, stats)
    assert result["case_count"] == 12
    assert result["publications"] == {"2024": 6, "2025": 6}
    assert list(result["stages"].values()) == [1, 0, 0, 6, 5]
    assert list(result["causes"].values()) == [3, 2, 3, 4]
    assert list(result["outcomes"].values()) == [6, 5, 1]
    assert all(row["observed"] == row["expected"] for row in result["checks"])


@pytest.mark.parametrize(("file", "edit", "message"), [
    ("case_extracts.csv", lambda rows: rows.append(rows[0].copy()), "duplicate key"),
    ("case_extracts.csv", lambda rows: rows[0].update(source_id="UNKNOWN"), "unknown source"),
    ("case_extracts.csv", lambda rows: rows[0].update(dispute_note=""), "missing dispute_note"),
    ("case_codes.csv", lambda rows: rows[0].update(stage="Made-up stage"), "invalid stage"),
    ("case_codes.csv", lambda rows: rows[0].update(cause="Made-up cause"), "invalid cause"),
    ("case_codes.csv", lambda rows: rows.pop(), "missing IDs"),
    ("official_statistics.csv", lambda rows: rows[2].update(value="101"), "outside 0–100"),
])
def test_invalid_source_rows_fail(data, file, edit, message):
    change_csv(data / "raw" / file, edit)
    with pytest.raises(ValidationError, match=message):
        load_inputs(data)


def test_missing_official_statistic_fails(data):
    change_csv(data / "raw" / "official_statistics.csv", lambda rows: rows.pop(1))
    cases, stats, _ = load_inputs(data)
    with pytest.raises(ValidationError, match="missing 2025 IA complaints received"):
        analyze(cases, stats)
