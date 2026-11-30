# Freshwater SDM

Species distribution modelling workflow for freshwater species.

## Requirements

- Docker & Docker Compose
- GBIF credentials to retrieve species occurrence data
- AWS credentials for the s3 bucket that contains the relevant input files for the workflow

## Configuration

Create a `.env` file in the repository root:

```text
GBIF_USER=your_gbif_username
GBIF_PASSWORD=your_gbif_password
GBIF_MAIL=your_email
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_SESSION_TOKEN=your_session_token
```

## Run

Download species occurrence data:

```bash
docker compose run --rm r_gbif
```

Run the species distribution model:

```bash
docker compose run --rm r_sdm
```

## Outputs

Results are written to the `outputs/` directory:

- `species_climateperiod_habitat_suitability.tif`: raster of habitat suitability for given species, climate period and spatial scale
- `species_climateperiod_climate_predictor_suitability.tif`: suitability plots of climate predictors
- `species_climateperiod_hydrography_predictor_suitability.tif`: suitability plots of hydrographic predictors
- `species_climateperiod_landuse_predictor_suitability.tif`: suitability plots of landuse predictors
- `species_climateperiod_suitability_summary.csv`: summary table of model outputs interpretable for stakeholders (can adjust)
- `species_climateperiod_variable_importance_plot.tif`: plot of variable importance ranking 
- `presence_subcatchments.csv`: european occurrences for given target species, deduplicated within subcatchments


