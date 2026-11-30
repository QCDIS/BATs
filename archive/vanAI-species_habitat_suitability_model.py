"""
Species Habitat Suitability Model
---------------------------------

Workflow:
1. Download species occurrences from GBIF
2. Load environmental predictor rasters
3. Extract environmental variables at occurrence locations
4. Generate background points
5. Extract environmental variables at background points
6. Train Random Forest habitat suitability model
7. Evaluate model using ROC-AUC
8. Predict suitability across a geographic grid
9. Estimate suitable habitat area
10. Save results and produce a map

Example species:
    Zostera marina

Example region:
    Baltic Sea

Required packages:
    pip install pandas numpy geopandas requests rasterio
                scikit-learn matplotlib shapely pyproj
"""

import os
import requests
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import matplotlib.pyplot as plt

from shapely.geometry import Point
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score


# ============================================================
# 1. CONFIGURATION
# ============================================================

SPECIES_NAME = "Zostera marina"

# Baltic Sea approximate bounding box
MIN_LON = 9
MAX_LON = 30
MIN_LAT = 53
MAX_LAT = 66

# Number of GBIF records
GBIF_LIMIT = 300

# Background points relative to number of occurrences
BACKGROUND_MULTIPLIER = 2

# Habitat suitability threshold
SUITABILITY_THRESHOLD = 0.5

# Prediction grid resolution in degrees
GRID_RESOLUTION = 0.1

# Random seed
RANDOM_SEED = 42

# Output directory
OUTPUT_DIR = "outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# 2. ENVIRONMENTAL PREDICTOR RASTERS
# ============================================================
#
# Prepare these GeoTIFF files before running the script:
#
# data/
#   bio1.tif
#   bio12.tif
#   depth.tif
#   salinity.tif
#
# All rasters should preferably:
#   - cover the same geographic area
#   - use the same CRS
#   - have compatible resolution/grid
#
# For a real Baltic Sea seagrass model, consider:
#   - Sentinel-2 spectral variables
#   - bathymetry
#   - water depth
#   - turbidity
#   - chlorophyll-a
#   - salinity
#   - sea-surface temperature
#   - substrate
#   - wave exposure
#   - water clarity
#

PREDICTOR_FILES = {
    "temperature": "data/bio1.tif",
    "precipitation": "data/bio12.tif",
    "depth": "data/depth.tif",
    "salinity": "data/salinity.tif"
}


# ============================================================
# 3. DOWNLOAD GBIF OCCURRENCE DATA
# ============================================================

def download_gbif_occurrences(
    species_name,
    min_lon,
    max_lon,
    min_lat,
    max_lat,
    limit=300
):
    """
    Download georeferenced occurrence records from GBIF.
    """

    url = "https://api.gbif.org/v1/occurrence/search"

    params = {
        "scientificName": species_name,
        "hasCoordinate": "true",
        "decimalLongitude": f"{min_lon},{max_lon}",
        "decimalLatitude": f"{min_lat},{max_lat}",
        "limit": limit
    }

    print("\nDownloading GBIF occurrence records...")

    response = requests.get(
        url,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    records = []

    for record in data.get("results", []):

        lon = record.get("decimalLongitude")
        lat = record.get("decimalLatitude")

        if lon is None or lat is None:
            continue

        records.append({
            "species": record.get("scientificName"),
            "longitude": lon,
            "latitude": lat,
            "year": record.get("year"),
            "basisOfRecord": record.get("basisOfRecord"),
            "datasetName": record.get("datasetName"),
            "occurrenceID": record.get("occurrenceID")
        })

    occurrences = pd.DataFrame(records)

    print(
        f"Downloaded {len(occurrences)} "
        f"georeferenced records."
    )

    return occurrences


# ============================================================
# 4. CONVERT OCCURRENCES TO GEOPANDAS
# ============================================================

def create_geodataframe(df):

    geometry = [
        Point(lon, lat)
        for lon, lat in zip(
            df["longitude"],
            df["latitude"]
        )
    ]

    return gpd.GeoDataFrame(
        df,
        geometry=geometry,
        crs="EPSG:4326"
    )


# ============================================================
# 5. EXTRACT RASTER VALUES
# ============================================================

def extract_raster_values(points_gdf, raster_path):

    if not os.path.exists(raster_path):
        raise FileNotFoundError(
            f"Raster not found: {raster_path}"
        )

    with rasterio.open(raster_path) as src:

        # Make sure points use raster CRS
        points = points_gdf.to_crs(src.crs)

        coords = [
            (point.x, point.y)
            for point in points.geometry
        ]

        values = []

        for value in src.sample(coords):

            if len(value) == 0:
                values.append(np.nan)
            else:
                values.append(value[0])

        return np.array(values)


# ============================================================
# 6. EXTRACT ENVIRONMENTAL VARIABLES
# ============================================================

def add_predictors(gdf, predictor_files):

    for variable, raster_path in predictor_files.items():

        print(
            f"Extracting predictor: {variable}"
        )

        gdf[variable] = extract_raster_values(
            gdf,
            raster_path
        )

    return gdf


# ============================================================
# 7. GENERATE BACKGROUND POINTS
# ============================================================

def generate_background_points(
    min_lon,
    max_lon,
    min_lat,
    max_lat,
    number_of_points,
    seed=42
):

    rng = np.random.default_rng(seed)

    longitude = rng.uniform(
        min_lon,
        max_lon,
        number_of_points
    )

    latitude = rng.uniform(
        min_lat,
        max_lat,
        number_of_points
    )

    background = pd.DataFrame({
        "longitude": longitude,
        "latitude": latitude
    })

    return create_geodataframe(background)


# ============================================================
# 8. PREPARE MODEL DATA
# ============================================================

def prepare_model_data(
    occurrence_gdf,
    background_gdf,
    features
):

    occurrence_gdf = occurrence_gdf.copy()
    background_gdf = background_gdf.copy()

    occurrence_gdf["presence"] = 1
    background_gdf["presence"] = 0

    presence = occurrence_gdf[
        features + ["presence"]
    ]

    background = background_gdf[
        features + ["presence"]
    ]

    model_data = pd.concat(
        [presence, background],
        ignore_index=True
    )

    # Remove cells with missing predictor values
    model_data = model_data.dropna()

    print("\nModel dataset:")
    print(model_data["presence"].value_counts())

    return model_data


# ============================================================
# 9. TRAIN RANDOM FOREST MODEL
# ============================================================

def train_model(model_data, features):

    X = model_data[features]
    y = model_data["presence"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=RANDOM_SEED,
        stratify=y
    )

    print("\nTraining Random Forest...")

    model = RandomForestClassifier(
        n_estimators=300,
        max_depth=12,
        random_state=RANDOM_SEED,
        class_weight="balanced",
        n_jobs=-1
    )

    model.fit(
        X_train,
        y_train
    )

    probabilities = model.predict_proba(
        X_test
    )[:, 1]

    auc = roc_auc_score(
        y_test,
        probabilities
    )

    print(
        f"\nROC-AUC = {auc:.3f}"
    )

    return model


# ============================================================
# 10. VARIABLE IMPORTANCE
# ============================================================

def calculate_variable_importance(
    model,
    features
):

    importance = pd.DataFrame({
        "variable": features,
        "importance": model.feature_importances_
    })

    importance = importance.sort_values(
        "importance",
        ascending=False
    )

    print("\nVariable importance:")
    print(importance)

    importance.to_csv(
        f"{OUTPUT_DIR}/variable_importance.csv",
        index=False
    )

    return importance


# ============================================================
# 11. CREATE PREDICTION GRID
# ============================================================

def create_prediction_grid():

    longitude = np.arange(
        MIN_LON,
        MAX_LON,
        GRID_RESOLUTION
    )

    latitude = np.arange(
        MIN_LAT,
        MAX_LAT,
        GRID_RESOLUTION
    )

    grid_points = [
        (lon, lat)
        for lon in longitude
        for lat in latitude
    ]

    grid_df = pd.DataFrame(
        grid_points,
        columns=[
            "longitude",
            "latitude"
        ]
    )

    geometry = [
        Point(lon, lat)
        for lon, lat in grid_points
    ]

    grid_gdf = gpd.GeoDataFrame(
        grid_df,
        geometry=geometry,
        crs="EPSG:4326"
    )

    return grid_gdf


# ============================================================
# 12. PREDICT HABITAT SUITABILITY
# ============================================================

def predict_habitat(
    model,
    grid_gdf,
    predictor_files,
    features
):

    print(
        "\nExtracting environmental "
        "variables for prediction grid..."
    )

    grid_gdf = add_predictors(
        grid_gdf,
        predictor_files
    )

    grid_gdf = grid_gdf.dropna(
        subset=features
    ).copy()

    print(
        "Predicting habitat suitability..."
    )

    grid_gdf["suitability"] = (
        model.predict_proba(
            grid_gdf[features]
        )[:, 1]
    )

    grid_gdf["suitable"] = (
        grid_gdf["suitability"]
        >= SUITABILITY_THRESHOLD
    )

    return grid_gdf


# ============================================================
# 13. ESTIMATE HABITAT AREA
# ============================================================

def estimate_habitat_area(grid_gdf):

    suitable = grid_gdf[
        grid_gdf["suitable"]
    ].copy()

    if len(suitable) == 0:

        print(
            "\nNo suitable habitat cells "
            "were identified."
        )

        return 0

    # Reproject to an approximately equal-area
    # CRS suitable for Europe.
    suitable_equal_area = suitable.to_crs(
        "EPSG:3035"
    )

    area_km2 = (
        suitable_equal_area
        .geometry
        .area
        .sum()
        / 1_000_000
    )

    print(
        f"\nEstimated suitable habitat area: "
        f"{area_km2:.2f} km²"
    )

    return area_km2


# ============================================================
# 14. SAVE PREDICTION DATA
# ============================================================

def save_results(
    grid_gdf,
    occurrence_gdf
):

    # Save occurrence data
    occurrence_gdf.to_file(
        f"{OUTPUT_DIR}/occurrences.gpkg",
        layer="occurrences",
        driver="GPKG"
    )

    # Save habitat predictions
    grid_gdf.to_file(
        f"{OUTPUT_DIR}/habitat_suitability.gpkg",
        layer="suitability",
        driver="GPKG"
    )

    # Save CSV
    grid_gdf[
        [
            "longitude",
            "latitude",
            "suitability",
            "suitable"
        ]
    ].to_csv(
        f"{OUTPUT_DIR}/habitat_suitability.csv",
        index=False
    )

    print(
        "\nResults saved to:"
        f"\n  {OUTPUT_DIR}/occurrences.gpkg"
        f"\n  {OUTPUT_DIR}/habitat_suitability.gpkg"
        f"\n  {OUTPUT_DIR}/habitat_suitability.csv"
    )


# ============================================================
# 15. PLOT RESULTS
# ============================================================

def plot_results(
    grid_gdf,
    occurrence_gdf
):

    print(
        "\nCreating habitat suitability map..."
    )

    fig, ax = plt.subplots(
        figsize=(12, 9)
    )

    grid_gdf.plot(
        column="suitability",
        cmap="viridis",
        legend=True,
        markersize=3,
        ax=ax
    )

    occurrence_gdf.plot(
        ax=ax,
        color="red",
        markersize=10,
        label="GBIF observations"
    )

    ax.set_title(
        f"Habitat Suitability: {SPECIES_NAME}"
    )

    ax.set_xlabel(
        "Longitude"
    )

    ax.set_ylabel(
        "Latitude"
    )

    ax.legend()

    plt.tight_layout()

    output_file = (
        f"{OUTPUT_DIR}/"
        "habitat_suitability.png"
    )

    plt.savefig(
        output_file,
        dpi=300
    )

    plt.show()

    print(
        f"Map saved to: {output_file}"
    )


# ============================================================
# 16. MAIN WORKFLOW
# ============================================================

def main():

    print("=" * 60)
    print("SPECIES HABITAT SUITABILITY MODEL")
    print("=" * 60)

    print(
        f"\nSpecies: {SPECIES_NAME}"
    )

    # --------------------------------------------------------
    # Step 1: GBIF occurrences
    # --------------------------------------------------------

    occurrences = download_gbif_occurrences(
        SPECIES_NAME,
        MIN_LON,
        MAX_LON,
        MIN_LAT,
        MAX_LAT,
        GBIF_LIMIT
    )

    if len(occurrences) < 10:

        raise RuntimeError(
            "Too few occurrence records. "
            "Increase GBIF_LIMIT or check "
            "the species name."
        )

    # Save raw occurrences
    occurrences.to_csv(
        f"{OUTPUT_DIR}/gbif_occurrences.csv",
        index=False
    )

    # --------------------------------------------------------
    # Step 2: GeoDataFrame
    # --------------------------------------------------------

    occurrence_gdf = create_geodataframe(
        occurrences
    )

    # --------------------------------------------------------
    # Step 3: Environmental variables
    # --------------------------------------------------------

    occurrence_gdf = add_predictors(
        occurrence_gdf,
        PREDICTOR_FILES
    )

    # --------------------------------------------------------
    # Step 4: Background points
    # --------------------------------------------------------

    n_background = (
        len(occurrence_gdf)
        * BACKGROUND_MULTIPLIER
    )

    print(
        f"\nGenerating {n_background} "
        "background points..."
    )

    background_gdf = (
        generate_background_points(
            MIN_LON,
            MAX_LON,
            MIN_LAT,
            MAX_LAT,
            n_background,
            RANDOM_SEED
        )
    )

    # --------------------------------------------------------
    # Step 5: Environmental predictors
    # --------------------------------------------------------

    background_gdf = add_predictors(
        background_gdf,
        PREDICTOR_FILES
    )

    # --------------------------------------------------------
    # Step 6: Model data
    # --------------------------------------------------------

    features = list(
        PREDICTOR_FILES.keys()
    )

    model_data = prepare_model_data(
        occurrence_gdf,
        background_gdf,
        features
    )

    # --------------------------------------------------------
    # Step 7: Train model
    # --------------------------------------------------------

    model = train_model(
        model_data,
        features
    )

    # --------------------------------------------------------
    # Step 8: Variable importance
    # --------------------------------------------------------

    calculate_variable_importance(
        model,
        features
    )

    # --------------------------------------------------------
    # Step 9: Prediction grid
    # --------------------------------------------------------

    print(
        "\nCreating prediction grid..."
    )

    grid_gdf = create_prediction_grid()

    # --------------------------------------------------------
    # Step 10: Habitat prediction
    # --------------------------------------------------------

    grid_gdf = predict_habitat(
        model,
        grid_gdf,
        PREDICTOR_FILES,
        features
    )

    # --------------------------------------------------------
    # Step 11: Area estimation
    # --------------------------------------------------------

    habitat_area = estimate_habitat_area(
        grid_gdf
    )

    # --------------------------------------------------------
    # Step 12: Save results
    # --------------------------------------------------------

    save_results(
        grid_gdf,
        occurrence_gdf
    )

    # --------------------------------------------------------
    # Step 13: Plot
    # --------------------------------------------------------

    plot_results(
        grid_gdf,
        occurrence_gdf
    )

    print("\n" + "=" * 60)
    print("WORKFLOW COMPLETED")
    print("=" * 60)

    print(
        f"\nEstimated suitable habitat: "
        f"{habitat_area:.2f} km²"
    )


# ============================================================
# 17. RUN
# ============================================================

if __name__ == "__main__":
    main()