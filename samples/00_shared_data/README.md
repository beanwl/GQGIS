## Shared Synthetic GIS Data

This folder contains lightweight mock utility datasets used by all sample projects.

### Files

- `feeders.geojson`: distribution feeder centerlines with customer counts
- `critical_customers.geojson`: hospitals, schools, and emergency facilities
- `outages_last_30_days.geojson`: incident points with outage duration and impact
- `row_segments.geojson`: transmission/distribution right-of-way segments
- `vegetation_polygons.geojson`: vegetation density polygons for ROW screening
- `flood_zones.geojson`: flood exposure polygons for resiliency prioritization

### Notes

- Coordinates use EPSG:4326 (WGS84).
- Values are intentionally realistic but fully synthetic.
- Safe for demos, interviews, and public repositories.
