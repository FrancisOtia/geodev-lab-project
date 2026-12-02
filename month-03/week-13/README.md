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
uv run month-03/week-13/my_batch.py


## Batch Processing Results

The batch processing workflow successfully processed 50 health facilities across 13 wards in Ogbia LGA. All ward-level processing tasks completed successfully, with a recorded processing time of 2.69 seconds per ward.

| source_file | ward | facility_count | status | processing_time_seconds |
|---|---|---:|---|---:|
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Ayama-Ward 4 | 3 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Emeyal-Ward 7 | 4 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Imiringi-Ward 8 | 5 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Kolo-Ward 9 | 4 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Ogbia-Ward 1 | 3 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Okodi-Ward 5 | 3 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Ologi-Ward 3 | 4 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Oloibiri-Ward 10 | 1 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Opume-Ward 11 | 2 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Otakeme-Ward 12 | 5 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Otuasega-Ward 6 | 4 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Otuabula-II-Ward 13 | 7 | done | 2.69 |
| GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg | Otuokpoti-Ward 2 | 5 | done | 2.69 |
| **ALL DATASETS** | **TOTAL** | **50** | **completed** | |

## What the results shows
Otuabula-II Ward 13 recorded the highest number of health facilities (7), while Oloibiri Ward 10 recorded the lowest (1).
The average number of health facilities across the 13 wards was approximately 3.85 per ward.

## What failed and how I fixed it
- First run: Imiringi failed because the expected fields (ward_standard and lga_standard) were actually named as ward_name and lga so there was no match.
- Second run: Updated the Python code to recognize ward_name and lga, skipped the 12 existing outputs, and successfully processed Imiringi.