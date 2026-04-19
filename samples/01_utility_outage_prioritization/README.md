## Sample 01 - Utility Outage Prioritization (PyQGIS)

This sample builds a reproducible prioritization model for electric feeders using outage history,
critical customer proximity, and feeder characteristics.

### Why It Matters

Operations teams need a defensible way to answer:

- Which feeders should be inspected first this week?
- Where do outage impacts overlap with critical facilities?
- Which circuits carry high customer counts and high incident severity?

### Inputs

From `../00_shared_data`:

- `feeders.geojson`
- `outages_last_30_days.geojson`
- `critical_customers.geojson`

### Outputs

- `feeders_with_scores.geojson`: feeder-level prioritization scores
- `priority_hotspots.geojson`: event-level concentration points

### Scoring Logic

Final `priority_score` per feeder:

- 40% outage customer impact
- 25% outage duration severity
- 25% critical customer overlap
- 10% feeder voltage/customer scale factor

### Run

1. Open QGIS and load the three input layers.
2. Open Python Console.
3. Edit path constants in `pyqgis/outage_priority_pipeline.py`.
4. Run the script.
5. Symbolize `priority_score` with 5-class graduated colors.
