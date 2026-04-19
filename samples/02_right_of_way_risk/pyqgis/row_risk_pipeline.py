"""
Sample 02: Right-of-Way Vegetation + Flood Risk

Run inside QGIS Python Console.
Adjust INPUT_DIR and OUTPUT_DIR before execution.
"""

from pathlib import Path

from PyQt5.QtGui import QColor
from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsGraduatedSymbolRenderer,
    QgsProject,
    QgsRendererRange,
    QgsSymbol,
    QgsVectorFileWriter,
    QgsVectorLayer,
)

import processing


INPUT_DIR = Path(r"C:\path\to\GQGIS\samples\00_shared_data")
OUTPUT_DIR = Path(r"C:\path\to\GQGIS\samples\02_right_of_way_risk\outputs")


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


def apply_risk_style(layer: QgsVectorLayer) -> None:
    ranges = []
    bins = [
        (0, 25, "Low"),
        (25, 50, "Moderate"),
        (50, 75, "High"),
        (75, 1000, "Critical"),
    ]
    colors = ["#66c2a5", "#ffd166", "#f4a261", "#d62828"]

    for (lower, upper, label), color in zip(bins, colors):
        symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        symbol.setColor(QColor(color))
        ranges.append(QgsRendererRange(lower, upper, symbol, label))

    renderer = QgsGraduatedSymbolRenderer("row_risk_score", ranges)
    renderer.setMode(QgsGraduatedSymbolRenderer.Custom)
    layer.setRenderer(renderer)
    layer.triggerRepaint()


def main() -> None:
    rows = load_layer(INPUT_DIR / "row_segments.geojson", "row_segments")
    vegetation = load_layer(INPUT_DIR / "vegetation_polygons.geojson", "vegetation")
    flood = load_layer(INPUT_DIR / "flood_zones.geojson", "flood_zones")

    metric_crs = QgsCoordinateReferenceSystem("EPSG:3857")

    rows_metric = processing.run(
        "native:reprojectlayer",
        {"INPUT": rows, "TARGET_CRS": metric_crs, "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]
    vegetation_metric = processing.run(
        "native:reprojectlayer",
        {"INPUT": vegetation, "TARGET_CRS": metric_crs, "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]
    flood_metric = processing.run(
        "native:reprojectlayer",
        {"INPUT": flood, "TARGET_CRS": metric_crs, "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]

    row_buffer = processing.run(
        "native:buffer",
        {
            "INPUT": rows_metric,
            "DISTANCE": 60,
            "SEGMENTS": 8,
            "END_CAP_STYLE": 0,
            "JOIN_STYLE": 0,
            "MITER_LIMIT": 2,
            "DISSOLVE": False,
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    with_vegetation = processing.run(
        "qgis:joinbylocationsummary",
        {
            "INPUT": row_buffer,
            "JOIN": vegetation_metric,
            "PREDICATE": [0],
            "JOIN_FIELDS": ["veg_density", "canopy_m"],
            "SUMMARIES": [6],  # mean
            "DISCARD_NONMATCHING": False,
            "PREFIX": "veg_",
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    with_flood = processing.run(
        "qgis:joinbylocationsummary",
        {
            "INPUT": with_vegetation,
            "JOIN": flood_metric,
            "PREDICATE": [0],
            "JOIN_FIELDS": ["flood_weight"],
            "SUMMARIES": [6],  # mean
            "DISCARD_NONMATCHING": False,
            "PREFIX": "fld_",
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    scored = processing.run(
        "native:fieldcalculator",
        {
            "INPUT": with_flood,
            "FIELD_NAME": "row_risk_score",
            "FIELD_TYPE": 0,
            "FIELD_LENGTH": 12,
            "FIELD_PRECISION": 3,
            "FORMULA": """
(
    coalesce("veg_veg_density_mean", 0) * 100 * 0.35
    + coalesce("veg_canopy_m_mean", 0) * 0.25
    + coalesce("fld_flood_weight_mean", 0) * 100 * 0.40
)
            """,
            "OUTPUT": "TEMPORARY_OUTPUT",
        },
    )["OUTPUT"]

    scored_wgs84 = processing.run(
        "native:reprojectlayer",
        {"INPUT": scored, "TARGET_CRS": QgsCoordinateReferenceSystem("EPSG:4326"), "OUTPUT": "TEMPORARY_OUTPUT"},
    )["OUTPUT"]

    apply_risk_style(scored_wgs84)
    save_geojson(scored_wgs84, OUTPUT_DIR / "row_risk_scored.geojson")

    QgsProject.instance().addMapLayer(scored_wgs84)
    print("Done: ROW risk scoring complete.")


main()
