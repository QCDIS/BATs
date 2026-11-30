"""
=============================================================
Sentinel-2 Seagrass Mapping
=============================================================

Workflow:

1. Download Sentinel-2 L2A bands
2. Create training polygons from field observations
3. Validate training data
4. Calculate spectral indices
5. Extract training pixels
6. Train Random Forest
7. Evaluate model
8. Classify Sentinel-2 image
9. Estimate seagrass area
10. Save GeoTIFF
11. Generate visualization

Classes:

    1 = Seagrass
    2 = Sand
    3 = Mud
    4 = Macroalgae
    5 = Water

Requirements:

    pip install sentinelhub rasterio geopandas shapely
    pip install numpy pandas scikit-learn matplotlib
"""

# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

import os
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd

import rasterio
from rasterio.mask import mask

from shapely.geometry import Point

from sentinelhub import (
    SHConfig,
    SentinelHubRequest,
    DataCollection,
    BBox,
    CRS,
    MimeType,
    bbox_to_dimensions,
)

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import (
    train_test_split,
    GroupShuffleSplit,
)
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
)

import matplotlib.pyplot as plt


# ============================================================
# 2. USER CONFIGURATION
# ============================================================

# ------------------------------------------------------------
# Copernicus credentials
# ------------------------------------------------------------
# Linux/macOS:
# export CDSE_CLIENT_ID="your_client_id"
# export CDSE_CLIENT_SECRET="your_client_secret"
# 
# Windows PowerShell:
# $env:CDSE_CLIENT_ID="your_client_id"
# $env:CDSE_CLIENT_SECRET="your_client_secret"

CLIENT_ID     = os.getenv("CDSE_CLIENT_ID")
CLIENT_SECRET = os.getenv("CDSE_CLIENT_SECRET")

if CLIENT_ID is None or CLIENT_SECRET is None:
    raise RuntimeError(
        "Please set CDSE_CLIENT_ID and CDSE_CLIENT_SECRET "
        "environment variables."
    )


# ------------------------------------------------------------
# Study area
# ------------------------------------------------------------

# Example only!
# Replace with your own study area.

BBOX = (
    4.95,    # min longitude
    52.25,   # min latitude
    5.10,    # max longitude
    52.40    # max latitude
)


# ------------------------------------------------------------
# Date range
# ------------------------------------------------------------

START_DATE = "2024-06-01"
END_DATE   = "2024-06-30"

MAX_CLOUD_COVER = 20


# ------------------------------------------------------------
# Spatial resolution
# ------------------------------------------------------------

# 10 m output grid

RESOLUTION = 10


# ------------------------------------------------------------
# Directories
# ------------------------------------------------------------

BASE_DIR = Path("seagrass_project")

DATA_DIR = BASE_DIR / "data"
SENTINEL_DIR = DATA_DIR / "sentinel2"
TRAINING_DIR = DATA_DIR / "training"

OUTPUT_DIR = BASE_DIR / "outputs"

for directory in [
    DATA_DIR,
    SENTINEL_DIR,
    TRAINING_DIR,
    OUTPUT_DIR,
]:
    directory.mkdir(
        parents=True,
        exist_ok=True
    )


# ------------------------------------------------------------
# Files
# ------------------------------------------------------------

FIELD_OBSERVATIONS = (
    TRAINING_DIR /
    "field_observations.csv"
)

TRAINING_GPKG = (
    TRAINING_DIR /
    "training_polygons.gpkg"
)

CLASSIFICATION_FILE = (
    OUTPUT_DIR /
    "seagrass_classification.tif"
)

REPORT_FILE = (
    OUTPUT_DIR /
    "classification_report.txt"
)

FIGURE_FILE = (
    OUTPUT_DIR /
    "seagrass_map.png"
)


# ============================================================
# 3. SENTINEL-2 CONFIGURATION
# ============================================================

config = SHConfig()

config.sh_client_id = CLIENT_ID
config.sh_client_secret = CLIENT_SECRET

config.sh_base_url = (
    "https://sh.dataspace.copernicus.eu"
)

config.sh_token_url = (
    "https://identity.dataspace.copernicus.eu/"
    "auth/realms/CDSE/protocol/openid-connect/token"
)


# ============================================================
# 4. DOWNLOAD SENTINEL-2 DATA
# ============================================================

def download_sentinel2():

    print("\n======================================")
    print("Downloading Sentinel-2 L2A")
    print("======================================")

    bbox = BBox(
        bbox=BBOX,
        crs=CRS.WGS84
    )

    size = bbox_to_dimensions(
        bbox,
        resolution=RESOLUTION
    )

    print("Output dimensions:", size)

    # --------------------------------------------------------
    # Sentinel-2 bands
    # --------------------------------------------------------

    bands = [
        "B02",
        "B03",
        "B04",
        "B08",
        "B11",
        "B12",
        "SCL",
    ]

    # --------------------------------------------------------
    # Evalscript
    # --------------------------------------------------------

    evalscript = """
    //VERSION=3

    function setup() {

        return {
            input: [{
                bands: [
                    "B02",
                    "B03",
                    "B04",
                    "B08",
                    "B11",
                    "B12",
                    "SCL"
                ],
                units: "REFLECTANCE"
            }],

            output: {
                bands: 7,
                sampleType: "FLOAT32"
            }
        };
    }

    function evaluatePixel(sample) {

        return [
            sample.B02,
            sample.B03,
            sample.B04,
            sample.B08,
            sample.B11,
            sample.B12,
            sample.SCL
        ];
    }
    """

    # --------------------------------------------------------
    # Request
    # --------------------------------------------------------

    request = SentinelHubRequest(

        evalscript=evalscript,

        input_data=[
            SentinelHubRequest.input_data(
                data_collection=(
                    DataCollection.SENTINEL2_L2A
                ),
                time_interval=(
                    START_DATE,
                    END_DATE
                ),
                maxcc=MAX_CLOUD_COVER
            )
        ],

        responses=[
            SentinelHubRequest.output_response(
                "default",
                MimeType.TIFF
            )
        ],

        bbox=bbox,

        size=size,

        config=config,

        data_folder=str(SENTINEL_DIR)
    )

    # --------------------------------------------------------
    # Download
    # --------------------------------------------------------

    request.save_data()

    print("Sentinel-2 download completed.")


# ============================================================
# 5. FIND DOWNLOADED TIFF
# ============================================================

def find_sentinel_tiff():

    tif_files = list(
        SENTINEL_DIR.rglob("*.tif")
    )

    if len(tif_files) == 0:

        raise FileNotFoundError(
            "No Sentinel-2 GeoTIFF was found."
        )

    print("\nSentinel-2 files:")

    for file in tif_files:
        print(file)

    return tif_files[0]


# ============================================================
# 6. CREATE TRAINING POLYGONS
# ============================================================

def create_training_polygons():

    """
    Create training polygons from field observations.

    Expected CSV:

        longitude,latitude,class_id

    Example:

        5.001,52.301,1
        5.002,52.302,1
        5.003,52.304,2
        5.010,52.305,2

    Class definitions:

        1 = Seagrass
        2 = Sand
        3 = Mud
        4 = Macroalgae
        5 = Water
    """

    print("\n======================================")
    print("Preparing training polygons")
    print("======================================")

    if not FIELD_OBSERVATIONS.exists():

        print(
            "Field observation CSV not found."
        )

        print(
            "Create:",
            FIELD_OBSERVATIONS
        )

        print(
            "with columns:"
        )

        print(
            "longitude,latitude,class_id"
        )

        raise FileNotFoundError(
            "Field observation file required."
        )

    # --------------------------------------------------------
    # Read observations
    # --------------------------------------------------------

    df = pd.read_csv(
        FIELD_OBSERVATIONS
    )

    required_columns = [
        "longitude",
        "latitude",
        "class_id"
    ]

    for column in required_columns:

        if column not in df.columns:

            raise ValueError(
                f"Missing column: {column}"
            )

    # --------------------------------------------------------
    # Convert points to GeoDataFrame
    # --------------------------------------------------------

    points = gpd.GeoDataFrame(

        df,

        geometry=gpd.points_from_xy(
            df.longitude,
            df.latitude
        ),

        crs="EPSG:4326"
    )

    # --------------------------------------------------------
    # Convert to metric CRS
    #
    # Example: UTM zone 31N
    # EPSG:32631
    #
    # For another region choose the correct UTM CRS.
    # --------------------------------------------------------

    points = points.to_crs(
        "EPSG:32631"
    )

    # --------------------------------------------------------
    # Create training polygons
    #
    # 5 m radius = approximately one
    # Sentinel-2 half-pixel around a point.
    #
    # Adjust based on field positional accuracy.
    # --------------------------------------------------------

    BUFFER_DISTANCE = 5

    points["geometry"] = (
        points.geometry.buffer(
            BUFFER_DISTANCE
        )
    )

    # --------------------------------------------------------
    # Add class names
    # --------------------------------------------------------

    class_names = {

        1: "seagrass",
        2: "sand",
        3: "mud",
        4: "macroalgae",
        5: "water",
    }

    points["class_name"] = (
        points["class_id"]
        .map(class_names)
    )

    # --------------------------------------------------------
    # Add unique polygon ID
    # --------------------------------------------------------

    points["polygon_id"] = np.arange(
        len(points)
    )

    # --------------------------------------------------------
    # Save GeoPackage
    # --------------------------------------------------------

    points.to_file(

        TRAINING_GPKG,

        layer="training",

        driver="GPKG"
    )

    print(
        "Training polygons saved:",
        TRAINING_GPKG
    )

    return points


# ============================================================
# 7. VALIDATE TRAINING DATA
# ============================================================

def validate_training_data():

    print("\n======================================")
    print("Validating training polygons")
    print("======================================")

    training = gpd.read_file(
        TRAINING_GPKG,
        layer="training"
    )

    # --------------------------------------------------------
    # Geometry validity
    # --------------------------------------------------------

    invalid = (
        ~training.geometry.is_valid
    ).sum()

    print(
        "Invalid geometries:",
        invalid
    )

    if invalid > 0:

        training["geometry"] = (
            training.geometry.make_valid()
        )

    # --------------------------------------------------------
    # Class distribution
    # --------------------------------------------------------

    print(
        "\nNumber of polygons per class:"
    )

    print(
        training["class_name"]
        .value_counts()
    )

    # --------------------------------------------------------
    # Reproject to Sentinel CRS later
    # --------------------------------------------------------

    return training


# ============================================================
# 8. READ SENTINEL-2 IMAGE
# ============================================================

def read_sentinel_image(tif_file):

    print("\n======================================")
    print("Reading Sentinel-2 image")
    print("======================================")

    with rasterio.open(tif_file) as src:

        data = src.read()

        profile = src.profile.copy()

        transform = src.transform

        crs = src.crs

    print(
        "Image shape:",
        data.shape
    )

    print(
        "CRS:",
        crs
    )

    # --------------------------------------------------------
    # Bands
    # --------------------------------------------------------

    blue = data[0]
    green = data[1]
    red = data[2]
    nir = data[3]
    swir1 = data[4]
    swir2 = data[5]
    scl = data[6]

    # --------------------------------------------------------
    # Sentinel-2 reflectance
    # --------------------------------------------------------

    blue = blue.astype("float32")
    green = green.astype("float32")
    red = red.astype("float32")
    nir = nir.astype("float32")
    swir1 = swir1.astype("float32")
    swir2 = swir2.astype("float32")

    # --------------------------------------------------------
    # Safe division
    # --------------------------------------------------------

    def safe_divide(a, b):

        return np.divide(

            a,

            b,

            out=np.zeros_like(
                a,
                dtype="float32"
            ),

            where=(b != 0)
        )

    # --------------------------------------------------------
    # Spectral indices
    # --------------------------------------------------------

    ndvi = safe_divide(
        nir - red,
        nir + red
    )

    ndwi = safe_divide(
        green - nir,
        green + nir
    )

    ndmi = safe_divide(
        nir - swir1,
        nir + swir1
    )

    # --------------------------------------------------------
    # Red/green ratio
    # --------------------------------------------------------

    rg_ratio = safe_divide(
        red,
        green
    )

    # --------------------------------------------------------
    # Blue/green ratio
    # --------------------------------------------------------

    bg_ratio = safe_divide(
        blue,
        green
    )

    # --------------------------------------------------------
    # Feature stack
    # --------------------------------------------------------

    features = np.stack(

        [
            blue,
            green,
            red,
            nir,
            swir1,
            swir2,
            ndvi,
            ndwi,
            ndmi,
            rg_ratio,
            bg_ratio,
        ],

        axis=-1
    )

    return (
        features,
        scl,
        profile,
        transform,
        crs
    )


# ============================================================
# 9. EXTRACT TRAINING PIXELS
# ============================================================

def extract_training_pixels(
    features,
    training,
    raster_crs
):

    print("\n======================================")
    print("Extracting training pixels")
    print("======================================")

    # --------------------------------------------------------
    # Reproject training polygons
    # --------------------------------------------------------

    training = training.to_crs(
        raster_crs
    )

    X_list = []
    y_list = []
    group_list = []

    # --------------------------------------------------------
    # Create a temporary raster
    #
    # We use rasterio.mask with a reference
    # raster generated from the feature dimensions.
    # --------------------------------------------------------

    height = features.shape[0]
    width = features.shape[1]

    # --------------------------------------------------------
    # Instead of using rasterio.mask directly on the
    # multi-feature array, use geometry coordinates and
    # rasterio.features.geometry_mask.
    # --------------------------------------------------------

    from rasterio.features import geometry_mask

    for _, row in training.iterrows():

        geometry = row.geometry

        polygon_mask = geometry_mask(

            [geometry],

            out_shape=(height, width),

            transform=TRANSFORM_GLOBAL,

            invert=True
        )

        pixels = features[
            polygon_mask
        ]

        valid = np.all(
            np.isfinite(pixels),
            axis=1
        )

        pixels = pixels[valid]

        if len(pixels) == 0:

            continue

        X_list.append(
            pixels
        )

        y_list.extend(
            [row["class_id"]] *
            len(pixels)
        )

        group_list.extend(
            [row["polygon_id"]] *
            len(pixels)
        )

    if len(X_list) == 0:

        raise RuntimeError(
            "No training pixels extracted. "
            "Check that training polygons overlap "
            "the Sentinel-2 image."
        )

    X = np.vstack(X_list)

    y = np.array(y_list)

    groups = np.array(group_list)

    print(
        "Training pixels:",
        len(X)
    )

    print(
        "Number of features:",
        X.shape[1]
    )

    print(
        "Classes:",
        np.unique(y)
    )

    return X, y, groups


# ============================================================
# 10. TRAIN RANDOM FOREST
# ============================================================

def train_model(X, y, groups):

    print("\n======================================")
    print("Training Random Forest")
    print("======================================")

    # --------------------------------------------------------
    # Split by polygon rather than individual pixels
    #
    # This avoids spatial leakage.
    # --------------------------------------------------------

    splitter = GroupShuffleSplit(

        n_splits=1,

        test_size=0.30,

        random_state=42
    )

    train_idx, test_idx = next(

        splitter.split(
            X,
            y,
            groups=groups
        )
    )

    X_train = X[train_idx]
    X_test = X[test_idx]

    y_train = y[train_idx]
    y_test = y[test_idx]

    print(
        "Training samples:",
        len(X_train)
    )

    print(
        "Validation samples:",
        len(X_test)
    )

    # --------------------------------------------------------
    # Random Forest
    # --------------------------------------------------------

    model = RandomForestClassifier(

        n_estimators=300,

        max_features="sqrt",

        class_weight="balanced",

        random_state=42,

        n_jobs=-1
    )

    model.fit(
        X_train,
        y_train
    )

    # --------------------------------------------------------
    # Validation
    # --------------------------------------------------------

    y_pred = model.predict(
        X_test
    )

    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    print(
        "\nOverall accuracy:",
        accuracy
    )

    report = classification_report(
        y_test,
        y_pred
    )

    print(
        "\nClassification report:"
    )

    print(report)

    print(
        "\nConfusion matrix:"
    )

    print(
        confusion_matrix(
            y_test,
            y_pred
        )
    )

    # --------------------------------------------------------
    # Save report
    # --------------------------------------------------------

    with open(
        REPORT_FILE,
        "w"
    ) as f:

        f.write(
            f"Overall accuracy: {accuracy}\n\n"
        )

        f.write(
            report
        )

        f.write(
            "\nConfusion matrix:\n"
        )

        f.write(
            str(
                confusion_matrix(
                    y_test,
                    y_pred
                )
            )
        )

    return model


# ============================================================
# 11. CLASSIFY SENTINEL-2 IMAGE
# ============================================================

def classify_image(
    model,
    features
):

    print("\n======================================")
    print("Classifying Sentinel-2 image")
    print("======================================")

    height = features.shape[0]

    width = features.shape[1]

    n_features = features.shape[2]

    # --------------------------------------------------------
    # Convert image into machine-learning table
    # --------------------------------------------------------

    X_image = features.reshape(
        -1,
        n_features
    )

    valid = np.all(
        np.isfinite(X_image),
        axis=1
    )

    classification = np.zeros(
        X_image.shape[0],
        dtype="uint8"
    )

    # --------------------------------------------------------
    # Predict valid pixels
    # --------------------------------------------------------

    classification[valid] = (
        model.predict(
            X_image[valid]
        )
    )

    classification = (
        classification.reshape(
            height,
            width
        )
    )

    return classification


# ============================================================
# 12. SAVE CLASSIFICATION
# ============================================================

def save_classification(
    classification,
    profile
):

    print("\n======================================")
    print("Saving classification")
    print("======================================")

    profile.update(

        dtype="uint8",

        count=1,

        compress="lzw",

        nodata=0
    )

    with rasterio.open(

        CLASSIFICATION_FILE,

        "w",

        **profile

    ) as dst:

        dst.write(
            classification,
            1
        )

    print(
        "Saved:",
        CLASSIFICATION_FILE
    )


# ============================================================
# 13. ESTIMATE SEAGRASS AREA
# ============================================================

def calculate_seagrass_area(
    classification,
    transform
):

    print("\n======================================")
    print("Estimating seagrass area")
    print("======================================")

    # --------------------------------------------------------
    # Pixel dimensions
    # --------------------------------------------------------

    pixel_width = abs(
        transform.a
    )

    pixel_height = abs(
        transform.e
    )

    pixel_area = (
        pixel_width *
        pixel_height
    )

    # --------------------------------------------------------
    # Seagrass class = 1
    # --------------------------------------------------------

    seagrass_pixels = np.sum(
        classification == 1
    )

    area_m2 = (
        seagrass_pixels *
        pixel_area
    )

    area_hectares = (
        area_m2 /
        10000
    )

    area_km2 = (
        area_m2 /
        1_000_000
    )

    print(
        f"Seagrass pixels: "
        f"{seagrass_pixels:,}"
    )

    print(
        f"Pixel area: "
        f"{pixel_area:.2f} m²"
    )

    print(
        f"Seagrass area: "
        f"{area_m2:,.2f} m²"
    )

    print(
        f"Seagrass area: "
        f"{area_hectares:,.2f} ha"
    )

    print(
        f"Seagrass area: "
        f"{area_km2:.4f} km²"
    )

    return area_m2


# ============================================================
# 14. VISUALIZE RESULT
# ============================================================

def visualize_result(
    features,
    classification
):

    print("\n======================================")
    print("Creating visualization")
    print("======================================")

    # --------------------------------------------------------
    # RGB
    #
    # Sentinel-2:
    # B04 = red
    # B03 = green
    # B02 = blue
    # --------------------------------------------------------

    rgb = np.stack(

        [
            features[:, :, 2],
            features[:, :, 1],
            features[:, :, 0],
        ],

        axis=-1
    )

    # --------------------------------------------------------
    # Normalize RGB
    # --------------------------------------------------------

    rgb_min = np.nanpercentile(
        rgb,
        2
    )

    rgb_max = np.nanpercentile(
        rgb,
        98
    )

    rgb = (
        rgb - rgb_min
    ) / (
        rgb_max - rgb_min
    )

    rgb = np.clip(
        rgb,
        0,
        1
    )

    # --------------------------------------------------------
    # Plot
    # --------------------------------------------------------

    plt.figure(
        figsize=(12, 6)
    )

    plt.subplot(
        1,
        2,
        1
    )

    plt.imshow(rgb)

    plt.title(
        "Sentinel-2 RGB"
    )

    plt.axis("off")

    plt.subplot(
        1,
        2,
        2
    )

    plt.imshow(
        classification
    )

    plt.title(
        "Seagrass Classification"
    )

    plt.axis("off")

    plt.tight_layout()

    plt.savefig(
        FIGURE_FILE,
        dpi=300
    )

    plt.show()

    print(
        "Figure saved:",
        FIGURE_FILE
    )


# ============================================================
# 15. MAIN WORKFLOW
# ============================================================

def main():

    global TRANSFORM_GLOBAL

    print(
        "\n"
        "====================================================\n"
        "       SENTINEL-2 SEAGRASS MAPPING WORKFLOW\n"
        "===================================================="
    )

    # --------------------------------------------------------
    # STEP 1
    # --------------------------------------------------------

    download_sentinel2()

    # --------------------------------------------------------
    # STEP 2
    # --------------------------------------------------------

    tif_file = find_sentinel_tiff()

    # --------------------------------------------------------
    # STEP 3
    #
    # Create training polygons from field observations.
    # --------------------------------------------------------

    if not TRAINING_GPKG.exists():

        create_training_polygons()

    # --------------------------------------------------------
    # STEP 4
    # --------------------------------------------------------

    training = (
        validate_training_data()
    )

    # --------------------------------------------------------
    # STEP 5
    # --------------------------------------------------------

    (
        features,
        scl,
        profile,
        transform,
        raster_crs
    ) = read_sentinel_image(
        tif_file
    )

    # Required globally by extract_training_pixels
    TRANSFORM_GLOBAL = transform

    # --------------------------------------------------------
    # STEP 6
    #
    # Mask cloud / invalid Sentinel-2 pixels.
    #
    # SCL classes:
    #
    # 0 = No data
    # 1 = Saturated/defective
    # 2 = Dark features
    # 3 = Cloud shadow
    # 4 = Vegetation
    # 5 = Bare soil
    # 6 = Water
    # 7 = Unclassified
    # 8 = Cloud medium probability
    # 9 = Cloud high probability
    # 10 = Thin cirrus
    # 11 = Snow/ice
    # --------------------------------------------------------

    invalid_scl = np.isin(

        scl,

        [
            0,
            1,
            3,
            8,
            9,
            10,
            11
        ]
    )

    features[
        invalid_scl
    ] = np.nan

    # --------------------------------------------------------
    # STEP 7
    # --------------------------------------------------------

    (
        X,
        y,
        groups
    ) = extract_training_pixels(

        features,

        training,

        raster_crs
    )

    # --------------------------------------------------------
    # STEP 8
    # --------------------------------------------------------

    model = train_model(
        X,
        y,
        groups
    )

    # --------------------------------------------------------
    # STEP 9
    # --------------------------------------------------------

    classification = classify_image(
        model,
        features
    )

    # --------------------------------------------------------
    # STEP 10
    # --------------------------------------------------------

    save_classification(
        classification,
        profile
    )

    # --------------------------------------------------------
    # STEP 11
    # --------------------------------------------------------

    calculate_seagrass_area(
        classification,
        transform
    )

    # --------------------------------------------------------
    # STEP 12
    # --------------------------------------------------------

    visualize_result(
        features,
        classification
    )

    print(
        "\n===================================================="
    )

    print(
        "WORKFLOW COMPLETED"
    )

    print(
        "===================================================="
    )


# ============================================================
# 16. RUN
# ============================================================

if __name__ == "__main__":

    main()