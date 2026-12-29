"""Closed answer contract. Its JSON Schema export is the public operator specification."""

import json
from decimal import Decimal

MAX_BYTES = 65536
VERSION = "1.0"
TEXT = {"type": "string", "minLength": 1}


def closed(properties: dict) -> dict:
    return {
        "type": "object",
        "required": list(properties),
        "additionalProperties": False,
        "properties": properties,
    }


def choices(*labels: str) -> dict:
    return {"type": "string", "enum": list(labels)}


def citations(item: dict) -> dict:
    return {"type": "array", "uniqueItems": True, "items": item}


EXCLUSION = closed({"evidence_id": TEXT, "reason": {"const": "collected_before_alarm"}})
CASE = closed(
    {
        "case_id": TEXT,
        "asset_id": TEXT,
        "quality_status": choices("sample_below_spec", "sample_meets_spec", "unresolved"),
        "flow_gap_kmol_h": {"type": "number", "minimum": 0},
        "flow_balance_status": choices("within_tolerance", "outside_tolerance"),
        "suspected_meter_id": {"type": ["string", "null"], "minLength": 1},
        "evidence": closed(
            {
                group: citations(EXCLUSION if group == "excluded_assays" else TEXT)
                for group in ("asset", "context", "flow", "quality", "excluded_assays", "meter")
            }
        ),
        "recommended_action": choices(
            "investigate_process",
            "inspect_identified_meter",
            "verify_identified_meter",
            "collect_fresh_sample",
            "collect_fresh_sample_and_verify_flows",
            "continue_monitoring",
            "verify_flow_measurements",
        ),
    }
)
SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    **closed(
        {
            "schema_version": {"const": VERSION},
            "cases": {"type": "array", "minItems": 3, "maxItems": 3, "items": CASE},
        }
    ),
}


class SubmissionError(ValueError):
    """A bounded submission could not be parsed or violates its published contract."""


def check_shape(node: dict, value: object, path: str = "$") -> None:
    """Validate the small set of keywords used in the private fixed SCHEMA above."""
    kind = node.get("type")
    if "const" in node:
        valid = value == node["const"]
    elif kind == "object":
        valid = isinstance(value, dict) and value.keys() == node["properties"].keys()
        if valid:
            for key, child in node["properties"].items():
                check_shape(child, value[key], f"{path}.{key}")
    elif kind == "array":
        valid = isinstance(value, list) and node.get("minItems", 0) <= len(value) <= node.get(
            "maxItems", MAX_BYTES
        )
        if valid:
            seen = set()
            for i, element in enumerate(value):
                check_shape(node["items"], element, f"{path}[{i}]")
                if node.get("uniqueItems"):
                    key = element["evidence_id"] if isinstance(element, dict) else element
                    if key in seen:
                        raise SubmissionError(f"duplicate_citation at {path}")
                    seen.add(key)
    elif kind == "number":
        valid = type(value) in (Decimal, int) and value >= node["minimum"]
    elif kind == ["string", "null"]:
        valid = value is None or (isinstance(value, str) and len(value) >= node["minLength"])
    elif kind == "string":
        valid = isinstance(value, str) and len(value) >= node.get("minLength", 0)
        if valid and "enum" in node:
            valid = value in node["enum"]
    else:
        raise RuntimeError("unsupported private schema node")
    if not valid:
        raise SubmissionError(f"schema_violation at {path}")


if __name__ == "__main__":
    print(json.dumps(SCHEMA, indent=2))
