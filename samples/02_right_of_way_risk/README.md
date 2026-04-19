## Sample 02 - Right-of-Way Vegetation + Flood Risk (PyQGIS)

This sample identifies right-of-way (ROW) segments with the highest combined risk from nearby
vegetation and flood exposure.

### Use Case

Utilities can use this workflow to:

- prioritize patrols and trimming crews
- focus budget on high-risk corridors
- communicate maintenance priorities with operations and leadership

### Inputs

From `../00_shared_data`:

- `row_segments.geojson`
- `vegetation_polygons.geojson`
- `flood_zones.geojson`

### Outputs

- `row_risk_scored.geojson` with risk metrics and composite score
- QGIS graduated styling based on `row_risk_score`

### Composite Score

- vegetation pressure (`veg_density` and `canopy_m`) -> 60%
- flood exposure (`flood_weight`) -> 40%

### Run

1. Open QGIS Python Console.
2. Set `INPUT_DIR` and `OUTPUT_DIR` in `pyqgis/row_risk_pipeline.py`.
3. Run the script.
4. Review symbolized segments and adjust weights as needed.
