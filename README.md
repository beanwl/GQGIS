# GQGIS

Production-style QGIS samples focused on utility GIS, data quality, and decision-ready mapping.

This repository is designed as a portfolio-ready showcase for geo workflows that mirror real
enterprise needs: outage prioritization, right-of-way risk screening, and automated data QA.

## Sample Projects

### 1) Utility Outage Prioritization

Path: `samples/01_utility_outage_prioritization`

- Uses PyQGIS processing pipelines to score feeder risk from outage history and critical customers
- Produces a ranked layer for operations planning and weekly prioritization meetings
- Demonstrates utility-domain logic that translates to OMS/ADMS-facing GIS environments

### 2) Right-of-Way Vegetation + Flood Risk

Path: `samples/02_right_of_way_risk`

- Blends ROW corridors with vegetation polygons and flood-risk zones
- Builds a composite risk score and auto-applies graduated symbology
- Demonstrates inspection targeting and preventive maintenance workflows

### 3) Enterprise Data Quality Audit Toolkit

Path: `samples/03_data_quality_audit`

- Standalone Python QA utility for GeoJSON datasets
- Validates schema coverage, null rates, duplicate IDs, and geometry type consistency
- Exports a markdown report that can be dropped into review decks or governance docs

## Shared Synthetic Data

Path: `samples/00_shared_data`

All sample datasets are synthetic and safe to publish. They mimic utility network structures without
including proprietary or customer-sensitive information.

## Quick Start

1. Open QGIS (recommended: 3.34+).
2. Load data from `samples/00_shared_data`.
3. Open the QGIS Python Console.
4. Paste and run scripts from each sample's `pyqgis` folder.
5. Review output layers and tweak weights to fit your own use case.

## Why This Repo Exists

These examples highlight practical GIS leadership patterns:

- translating business needs into geospatial scoring logic
- automating repeatable analysis pipelines
- creating transparent, auditable outputs for stakeholder decisions