"""Build revision 1 of the synthetic DC-01 evidence. Run as python -m scripts.generate_fixtures."""

import argparse
import csv
import hashlib
import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from .fixture_schema import CHANNELS, DATA, TABLES
from .validate_fixtures import FixtureError, validate


def identifier(label: str) -> str:
    return "E-" + hashlib.sha256(label.encode("ascii")).hexdigest()[:10]


def stamp(time: datetime) -> str:
    return time.isoformat(timespec="seconds").replace("+00:00", "Z")


def build(directory: Path) -> None:
    tables: dict[str, list[dict[str, Any]]] = {name: [] for name in TABLES}
    issued = datetime(2026, 4, 1, tzinfo=UTC)

    def record(table: str, label: str, available: datetime, **values: Any) -> str:
        eid = identifier(label)
        tables[table].append(
            dict(
                evidence_id=eid,
                asset_id="DC-01",
                available_at=stamp(available),
                synthetic=True,
                **values,
            )
        )
        return eid

    asset = record(
        "assets.json",
        "registry",
        issued,
        asset_type="continuous ethanol-water distillation column",
        process_description="One feed, overhead distillate and bottoms. Steady molar throughput, negligible holdup change, total condenser and no side streams.",
        sampling_point_id="SP-01",
        dataset_revision="1.0",
        tags={k: {"id": tag, "unit": unit} for k, (tag, unit, _, _) in CHANNELS.items()},
    )
    spec = record(
        "specifications.json",
        "product",
        issued,
        effective_from=stamp(issued),
        stream="distillate",
        minimum_ethanol_mole_fraction=0.85,
        purity_unit="mole fraction",
    )
    policy = record(
        "flow_policies.json",
        "accounting",
        issued,
        effective_from=stamp(issued),
        tolerance_kmol_h=2.0,
        comparison_tolerance_kmol_h=0.001,
        selection="latest_valid_synchronized",
        flow_unit="kmol/h",
    )

    for case_id, day in (("S-17", 9), ("S-42", 7), ("S-68", 8)):
        start = datetime(2026, 4, day, 10, tzinfo=UTC)

        def at(minutes: int) -> datetime:
            return start + timedelta(minutes=minutes)

        def shift_record(table: str, label: str, minute: int, **values: Any) -> str:
            return record(table, f"{case_id}/{label}", at(minute), case_id=case_id, **values)

        predictions = {}
        for minute, prediction in ((-5, "0.861"), (0, "0.810"), (30, "0.813"), (35, "0.854")):
            predictions[minute] = shift_record(
                "predictions.csv",
                f"p/{minute}",
                minute,
                measured_at=stamp(at(minute)),
                predicted_ethanol_mole_fraction=prediction,
                source_model_id="REC-01",
            )
        alarm = shift_record(
            "alarms.json",
            "alarm",
            31,
            start_at=stamp(start),
            end_at=stamp(at(30)),
            prediction_id=predictions[0],
            alarm_type="low_predicted_purity",
        )
        shift_record(
            "cases.json",
            "shift",
            45,
            alarm_id=alarm,
            asset_record_id=asset,
            specification_id=spec,
            flow_policy_id=policy,
            decision_cutoff=stamp(at(45)),
        )

        # Construct a balanced operating point before simulating instrument readings.
        for index, minute in enumerate(range(-30, 46, 5)):
            delta = Decimal(("0.0", "0.2", "0.4", "0.2")[index % 4])
            distillate = Decimal("35.0") + delta
            balanced_bottoms = Decimal("65.0") + delta
            feed = distillate + balanced_bottoms
            observed_bottoms = balanced_bottoms - (1 if case_id == "S-42" else 5)
            reflux = Decimal("60.0") + delta
            rates = dict(
                feed_kmol_h=feed,
                distillate_kmol_h=distillate,
                bottoms_kmol_h=observed_bottoms,
                reflux_kmol_h=reflux,
                vapor_kmol_h=reflux + distillate,
            )
            snapshot = shift_record(
                "telemetry.csv",
                f"t/{minute}",
                minute,
                measured_at=stamp(at(minute)),
                valid=True,
                pressure_bar_abs="1.02",
                top_temperature_c="79.4",
                **rates,
            )
            if minute == 30:
                # Separate synthetic transfer-standard readings at the check instant.
                # Neither comparison value is inferred from the displayed flow residual.
                checking_bottoms = case_id == "S-17"
                shift_record(
                    "instrument_checks.csv",
                    "comparison",
                    38,
                    measured_at=stamp(at(minute)),
                    telemetry_id=snapshot,
                    meter_id="FT-103" if checking_bottoms else "FT-104",
                    method="independent_transfer_standard",
                    valid=True,
                    observed_rate_kmol_h=observed_bottoms if checking_bottoms else reflux,
                    reference_rate_kmol_h="65.2" if checking_bottoms else "60.1",
                    allowable_difference_kmol_h="0.5",
                    measurement_unit="kmol/h",
                )

        for label, collection, report, available, purity in (
            ("lab/1", -30, -10, -8, "0.870"),
            (
                "lab/2",
                -5 if case_id == "S-68" else 5,
                25,
                28,
                "0.820" if case_id == "S-42" else "0.890",
            ),
        ):
            shift_record(
                "assays.csv",
                label,
                available,
                collected_at=stamp(at(collection)),
                reported_at=stamp(at(report)),
                stream="distillate",
                sampling_point_id="SP-01",
                valid=True,
                ethanol_mole_fraction=purity,
            )

    for name, rows in tables.items():
        path = directory / name
        if path.suffix == ".json":
            path.write_text(
                json.dumps(rows, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                encoding="utf-8",
                newline="\n",
            )
        else:
            with path.open("w", encoding="utf-8", newline="") as output:
                writer = csv.DictWriter(output, fieldnames=list(TABLES[name]), lineterminator="\n")
                writer.writeheader()
                for row in rows:
                    writer.writerow(
                        {k: str(v).lower() if type(v) is bool else v for k, v in row.items()}
                    )


def matches(directory: Path, generated: Path) -> bool:
    return (
        directory.is_dir()
        and {p.name for p in directory.iterdir()} == TABLES.keys()
        and all(
            (directory / name).is_file()
            and (directory / name).read_bytes() == (generated / name).read_bytes()
            for name in TABLES
        )
    )


def generate(directory: Path, *, check: bool = False) -> None:
    directory = directory.absolute()
    if check and not directory.is_dir():
        raise FixtureError(f"missing fixture: {directory}")
    directory.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory.parent, prefix=".fixture-") as staging:
        generated = Path(staging) / "data"
        generated.mkdir()
        build(generated)
        validate(generated)
        if matches(directory, generated):
            return
        if check:
            raise FixtureError("fixture differs from generated bytes or file set")
        if directory.exists():
            if not directory.is_dir() or any(directory.iterdir()) or directory.is_symlink():
                raise FixtureError(
                    "destination contains different files; select a fresh --output directory"
                )
            directory.rmdir()  # Windows requires an absent destination for a directory rename.
        generated.rename(directory)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DATA)
    parser.add_argument("--check", action="store_true", help="compare without publishing")
    args = parser.parse_args()
    try:
        generate(args.output, check=args.check)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Generation failed: {exc}\n")
    print(f"{'Verified' if args.check else 'Ready'}: {args.output}")


if __name__ == "__main__":
    main()
