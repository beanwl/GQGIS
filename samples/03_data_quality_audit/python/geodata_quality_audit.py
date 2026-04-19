"""
Sample 03: Enterprise Data Quality Audit Toolkit

Usage:
  python geodata_quality_audit.py --input ../../00_shared_data/feeders.geojson \
    --id-field feeder_id \
    --required feeder_id voltage_kv customers district \
    --expected-geometry LineString
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run QA checks on a GeoJSON file.")
    parser.add_argument("--input", required=True, help="Path to source GeoJSON")
    parser.add_argument("--id-field", required=True, help="Primary identifier field")
    parser.add_argument(
        "--required",
        nargs="*",
        default=[],
        help="Required attribute fields that should exist and be populated",
    )
    parser.add_argument(
        "--expected-geometry",
        default=None,
        help="Expected geometry type (e.g., Point, LineString, Polygon)",
    )
    parser.add_argument(
        "--output",
        default="samples/03_data_quality_audit/output/qa_report.md",
        help="Markdown output report path",
    )
    return parser.parse_args()


def load_geojson(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def is_blank(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def run_quality_checks(
    features: list[dict[str, Any]],
    id_field: str,
    required_fields: list[str],
    expected_geometry: str | None,
) -> dict[str, Any]:
    feature_count = len(features)
    property_union = set()
    geometry_counter: Counter[str] = Counter()
    null_counts: Counter[str] = Counter()
    id_counter: Counter[str] = Counter()

    for feature in features:
        properties = feature.get("properties", {}) or {}
        geometry = feature.get("geometry", {}) or {}
        geometry_type = geometry.get("type", "MISSING")
        geometry_counter[str(geometry_type)] += 1

        property_union.update(properties.keys())

        for field in required_fields:
            if field not in properties or is_blank(properties.get(field)):
                null_counts[field] += 1

        identifier = properties.get(id_field)
        if not is_blank(identifier):
            id_counter[str(identifier)] += 1

    duplicate_ids = sorted([identifier for identifier, count in id_counter.items() if count > 1])
    missing_required_fields = sorted([field for field in required_fields if field not in property_union])

    geometry_status = "pass"
    if expected_geometry is not None:
        invalid_types = [g for g in geometry_counter if g != expected_geometry]
        if invalid_types:
            geometry_status = "fail"

    return {
        "feature_count": feature_count,
        "available_fields": sorted(property_union),
        "missing_required_fields": missing_required_fields,
        "null_counts": dict(null_counts),
        "duplicate_ids": duplicate_ids,
        "geometry_counter": dict(geometry_counter),
        "geometry_status": geometry_status,
        "expected_geometry": expected_geometry,
    }


def build_report(input_path: Path, checks: dict[str, Any], id_field: str, required_fields: list[str]) -> str:
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    null_lines = "\n".join(
        [f"- `{field}`: {count}" for field, count in sorted(checks["null_counts"].items())]
    ) or "- none"
    duplicate_lines = "\n".join([f"- `{identifier}`" for identifier in checks["duplicate_ids"]]) or "- none"
    geometry_lines = "\n".join(
        [f"- `{gtype}`: {count}" for gtype, count in sorted(checks["geometry_counter"].items())]
    ) or "- none"
    missing_fields_lines = (
        "\n".join([f"- `{field}`" for field in checks["missing_required_fields"]]) or "- none"
    )

    return f"""# GeoJSON QA Report

- Generated: {generated_at}
- Source: `{input_path}`
- Feature count: **{checks["feature_count"]}**
- ID field: `{id_field}`
- Required fields: {", ".join([f"`{field}`" for field in required_fields]) if required_fields else "none"}

## Schema

### Available Fields

{", ".join([f"`{field}`" for field in checks["available_fields"]]) if checks["available_fields"] else "none"}

### Missing Required Fields

{missing_fields_lines}

## Data Completeness

### Null or Blank Values (required fields)

{null_lines}

## Duplicate ID Check

{duplicate_lines}

## Geometry Consistency

- Expected geometry: `{checks["expected_geometry"]}`  
- Status: **{checks["geometry_status"]}**

### Geometry Type Counts

{geometry_lines}
"""


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    payload = load_geojson(input_path)
    features = payload.get("features", [])

    if not isinstance(features, list):
        raise ValueError("Invalid GeoJSON: 'features' must be a list")

    checks = run_quality_checks(
        features=features,
        id_field=args.id_field,
        required_fields=args.required,
        expected_geometry=args.expected_geometry,
    )

    report = build_report(
        input_path=input_path,
        checks=checks,
        id_field=args.id_field,
        required_fields=args.required,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(f"QA report written to: {output_path}")


if __name__ == "__main__":
    main()
