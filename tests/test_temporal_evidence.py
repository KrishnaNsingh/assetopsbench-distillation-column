from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from scripts.fixture_schema import DATA
from scripts.validate_fixtures import (
    Row,
    checked_channel,
    eligible_assay,
    latest_snapshot,
    read_table,
    supported_discrepancy,
)

START = datetime(2026, 4, 9, 10, tzinfo=UTC)
END = START + timedelta(minutes=30)
CUTOFF = START + timedelta(minutes=45)
ALARM = dict(asset_id="DC-01", case_id="S-17", start_at=START, end_at=END)


@pytest.mark.parametrize(
    ("collection", "report", "availability", "eligible"),
    [
        (-1, 25, 28, False),
        (0, 35, 40, True),
        (30, 35, 45, True),
        (31, 35, 40, False),
        (10, 45, 45, True),
        (10, 46, 46, False),
        (10, 35, 46, False),
        (10, 9, 20, False),
        (10, 25, 24, False),
    ],
)
def test_two_lab_clocks(collection: int, report: int, availability: int, eligible: bool) -> None:
    row = dict(
        collected_at=START + timedelta(minutes=collection),
        reported_at=START + timedelta(minutes=report),
        available_at=START + timedelta(minutes=availability),
        valid=True,
        sampling_point_id="SP-01",
        asset_id="DC-01",
        case_id="S-17",
        stream="distillate",
    )
    assert eligible_assay(row, ALARM, CUTOFF, "SP-01") is eligible


@pytest.mark.parametrize(
    ("field", "invalid"),
    [
        ("valid", False),
        ("sampling_point_id", "SP-02"),
        ("asset_id", "DC-02"),
        ("case_id", "S-42"),
        ("stream", "bottoms"),
    ],
)
def test_lab_scope(field: str, invalid: object) -> None:
    row = next(
        r
        for r in read_table(DATA / "assays.csv")
        if r["case_id"] == "S-17" and r["collected_at"] >= START
    )
    assert eligible_assay(row, ALARM, CUTOFF, "SP-01")
    assert not eligible_assay(dict(row, **{field: invalid}), ALARM, CUTOFF, "SP-01")


def test_latest_telemetry_selection() -> None:
    rows = read_table(DATA / "telemetry.csv")
    selected = latest_snapshot(list(reversed(rows)), ALARM, CUTOFF)
    assert selected["measured_at"] == END
    with pytest.raises(ValueError, match="ambiguous"):
        latest_snapshot([selected, dict(selected)], ALARM, CUTOFF)
    for changed in (
        dict(selected, available_at=CUTOFF + timedelta(seconds=1)),
        dict(selected, valid=False),
    ):
        previous = latest_snapshot([changed if r == selected else r for r in rows], ALARM, CUTOFF)
        assert previous["measured_at"] == END - timedelta(minutes=5)
    with pytest.raises(ValueError, match="no eligible"):
        latest_snapshot([], ALARM, CUTOFF)


def test_independent_meter_comparison() -> None:
    check = next(r for r in read_table(DATA / "instrument_checks.csv") if r["case_id"] == "S-17")
    snapshot = latest_snapshot(read_table(DATA / "telemetry.csv"), ALARM, CUTOFF)
    assert checked_channel(check, snapshot) == "bottoms_kmol_h"
    assert supported_discrepancy(check, ALARM, CUTOFF)
    assert not supported_discrepancy(
        dict(check, available_at=CUTOFF + timedelta(seconds=1)), ALARM, CUTOFF
    )
    at_limit: Row = dict(
        check, reference_rate_kmol_h=check["observed_rate_kmol_h"] + Decimal("0.5")
    )
    assert not supported_discrepancy(at_limit, ALARM, CUTOFF)
    with pytest.raises(ValueError, match="association"):
        checked_channel(dict(check, meter_id="FT-101"), snapshot)
