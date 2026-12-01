
"""
Batch process nationwide health facilities for Ogbia LGA.

Operations:
1. Reproject health facilities to EPSG:32632.
2. Dissolve Ogbia ward boundaries.
3. Clip health facilities to Ogbia.
4. Count facilities within each original ward.
5. Generate a ward-level batch summary CSV.

Run from the root of the repository.
"""

import logging
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

INPUT_FOLDER = Path("data/raw")
INPUT_PATTERN = "GRID3_NGA_Health_Facilities*.gpkg"

BOUNDARY_FILE = Path(
    "data/processed/Ogbia_Wards_utm32.gpkg"
)

OUTPUT_FOLDER = Path(
    "data/processed/ogbia_health_facilities"
)

SUMMARY_FILE = Path(
    "month-03/week-13/my_batch_summary.csv"
)

LOG_FILE = Path(
    "month-03/week-13/my_batch_run.log"
)

WORKING_CRS = "EPSG:32632"
WARD_FIELD = "ward"

OVERWRITE = False


# --------------------------------------------------
# 2. PROCESS ONE DATASET
# --------------------------------------------------

def process_one(gpkg_path, wards, dissolved_boundary):

    start = time.perf_counter()

    # Read nationwide health facilities
    facilities = gpd.read_file(gpkg_path)

    # Reproject facilities to UTM Zone 32N
    facilities = facilities.to_crs(WORKING_CRS)

    # Clip facilities to dissolved Ogbia boundary
    clipped = gpd.clip(
        facilities,
        dissolved_boundary
    )

    # Save clipped facilities
    out_path = (
        OUTPUT_FOLDER /
        f"{gpkg_path.stem}_ogbia.gpkg"
    )

    if out_path.exists() and not OVERWRITE:
        logging.info(
            "Existing output found: %s. Skipping save.",
            out_path.name
        )
    else:
        clipped.to_file(
            out_path,
            driver="GPKG"
        )

        logging.info(
            "Saved clipped dataset: %s",
            out_path.name
        )

    # Spatially join facilities to original wards
    joined = gpd.sjoin(
        clipped,
        wards[[WARD_FIELD, "geometry"]],
        how="left",
        predicate="within"
    )

    # Count facilities per ward
    counts = (
        joined.groupby(WARD_FIELD)
        .size()
        .rename("facility_count")
    )

    # Retain all wards, including those with zero facilities
    ward_counts = wards[[WARD_FIELD]].copy()

    ward_counts = ward_counts.merge(
        counts,
        left_on=WARD_FIELD,
        right_index=True,
        how="left"
    )

    ward_counts["facility_count"] = (
        ward_counts["facility_count"]
        .fillna(0)
        .astype("int64")
    )

    # Calculate total facilities
    total_facilities = ward_counts[
        "facility_count"
    ].sum()

    elapsed = time.perf_counter() - start

    logging.info(
        "Processed %s: %d facilities across %d wards",
        gpkg_path.name,
        total_facilities,
        len(ward_counts)
    )

    return ward_counts, total_facilities, elapsed


# --------------------------------------------------
# 3. MAIN BATCH PROCESS
# --------------------------------------------------

def main():

    start = time.perf_counter()

    # Create output directories
    OUTPUT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    SUMMARY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    LOG_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(
                LOG_FILE,
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ],
        force=True
    )

    logging.getLogger("pyogrio").setLevel(
        logging.WARNING
    )

    # Validate boundary file
    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(
            f"Boundary file not found: {BOUNDARY_FILE}"
        )

    # Read original ward boundaries
    wards = gpd.read_file(BOUNDARY_FILE)

    if WARD_FIELD not in wards.columns:
        raise ValueError(
            f"Required field '{WARD_FIELD}' not found."
        )

    if wards[WARD_FIELD].isna().any():
        raise ValueError(
            "Some ward names are missing."
        )

    # Reproject ward boundaries
    wards = wards.to_crs(WORKING_CRS)

    # Dissolve wards into one Ogbia boundary
    dissolved_boundary = wards.dissolve()

    logging.info(
        "Dissolved %d ward polygons into one boundary",
        len(wards)
    )

    # Find input GeoPackages
    input_files = sorted(
        INPUT_FOLDER.glob(INPUT_PATTERN)
    )

    if not input_files:
        raise FileNotFoundError(
            f"No matching GeoPackages found in {INPUT_FOLDER}"
        )

    results = []

    # ----------------------------------------------
    # BATCH PROCESSING LOOP
    # ----------------------------------------------

    for gpkg_path in input_files:

        try:

            ward_counts, total, processing_time = (
                process_one(
                    gpkg_path,
                    wards,
                    dissolved_boundary
                )
            )

            # Add source filename and processing status
            ward_counts.insert(
                0,
                "source_file",
                gpkg_path.name
            )

            ward_counts["status"] = "done"

            ward_counts["processing_time_seconds"] = (
                round(processing_time, 2)
            )

            results.append(ward_counts)

        except Exception as error:

            logging.exception(
                "Failed on %s",
                gpkg_path.name
            )

            results.append(
                pd.DataFrame([{
                    "source_file": gpkg_path.name,
                    "ward": None,
                    "facility_count": None,
                    "status": f"failed: {error}",
                    "processing_time_seconds": None
                }])
            )

    # ----------------------------------------------
    # 4. GENERATE WARD-LEVEL SUMMARY
    # ----------------------------------------------

    if results:

        summary = pd.concat(
            results,
            ignore_index=True
        )

        # Calculate grand total for successful datasets
        successful = summary[
            summary["status"] == "done"
        ]

        if not successful.empty:

            total_facilities = successful[
                "facility_count"
            ].sum()

            total_row = pd.DataFrame([{
                "source_file": "ALL DATASETS",
                "ward": "TOTAL",
                "facility_count": total_facilities,
                "status": "completed",
                "processing_time_seconds": None
            }])

            summary = pd.concat(
                [summary, total_row],
                ignore_index=True
            )

        # Save the main batch summary
        summary.to_csv(
            SUMMARY_FILE,
            index=False
        )

        logging.info(
            "Saved ward-level summary: %s",
            SUMMARY_FILE
        )

        print("\nBATCH PROCESSING SUMMARY")
        print(summary.to_string(index=False))

    # ----------------------------------------------
    # 5. EXECUTION TIME
    # ----------------------------------------------

    elapsed = time.perf_counter() - start

    logging.info(
        "Finished processing %d input files in %.2f seconds",
        len(input_files),
        elapsed
    )


# --------------------------------------------------
# 6. RUN SCRIPT
# --------------------------------------------------

if __name__ == "__main__":
    main()
