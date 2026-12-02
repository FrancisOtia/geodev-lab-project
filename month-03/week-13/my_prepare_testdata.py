
"""
Prepare 13 ward-specific health facilities test GeoPackages.

Run from the repository root.
The original dataset remains untouched.
"""

from pathlib import Path

import geopandas as gpd

# Input datasets
HEALTH_FACILITIES = Path(
    "data/raw/GRID3_NGA_Health_Facilities_v4_0_-4115755665679114782.gpkg"
)

WARD_BOUNDARIES = Path(
    "data/processed/Ogbia_Wards_utm32.gpkg"
)

# Output directory
OUTPUT_FOLDER = Path("data/raw/health_facilities_test_data")

# Fields
WARD_FIELD = "ward_standard"
WARD_BOUNDARY_FIELD = "ward"

# Original health facilities CRS
TARGET_CRS = "EPSG:4326"

# Expected wards
WARDS = [
    "Ayama-Ward 4",
    "Emeyal-Ward 7",
    "Imiringi-Ward 8",
    "Kolo-Ward 9",
    "Ogbia-Ward 1",
    "Okodi-Ward 5",
    "Ologi-Ward 3",
    "Oloibiri-Ward 10",
    "Opume-Ward 11",
    "Otakeme-Ward 12",
    "Otuasega-Ward 6",
    "Otuabula-II-Ward 13",
    "Otuokpoti-Ward 2",
]

def main():
    """Clip health facilities into 13 individual ward datasets."""

    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    # Read original datasets
    facilities = gpd.read_file(HEALTH_FACILITIES)
    wards = gpd.read_file(WARD_BOUNDARIES)

    # Validate required fields
    if WARD_FIELD not in facilities.columns:
        raise ValueError(f"Missing field: {WARD_FIELD}")

    if WARD_BOUNDARY_FIELD not in wards.columns:
        raise ValueError(f"Missing field: {WARD_BOUNDARY_FIELD}")

    # Reproject ward boundaries in memory only
    wards = wards.to_crs(TARGET_CRS)

    # Ensure health facilities retain their original CRS
    facilities = facilities.to_crs(TARGET_CRS)

    # Clip each ward separately
    for ward_name in WARDS:

        ward_boundary = wards[
            wards[WARD_BOUNDARY_FIELD] == ward_name
        ]

        if ward_boundary.empty:
            print(f"WARNING: Ward boundary not found: {ward_name}")
            continue

        clipped = gpd.clip(facilities, ward_boundary)

        filename = (
            ward_name.lower()
            .replace("-", "_")
            .replace(" ", "_")
        )

        output_file = OUTPUT_FOLDER / (
            f"health_facilities_{filename}.gpkg"
        )

        clipped.to_file(
            output_file,
            driver="GPKG",
            index=False
        )

        print(
            f"Saved: {output_file} | "
            f"Records: {len(clipped)}"
        )

    print("\nWard clipping completed.")

if __name__ == "__main__":
    main()