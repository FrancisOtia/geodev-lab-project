
"""
Batch process the 13 Ogbia health-facility test GeoPackages.

Operations:
1. Read each test GeoPackage.
2. Validate its attribute fields.
3. Reproject to EPSG:32632.
4. Clip to the dissolved Ogbia boundary.
5. Save each processed output.
6. Skip outputs that have already been processed.
7. Generate a summary containing facility counts for all 13 wards.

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

INPUT_FOLDER = Path("data/raw/health_facilities_test_data")
INPUT_PATTERN = "*.gpkg"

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

# FIRST RUN: False
# SECOND RUN: Change to True
ALLOW_ALTERNATE_FIELDS = True

# --------------------------------------------------
# 2. LOGGING
# --------------------------------------------------

def setup_logging():

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        filemode="a",
        force=True
    )

    logging.info("=" * 60)
    logging.info("Starting health-facility batch processing")

# --------------------------------------------------
# 3. IDENTIFY THE WARD FOR EACH INPUT FILE
# --------------------------------------------------

def identify_ward(gpkg_path, wards):

    filename = "".join(
        character.lower()
        for character in gpkg_path.stem
        if character.isalnum()
    )

    for ward_name in wards[WARD_FIELD].dropna():

        normalized_ward = "".join(
            character.lower()
            for character in str(ward_name)
            if character.isalnum()
        )

        if normalized_ward in filename:
            return ward_name

    # If the ward name is not in the filename,
    # try reading it from the facility attributes.

    facilities = gpd.read_file(gpkg_path)

    for field in ["ward_standard", "ward_name"]:

        if field in facilities.columns:

            values = facilities[field].dropna()

            if not values.empty:
                return values.iloc[0]

    return "Unknown"

# --------------------------------------------------
# 4. PROCESS ONE GEOPACKAGE
# --------------------------------------------------

def process_one(gpkg_path, wards, dissolved_boundary):

    start_time = time.time()

    output_path = OUTPUT_FOLDER / f"{gpkg_path.stem}_ogbia.gpkg"

    # Skip already processed files immediately.

    if output_path.exists():

        logging.info(
            "SKIPPED: %s - output already exists",
            gpkg_path.name
        )

        return None

    # Read the input GeoPackage.

    facilities = gpd.read_file(gpkg_path)

    logging.info("Reading: %s", gpkg_path.name)

    # Validate the facility attribute fields.

    if (
        "ward_standard" in facilities.columns
        and "lga_standard" in facilities.columns
    ):

        logging.info(
            "Using standard attribute fields for %s",
            gpkg_path.name
        )

    elif (
        ALLOW_ALTERNATE_FIELDS
        and "ward_name" in facilities.columns
        and "lga" in facilities.columns
    ):

        logging.info(
            "Using alternate attribute fields for %s",
            gpkg_path.name
        )

    else:

        raise ValueError(
            f"Required facility fields are missing in {gpkg_path.name}"
        )

    # Reproject facilities.

    facilities = facilities.to_crs(WORKING_CRS)

    # Clip facilities to the dissolved Ogbia boundary.

    clipped = gpd.clip(
        facilities,
        dissolved_boundary
    )

    # Save the clipped output.

    clipped.to_file(
        output_path,
        driver="GPKG"
    )

    processing_time = time.time() - start_time

    logging.info(
        "SUCCESS: %s - %s facilities saved in %.2f seconds",
        gpkg_path.name,
        len(clipped),
        processing_time
    )

    return output_path

# --------------------------------------------------
# 5. GENERATE SUMMARY FROM ALL EXISTING OUTPUTS
# --------------------------------------------------

def generate_summary(inputs, wards, statuses):

    facility_counts = {
        ward: 0
        for ward in wards[WARD_FIELD].dropna()
    }

    summary_rows = []

    for gpkg_path in inputs:

        ward_name = identify_ward(gpkg_path, wards)

        output_path = OUTPUT_FOLDER / f"{gpkg_path.stem}_ogbia.gpkg"

        status = statuses.get(ward_name, "NOT PROCESSED")

        if output_path.exists():

            processed = gpd.read_file(output_path)

            joined = gpd.sjoin(
                processed,
                wards[[WARD_FIELD, "geometry"]],
                how="left",
                predicate="within"
            )

            counts = joined[WARD_FIELD].value_counts()

            for ward, count in counts.items():

                if ward in facility_counts:
                    facility_counts[ward] += int(count)

            if status == "NOT PROCESSED":
                status = "COMPLETED"

        summary_rows.append({
            "ward": ward_name,
            "facility_count": None,
            "status": status,
            "source_file": gpkg_path.name
        })

    # Build one final row for each ward.

    final_rows = []

    for ward_name, count in facility_counts.items():

        matching_status = next(
            (
                row["status"]
                for row in summary_rows
                if row["ward"] == ward_name
            ),
            "NOT PROCESSED"
        )

        matching_file = next(
            (
                row["source_file"]
                for row in summary_rows
                if row["ward"] == ward_name
            ),
            ""
        )

        final_rows.append({
            "ward": ward_name,
            "facility_count": count,
            "status": matching_status,
            "source_file": matching_file
        })

    final_rows.append({
        "ward": "TOTAL",
        "facility_count": sum(facility_counts.values()),
        "status": "SUMMARY",
        "source_file": ""
    })

    summary = pd.DataFrame(final_rows)

    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)

    summary.to_csv(
        SUMMARY_FILE,
        index=False
    )

    logging.info("Summary saved to %s", SUMMARY_FILE)

# --------------------------------------------------
# 6. MAIN BATCH FUNCTION
# --------------------------------------------------

def main():

    start_time = time.time()

    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)

    setup_logging()

    # Check boundary file.

    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(
            f"Boundary file not found: {BOUNDARY_FILE}"
        )

    wards = gpd.read_file(BOUNDARY_FILE)

    if WARD_FIELD not in wards.columns:
        raise ValueError(
            f"Boundary field '{WARD_FIELD}' not found"
        )

    wards = wards.to_crs(WORKING_CRS)

    dissolved_boundary = wards.dissolve()

    # Find all 13 test GeoPackages.

    inputs = sorted(
        INPUT_FOLDER.glob(INPUT_PATTERN)
    )

    if not inputs:
        raise FileNotFoundError(
            f"No GeoPackages found in {INPUT_FOLDER}"
        )

    logging.info("Found %s input GeoPackages", len(inputs))

    statuses = {}

    # Process each input independently.

    for index, gpkg_path in enumerate(inputs, start=1):

        logging.info(
            "Processing file %s of %s: %s",
            index,
            len(inputs),
            gpkg_path.name
        )

        ward_name = identify_ward(gpkg_path, wards)

        try:

            result = process_one(
                gpkg_path,
                wards,
                dissolved_boundary
            )

            if result is None:

                statuses[ward_name] = "SKIPPED"

            else:

                statuses[ward_name] = "COMPLETED"

        except Exception as error:

            statuses[ward_name] = "FAILED"

            logging.exception(
                "FAILED: %s - %s",
                gpkg_path.name,
                error
            )

            continue

    # Rebuild the summary using all existing outputs.

    generate_summary(
        inputs,
        wards,
        statuses
    )

    elapsed_time = time.time() - start_time

    logging.info(
        "Batch processing completed in %.2f seconds",
        elapsed_time
    )

    logging.info("Summary: %s", SUMMARY_FILE)

    logging.info("Log: %s", LOG_FILE)

    print("Batch processing completed.")
    print(f"Summary: {SUMMARY_FILE}")
    print(f"Log: {LOG_FILE}")

# --------------------------------------------------
# 7. RUN MAIN
# --------------------------------------------------

if __name__ == "__main__":
    main()