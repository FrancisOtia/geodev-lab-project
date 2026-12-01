# Month 03 – Week 13: My Batch Convert

## Overview
This exercise demonstrates automated GIS batch processing using Python and GeoPandas.

## What It Does
- Reprojects health facilities to EPSG:32632.
- Dissolves Ogbia ward boundaries for clipping.
- Clips nationwide health facilities to Ogbia LGA.
- Counts health facilities in each of the 13 wards.
- Generates a CSV summary of ward-level facility counts.

## How to Run
From the repository root, execute:

```bash
python month-03/week-13/my_batch.py