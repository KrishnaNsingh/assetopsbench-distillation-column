"""Development-only variants for the revision 1.0 engineering audit."""

import csv
import shutil
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from scripts.fixture_schema import DATA
from scripts.validate_fixtures import (
    FixtureError,
    checked_channel,
    eligible_assay,
    flow_gap,
    latest_snapshot,
    read_table,
    supported_discrepancy,
    validate,
    within_tolerance,
)

START = datetime(2026, 5, 1, 10, tzinfo=UTC)
END = START + timedelta(minutes=30)
CUTOFF = END + timedelta(minutes=15)
SCOPE = {"asset_id": "audit-column", "case_id": "audit-shift"}
ALARM = dict(SCOPE, start_at=START, end_at=END)


def assay(collected: datetime, reported: datetime, available: datetime, purity: str) -> dict:
    return dict(
        SCOPE,
        collected_at=collected,
        reported_at=reported,
        available_at=available,
        valid=True,
        stream="distillate",
        sampling_point_id="audit-point",
        ethanol_mole_fraction=Decimal(purity),
    )


@pytest.mark.parametrize(
    ("bottoms", "purity", "balanced", "meets_spec"),
    [
        ("65.0", "0.850001", True, True),
        ("60.0", "0.849999", False, False),
        ("63.0", "0.850000", True, True),
    ],
)
def test_flow_and_assay_are_independent(
    bottoms: str, purity: str, balanced: bool, meets_spec: bool
) -> None:
    baseline = read_table(DATA / "telemetry.csv")[0]
    row = {
        **baseline,
        **SCOPE,
        "measured_at": END,
        "available_at": END,
        "bottoms_kmol_h": Decimal(bottoms),
    }
    selected = latest_snapshot([row], ALARM, CUTOFF)
    gap = flow_gap(
        selected["feed_kmol_h"], selected["distillate_kmol_h"], selected["bottoms_kmol_h"]
    )
    (policy,) = read_table(DATA / "flow_policies.json")
    assert within_tolerance(gap, policy["tolerance_kmol_h"]) is balanced
    lab = assay(START, END, CUTOFF, purity)
    (specification,) = read_table(DATA / "specifications.json")
    assert eligible_assay(lab, ALARM, CUTOFF, "audit-point")
    assert (
        lab["ethanol_mole_fraction"] >= specification["minimum_ethanol_mole_fraction"]
    ) is meets_spec


@pytest.mark.parametrize(
    ("collected", "reported", "available", "ok"),
    [
        (-1, 600, 601, False),
        (1801, 1801, 1801, False),
        (1800, 2700, 2700, True),
        (600, 2701, 2701, False),
        (600, 2600, 2701, False),
    ],
)
def test_lab_event_and_release_to_the_second(
    collected: int, reported: int, available: int, ok: bool
) -> None:
    record = assay(
        *(START + timedelta(seconds=s) for s in (collected, reported, available)), "0.890"
    )
    assert eligible_assay(record, ALARM, CUTOFF, "audit-point") is ok


@pytest.mark.parametrize(
    ("difference", "asset", "unit", "supported"),
    [
        ("0.499999", "audit-column", "kmol/h", False),
        ("0.500000", "audit-column", "kmol/h", False),
        ("0.500001", "audit-column", "kmol/h", True),
        ("1.2", "another-column", "kmol/h", False),
        ("1.2", "audit-column", "mol/h", False),
    ],
)
def test_meter_needs_scope_units_and_discrepancy(
    difference: str, asset: str, unit: str, supported: bool
) -> None:
    snapshot = dict(
        SCOPE,
        evidence_id="local-snapshot",
        measured_at=END,
        valid=True,
        bottoms_kmol_h=Decimal("60"),
    )
    check = dict(
        SCOPE,
        telemetry_id=snapshot["evidence_id"],
        meter_id="FT-103",
        valid=True,
        measured_at=END,
        available_at=CUTOFF,
        observed_rate_kmol_h=Decimal("60"),
        reference_rate_kmol_h=Decimal("60") + Decimal(difference),
        allowable_difference_kmol_h=Decimal("0.5"),
        method="independent_transfer_standard",
        measurement_unit=unit,
    )
    check["asset_id"] = asset
    if asset == snapshot["asset_id"] and unit == "kmol/h":
        assert checked_channel(check, snapshot) == "bottoms_kmol_h"
    assert supported_discrepancy(check, ALARM, CUTOFF) is supported


def test_declared_numeric_tolerance_is_separate_from_physical_limit() -> None:
    (policy,) = read_table(DATA / "flow_policies.json")
    physical = policy["tolerance_kmol_h"]
    numerical = policy["comparison_tolerance_kmol_h"]
    assert physical == Decimal("2.0") and numerical == Decimal("0.001")
    for difference, accepted in (("0.000999", True), ("0.001000", True), ("0.001001", False)):
        delta = Decimal(difference)
        assert within_tolerance(delta, numerical) is accepted
        assert not within_tolerance(physical + delta, physical)


@pytest.mark.parametrize(
    ("table", "defect", "message"),
    [
        ("predictions.csv", "missing pre-alarm records", "coverage"),
        ("instrument_checks.csv", "changed tolerance", "tolerance"),
        ("assays.csv", "conflicting eligible assays", "eligible assay"),
    ],
)
def test_reviewed_snapshot_contract(tmp_path: Path, table: str, defect: str, message: str) -> None:
    directory = Path(shutil.copytree(DATA, tmp_path / "data"))
    path = directory / table
    with path.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    if defect == "missing pre-alarm records":
        rows = [r for r in rows if "T09:55:" not in r["measured_at"]]
    elif defect == "changed tolerance":
        rows[0]["allowable_difference_kmol_h"] = "0.6"
    else:
        # Move a historical in-spec assay into the same window as a valid low assay.
        historical = next(
            r for r in rows if r["case_id"] == "S-42" and "T09:30:" in r["collected_at"]
        )
        historical.update(
            collected_at="2026-04-07T10:00:00Z",
            reported_at="2026-04-07T10:20:00Z",
            available_at="2026-04-07T10:21:00Z",
        )
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(FixtureError, match=message):
        validate(directory)
