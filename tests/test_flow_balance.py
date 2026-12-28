from decimal import Decimal

import pytest

from scripts.validate_fixtures import flow_gap, within_tolerance


@pytest.mark.parametrize(
    ("f", "d", "b", "gap", "balanced"),
    [
        ("100", "35", "65", "0", True),
        ("100", "35", "64", "1", True),
        ("100", "35", "63", "2", True),
        ("100", "35", "62.9999", "2.0001", False),
        ("100", "35", "67", "2", True),
        ("110", "30", "80", "0", True),
    ],
)
def test_physical_boundary(f: str, d: str, b: str, gap: str, balanced: bool) -> None:
    residual = flow_gap(Decimal(f), Decimal(d), Decimal(b))
    assert residual == Decimal(gap)
    assert within_tolerance(residual, Decimal("2.0")) is balanced


@pytest.mark.parametrize("bad", ["-0.1", "Infinity", "-Infinity", "NaN"])
@pytest.mark.parametrize("index", [0, 1, 2])
def test_invalid_flow(bad: str, index: int) -> None:
    rates = [Decimal(100), Decimal(35), Decimal(65)]
    rates[index] = Decimal(bad)
    with pytest.raises(ValueError, match="invalid flow"):
        flow_gap(*rates)
