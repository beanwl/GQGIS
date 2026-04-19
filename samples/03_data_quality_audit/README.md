## Sample 03 - Enterprise Data Quality Audit Toolkit

This sample provides a lightweight QA script for geospatial data governance and release readiness.
It is built to run in standard Python (no QGIS dependency required).

### What It Checks

- required fields present
- null/blank values by field
- duplicate IDs
- geometry type consistency
- feature count

### Input

Any GeoJSON file. By default, this sample points to:

- `../00_shared_data/feeders.geojson`

### Output

- markdown report at `samples/03_data_quality_audit/output/qa_report.md`

### Run

```bash
python samples/03_data_quality_audit/python/geodata_quality_audit.py ^
  --input samples/00_shared_data/feeders.geojson ^
  --id-field feeder_id ^
  --required feeder_id voltage_kv customers district ^
  --expected-geometry LineString
```

### Why It Is Useful

This pattern mirrors production GIS governance checkpoints before publishing data to enterprise
portals, web maps, and downstream integrations.
