"""
Sample 01: Utility Outage Prioritization

Run inside QGIS Python Console.
Adjust INPUT_DIR and OUTPUT_DIR before execution.
"""

from pathlib import Path

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsProject,
    QgsVectorFileWriter,
    QgsVectorLayer,
)

import processing


INPUT_DIR = Path(r"C:\path\to\GQGIS\samples\00_shared_data")
OUTPUT_DIR = Path(r"C:\path\to\GQGIS\samples\01_utility_outage_prioritization\outputs")


def load_layer(path: Path, name: str) -> QgsVectorLayer:
    layer = QgsVectorLayer(str(path), name, "ogr")
    if not layer.isValid():
        raise RuntimeError(f"Failed to load layer: {path}")
    return layer


def save_geojson(layer, target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    result = QgsVectorFileWriter.writeAsVectorFormat(
        layer,
        str(target_path),
        "UTF-8",
        layer.crs(),
        "GeoJSON",
    )
    if result[0] != QgsVectorFileWriter.NoError:
        raise RuntimeError(f"Unable to save {target_path}: {result}")


def main() -> None:
    feeders = load_layer(INPUT_DIR / "feeders.geojson", "feeders")
    outages = load_layer(INPUT_DIR / "outages_last_30_days.geojson", "outages")
    critical = load_layer(INPUT_DIR / "critical_customers.geojson", "critical_customers")

    metric_crs = QgsCoordinateReferenceSystem("EPSG:3857")

    feeders_metric = processing.run(
        "native:reprojectlayer",
        {"INPUT": feeders, "TARGET_CRS": metric_crs, "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]
    outages_metric = processing.run(
        "native:reprojectlayer",
        {"INPUT": outages, "TARGET_CRS": metric_crs, "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]
    critical_metric = processing.run(
        "native:reprojectlayer",
        {"INPUT": critical, "TARGET_CRS": metric_crs, "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]

    outage_buffer = processing.run(
        "native:buffer",
        {
            "INPUT": outages_metric,
            "DISTANCE": 300,
            "SEGMENTS": 8,
            "END_CAP_STYLE": 0,
            "JOIN_STYLE": 0,
            "MITER_LIMIT": 2,
            "DISSOLVE": False,
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    feeders_with_outages = processing.run(
        "qgis:joinbylocationsummary",
        {
            "INPUT": feeders_metric,
            "JOIN": outage_buffer,
            "PREDICATE": [0],  # intersects
            "JOIN_FIELDS": ["customers_impacted", "duration_min"],
            "SUMMARIES": [0, 5, 6],  # count, sum, mean
            "DISCARD_NONMATCHING": False,
            "PREFIX": "out_",
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    critical_buffer = processing.run(
        "native:buffer",
        {
            "INPUT": critical_metric,
            "DISTANCE": 500,
            "SEGMENTS": 8,
            "END_CAP_STYLE": 0,
            "JOIN_STYLE": 0,
            "MITER_LIMIT": 2,
            "DISSOLVE": False,
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    feeders_enriched = processing.run(
        "qgis:joinbylocationsummary",
        {
            "INPUT": feeders_with_outages,
            "JOIN": critical_buffer,
            "PREDICATE": [0],
            "JOIN_FIELDS": ["site_id"],
            "SUMMARIES": [0],  # count
            "DISCARD_NONMATCHING": False,
            "PREFIX": "crit_",
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    scored = processing.run(
        "native:fieldcalculator",
        {
            "INPUT": feeders_enriched,
            "FIELD_NAME": "priority_score",
            "FIELD_TYPE": 0,  # float
            "FIELD_LENGTH": 12,
            "FIELD_PRECISION": 3,
            "FORMULA": """
(
    coalesce("out_customers_impacted_sum", 0) * 0.40
    + coalesce("out_duration_min_mean", 0) * 0.25
    + coalesce("crit_site_id_count", 0) * 40 * 0.25
    + (
        CASE
            WHEN "voltage_kv" >= 69 THEN 30
            WHEN "voltage_kv" >= 34.5 THEN 20
            ELSE 10
        END
      ) * 0.10
)
            """,
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    clustered_outages = processing.run(
        "native:dbscanclustering",
        {
            "INPUT": outages_metric,
            "MIN_SIZE": 2,
            "EPS": 450,
            "FIELD_NAME": "cluster_id",
            "SIZE_FIELD_NAME": "cluster_sz",
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    scored_wgs84 = processing.run(
        "native:reprojectlayer",
        {"INPUT": scored, "TARGET_CRS": QgsCoordinateReferenceSystem("EPSG:4326"), "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]
    clusters_wgs84 = processing.run(
        "native:reprojectlayer",
        {
            "INPUT": clustered_outages,
            "TARGET_CRS": QgsCoordinateReferenceSystem("EPSG:4326"),
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    save_geojson(scored_wgs84, OUTPUT_DIR / "feeders_with_scores.geojson")
    save_geojson(clusters_wgs84, OUTPUT_DIR / "priority_hotspots.geojson")

    QgsProject.instance().addMapLayer(scored_wgs84)
    QgsProject.instance().addMapLayer(clusters_wgs84)

    print("Done: outage prioritization outputs created.")


main()
