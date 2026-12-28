"""On-disk schemas for revision 1. JSON uses native types; CSV uses literal text."""

from pathlib import Path

DATA = (
    Path(__file__).resolve().parents[1]
    / "tasks/condition-monitoring/ethanol-purity-alarm/environment/data"
)
BASE = dict(evidence_id="id", asset_id="text", available_at="time", synthetic="bool")
SHIFT = dict(BASE, case_id="text")
CHANNELS = {
    "feed_kmol_h": ("FT-101", "kmol/h", 90, 110),
    "distillate_kmol_h": ("FT-102", "kmol/h", 30, 45),
    "bottoms_kmol_h": ("FT-103", "kmol/h", 50, 80),
    "reflux_kmol_h": ("FT-104", "kmol/h", 45, 90),
    "vapor_kmol_h": ("FT-105", "kmol/h", 75, 135),
    "pressure_bar_abs": ("PT-101", "bar absolute", 1, 1.15),
    "top_temperature_c": ("TT-101", "degC", 78, 85),
}
TABLES = {
    "assets.json": dict(
        BASE,
        asset_type="text",
        process_description="text",
        sampling_point_id="text",
        tags="tags",
        dataset_revision="text",
    ),
    "specifications.json": dict(
        BASE,
        effective_from="time",
        stream="text",
        minimum_ethanol_mole_fraction="fraction",
        purity_unit="text",
    ),
    "flow_policies.json": dict(
        BASE,
        effective_from="time",
        tolerance_kmol_h="decimal",
        comparison_tolerance_kmol_h="decimal",
        selection="text",
        flow_unit="text",
    ),
    "cases.json": dict(
        SHIFT,
        alarm_id="id",
        asset_record_id="id",
        specification_id="id",
        flow_policy_id="id",
        decision_cutoff="time",
    ),
    "alarms.json": dict(
        SHIFT, start_at="time", end_at="time", prediction_id="id", alarm_type="text"
    ),
    "telemetry.csv": dict(
        SHIFT, measured_at="time", valid="bool", **dict.fromkeys(CHANNELS, "decimal")
    ),
    "predictions.csv": dict(
        SHIFT,
        measured_at="time",
        predicted_ethanol_mole_fraction="fraction",
        source_model_id="text",
    ),
    "assays.csv": dict(
        SHIFT,
        collected_at="time",
        reported_at="time",
        stream="text",
        sampling_point_id="text",
        valid="bool",
        ethanol_mole_fraction="fraction",
    ),
    "instrument_checks.csv": dict(
        SHIFT,
        measured_at="time",
        telemetry_id="id",
        meter_id="text",
        method="text",
        valid="bool",
        observed_rate_kmol_h="decimal",
        reference_rate_kmol_h="decimal",
        allowable_difference_kmol_h="decimal",
        measurement_unit="text",
    ),
}
