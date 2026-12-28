import csv
import json
import shutil
from pathlib import Path

import pytest

from scripts.fixture_schema import DATA
from scripts.validate_fixtures import validate


@pytest.fixture
def fixture_copy(tmp_path: Path) -> Path:
    return Path(shutil.copytree(DATA, tmp_path / "data"))


@pytest.mark.parametrize(
    ("name", "field", "value", "error"),
    [
        ("telemetry.csv", "feed_kmol_h", "-2", "range"),
        ("telemetry.csv", "feed_kmol_h", "NaN", "finite"),
        ("telemetry.csv", "vapor_kmol_h", "Infinity", "finite"),
        ("telemetry.csv", "pressure_bar_abs", "0", "range"),
        ("telemetry.csv", "measured_at", "2026-02-30T10:10:00Z", "day"),
        ("telemetry.csv", "measured_at", "2026-04-09T10:10:00", "UTC"),
        ("telemetry.csv", "case_id", "unknown", "case"),
        ("telemetry.csv", "asset_id", "DC-02", "asset"),
        ("predictions.csv", "synthetic", "false", "provenance"),
        ("predictions.csv", "predicted_ethanol_mole_fraction", "1.1", "fraction"),
        ("assays.csv", "available_at", "2026-04-09T10:45:01Z", "post-cutoff"),
        ("assays.csv", "reported_at", "2026-04-09T08:00:00Z", "chronology"),
        ("instrument_checks.csv", "measurement_unit", "mol/h", "unit"),
        ("instrument_checks.csv", "reference_rate_kmol_h", "60.0", "discrepancy"),
        ("instrument_checks.csv", "reference_rate_kmol_h", "71.0", "reconciliation"),
        ("instrument_checks.csv", "meter_id", "FT-101", "association"),
        ("instrument_checks.csv", "telemetry_id", "E-1111111111", "reference"),
    ],
)
def test_serialized_mutations(
    fixture_copy: Path, name: str, field: str, value: str, error: str
) -> None:
    path = fixture_copy / name
    with path.open(newline="") as source:
        rows = list(csv.DictReader(source))
    row = next(r for r in rows if r["case_id"] == "S-17")
    row[field] = value
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError, match=error):
        validate(fixture_copy)


@pytest.mark.parametrize(
    ("filename", "mutation", "error"),
    [
        ("cases.json", "duplicate", "duplicate evidence"),
        ("cases.json", "unknown", "reference"),
        ("cases.json", "drop field", "fields"),
        ("assets.json", "add field", "fields"),
        ("assets.json", "nested field", "dictionary"),
        ("flow_policies.json", "numeric string", "JSON number"),
    ],
)
def test_json_contract(fixture_copy: Path, filename: str, mutation: str, error: str) -> None:
    path = fixture_copy / filename
    rows = json.loads(path.read_text())
    if mutation == "duplicate":
        rows[1]["evidence_id"] = rows[0]["evidence_id"]
    elif mutation == "unknown":
        rows[0]["alarm_id"] = rows[1]["alarm_id"]
    elif mutation == "drop field":
        del rows[0]["decision_cutoff"]
    elif mutation == "add field":
        rows[0]["expected_reward"] = 1
    elif mutation == "nested field":
        rows[0]["tags"]["feed_kmol_h"]["faulty_meter"] = True
    else:
        rows[0]["tolerance_kmol_h"] = "2.0"
    path.write_text(json.dumps(rows))
    with pytest.raises(ValueError, match=error):
        validate(fixture_copy)


@pytest.mark.parametrize(
    ("name", "replacement"),
    [("alarms.json", b"["), ("assays.csv", b'bad,"unterminated'), ("predictions.csv", None)],
)
def test_damaged_file(fixture_copy: Path, name: str, replacement: bytes | None) -> None:
    path = fixture_copy / name
    if replacement is None:
        path.unlink()
    else:
        path.write_bytes(replacement)
    with pytest.raises((ValueError, csv.Error)):
        validate(fixture_copy)


def test_historical_shift_cannot_gain_assay_or_meter_evidence(fixture_copy: Path) -> None:
    path = fixture_copy / "assays.csv"
    content = path.read_text()
    path.write_text(content.replace("2026-04-08T09:55:00Z", "2026-04-08T10:05:00Z"))
    with pytest.raises(ValueError, match="historical-only"):
        validate(fixture_copy)
    path.write_text(content)
    path = fixture_copy / "instrument_checks.csv"
    content = path.read_text()
    lines = content.splitlines()
    idx = next(i for i, line in enumerate(lines) if "S-68" in line)
    lines[idx] = lines[idx].replace(",60.1,", ",62.0,")
    path.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="unexpected supported"):
        validate(fixture_copy)


@pytest.mark.parametrize(
    ("case_id", "value", "accepted"),
    [
        ("S-17", "0.850", True),
        ("S-17", "0.849", False),
        ("S-42", "0.850", False),
    ],
)
def test_sample_specification_boundary(
    fixture_copy: Path, case_id: str, value: str, accepted: bool
) -> None:
    path = fixture_copy / "assays.csv"
    with path.open(newline="") as source:
        rows = list(csv.DictReader(source))
    row = next(r for r in rows if r["case_id"] == case_id and "T10:05:" in r["collected_at"])
    row["ethanol_mole_fraction"] = value
    with path.open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    if accepted:
        validate(fixture_copy)
    else:
        with pytest.raises(ValueError, match="eligible assay"):
            validate(fixture_copy)


def test_duplicate_latest_timestamp_from_disk(fixture_copy: Path) -> None:
    path = fixture_copy / "telemetry.csv"
    path.write_text(path.read_text().replace("2026-04-07T10:25:00Z", "2026-04-07T10:30:00Z"))
    with pytest.raises(ValueError, match="ambiguous latest"):
        validate(fixture_copy)
