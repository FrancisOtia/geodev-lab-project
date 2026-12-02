# Francis Otia, Pod 12 
---
# My GeoDev Lab Africa project
---
Which settlements in Ogbia L.G.A., Bayelsa State, Nigeria sit in low-lying land within 200 metres of a watercourse?

Built over twelve months (From September 2026 - August 2027) with GeoDev Lab Africa, Cohort One.

### Kindly see the Project-brief.md for more details

## What we covered in Month 1
- [Week 1: Project-brief](Project-brief.md)
- [Week 2: Data-notes](data-notes.md)
- [Week 3: Data-preparation](data-preparation.md)
- [Week 4: month-1-summary](month-1-summary.md)

## Study Area Map
![Ogbia Ward Boundaries](img/Ogbia-wards.png)

## Month 2: Development environment and early python
- Week 5: Set up PYTHON, VS Code and the terminal. `hello.py` runs
- cat shows a file content e.g. `cat hello.py`
- cp copies a file e.g `cp hello.py hello_copy.py`
- mv renames a file e.g. `mv hello_copy.py renamed.py`
- Week 6: set up the project with uv and added pandas. Check.py prints the pandas version.
- The lock file is longer than my list of packages because I installed requests with `uv  add requests`
- Week 7: analyse.py reads wards.csv, converts each area and classifies each ward.
- Week 8: inspect_data.py summarises areas and elevations in my settlement_extent.csv for Ogbia LGA, Bayelsa State.
- Week 9: Summary.py runs with column selection, value cleaning, statistics calculation, and result storage for my area_sqm and elevation_mean_m fields.

### Month 2 Reflection
- The capstone shows how my month one values in the attribute table matches with the results I got from Python e.g 1066 records for the settlements etc
- This shows how the values I read by clicking in my attribute table in QGIS can be automated with a script in Python
- The values also matches with the previous exercise which is inspect_data.py 
- This file summary.py only refactored what was in inspect_data.py to create a cleaner code with small functions


## Month 3: Geospatial Python and automation
- Week 10: GeoPandas. Loaded, checked, joined and mapped my settlemnt layer in code.
- Week 11: CRS checks and spatial operations
- Week 12: Raster inspection, NDVI and zonal statistics
- Week 13: Batch convert LGA health facility files with logging