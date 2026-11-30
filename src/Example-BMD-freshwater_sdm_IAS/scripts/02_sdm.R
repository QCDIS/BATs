##Random Forest SDM using GBIF occurrence data (and pseudo-absences) for Freshwater Realm - Invasive Alien Species

###1. Read arguments ---------------
# Get all arguments passed after the script name
args <- commandArgs(trailingOnly = TRUE)

# Parse named arguments in the form --name=value
parse_args <- function(args) {
  arg_list <- list()
  for (arg in args) {
    # Split on first '='
    if (grepl("=", arg)) {
      kv <- strsplit(arg, "=", fixed = TRUE)[[1]]
      name <- gsub("^--", "", kv[1])
      value <- kv[2]
      
      # Convert values separated by semi-colon to vector
      if (grepl(";", value)) {
        value <- strsplit(value, ";")[[1]]
      }
      
      arg_list[[name]] <- value
    }
  }
  return(arg_list)
}

args_list <- parse_args(args)

# Access arguments
target_species  <- args_list$target_species
climate_period <- args_list$climate_period ##have 3 periods: 1981-2010, 2041-2070, 2071-2100
aoi_wkt <- args_list$aoi_wkt. ##currently only have ssp370 downloaded 
 
spatial_scale <- args_list$spatial_scale ##3 scales: Europe, Country, and Natura2000 
selection <- args_list$selection

##Example arguments for testing/running code
#target_species <- "Eriocheir sinensis" 
# climate_period <- "1981-2010" 
#aoi_wkt <- "ssp370" ##currently only have ssp370 downloaded  - do we want to add other climate scenarios? 
#spatial_scale <- "Natura2000"
#selection <- "Lunnarna"

###2. check and load packages / functions  ---------
packages <- c("data.table", "terra", "caret", "randomForest", "pROC", "ggplot2", "gridExtra", "paws.storage", "jsonlite", "sf", "arrow", "dplyr")

library(patchwork) # needs to be set explicitly for renv to detect it
for (pkg in packages) {
  library(pkg, character.only = TRUE)
}

source("freshwater_sdm_IAS/scripts/zzz_functions.R")

### 3. User setting and AWS credentials for accessing STAC S3 data bucket -------------
bucket <- "bii-bmd-workflow-engine-production" 
region <- "eu-north-1" 


eu_subc_tif_prefix <- "hydrography90m/subcatchments_europe_cog.tif" 
eu_subc_tif_https <- sprintf(
  "https://%s.s3.%s.amazonaws.com/%s",
  bucket,
  region,
  eu_subc_tif_prefix
)
  
# ---- AWS credentials -------------------------------------------------------
##Access AWS credentials (note: will never be committed into repository, stored in local .env file)
if (file.exists(".env")) {
  dotenv::load_dot_env(".env")
  cat("Loaded environment variables from .env\n")
} else {
  cat("No .env file found; using existing environment variables\n")
}

aws_access_key_id <- Sys.getenv("AWS_ACCESS_KEY_ID")
aws_secret_access_key <- Sys.getenv("AWS_SECRET_ACCESS_KEY")
aws_session_token <- Sys.getenv("AWS_SESSION_TOKEN")

if (
  identical(aws_access_key_id, "PASTE_ACCESS_KEY_ID_HERE") ||
  identical(aws_secret_access_key, "PASTE_SECRET_ACCESS_KEY_HERE") ||
  aws_access_key_id == "" ||
  aws_secret_access_key == ""
) {
  stop("Paste AWS access key and secret key into the AWS credentials block.")
}


Sys.setenv(
  AWS_ACCESS_KEY_ID = aws_access_key_id,
  AWS_SECRET_ACCESS_KEY = aws_secret_access_key,
  AWS_DEFAULT_REGION = region
)

if (nzchar(aws_session_token)) {
  Sys.setenv(AWS_SESSION_TOKEN = aws_session_token)
} else {
  Sys.unsetenv("AWS_SESSION_TOKEN")
}


# ---- S3 client -------------------------------------------------------------
##this links to the BMD s3 bucket (STAC page)
s3_client <- paws.storage::s3(
  config = list(
    region = region,
    endpoint = sprintf("https://s3.%s.amazonaws.com", region)
  )
)




### 3. read in species data -----------
gbif_fname <- file.path("freshwater_sdm_IAS/outputs/presence_subcatchments.csv") ##this comes from 01_download script where download GBIF occurrences, deduplicated within subcatchment for the specific target species

sp_presence <- read.csv(gbif_fname)
sp_presence <- as.data.table(sp_presence)

### 4. load environmental data & european subcatchment id raster & define AOI early ----
cat("Loading European subcatchment raster from S3 bucket...\n")
eu_subc_local_tif <- tempfile(fileext = ".tif")
eu_subc_tif_object <- s3_client$get_object(Bucket = bucket, Key = eu_subc_tif_prefix)
writeBin(eu_subc_tif_object$Body, eu_subc_local_tif)
european_subc <- terra::rast(eu_subc_local_tif) ##this needs to be changed to be able to read a tif -- rast? 


# Load spatial boundaries from S3 bucket early for AOI filtering (before prediction)

# Define AOI and crop raster early
if (spatial_scale == "Europe") {
  aoi <- NULL
  aoi_rast <- european_subc
} else if (spatial_scale == "Country") {
  # Load spatial boundaries from S3 bucket 
  cat("Loading country boundaries from S3 bucket...\n")
  country_parq_prefix <- "countries/countries.parquet" 
  country_parq_https <- sprintf(
    "https://%s.s3.%s.amazonaws.com/%s",
    bucket,
    region,
    country_parq_prefix
  )
  
  countries_local_parquet <- tempfile(fileext = ".parquet")
  countries_parq_object <- s3_client$get_object(Bucket = bucket, Key = country_parq_prefix)
  writeBin(countries_parq_object$Body, countries_local_parquet)
  countries_raw <- arrow::read_parquet(countries_local_parquet, as_data_frame = TRUE)
  countries <-  countries_raw %>% 
    dplyr::rename(COUNTRY = name) %>%
    mutate(geometry = sf::st_as_sfc(geometry, crs = 4326)) %>% sf::st_as_sf()
  #define aoi
  aoi <- countries %>%
    filter(COUNTRY == selection)
  aoi_vect <- terra::vect(st_transform(aoi, crs(european_subc)))
  aoi_rast <- european_subc %>%
    crop(aoi_vect) %>%
    mask(aoi_vect)
} else if (spatial_scale == "Natura2000") {
  # Load spatial boundaries from S3 bucket 
  cat("Loading Natura2000 boundaries from S3 bucket...\n")
  n2000_parq_prefix <- "natura2000/Natura2000_end2024/NaturaSite_polygon.parquet" 
  n2000_parq_https <- sprintf(
    "https://%s.s3.%s.amazonaws.com/%s",
    bucket,
    region,
    n2000_parq_prefix
  )
  
  n2000_local_parquet <- tempfile(fileext = ".parquet")
  n2000_parq_object <- s3_client$get_object(Bucket = bucket, Key = n2000_parq_prefix)
  writeBin(n2000_parq_object$Body, n2000_local_parquet)
  n2000_raw <- arrow::read_parquet(n2000_local_parquet, as_data_frame = TRUE)
  nat2000 <-  n2000_raw %>% mutate(geometry = sf::st_as_sfc(geometry, crs = 3035)) %>% sf::st_as_sf() %>%
    sf::st_transform(4326)
  ##define aoi 
  aoi <- nat2000 %>%
    filter(SITENAME == selection)
  aoi_proj <- sf::st_transform(aoi, crs = 4326)
  aoi_vect <- terra::vect(aoi_proj)
  aoi_rast <- european_subc %>%
    crop(aoi_vect) %>%
    mask(aoi_vect)
}

# Extract unique subcatchment IDs from AOI raster for filtering env_data
aoi_subcIDs <- unique(as.numeric(values(aoi_rast)))
aoi_subcIDs <- aoi_subcIDs[!is.na(aoi_subcIDs)]
cat("AOI contains", length(aoi_subcIDs), "subcatchments \n")
cat("Loading climate variables from S3 bucket...\n")
clim_predictors <- c(
  "subcID",
  "bio02", "bio07", "bio08", "bio09", "bio10",
  "bio15", "bio16", "bio17"
)
##select climate file based on argument
climate_file <- if (climate_period == "1981-2010") {
  clim_parq_prefix <- "hydrography90m/climate/chelsa_1981_2010_observed.parquet"
  clim_parq_https <- sprintf(
    "https://%s.s3.%s.amazonaws.com/%s",
    bucket,
    region,
    clim_parq_prefix
  )
  clim_local_parquet <- tempfile(fileext = ".parquet")
  clim_parq_object <- s3_client$get_object(Bucket = bucket, Key = clim_parq_prefix)
  writeBin(clim_parq_object$Body, clim_local_parquet)
  climate_file <- arrow::read_parquet(clim_local_parquet,col_select = all_of(clim_predictors), as_data_frame = TRUE)
  

} else if (climate_period == "2041-2070"){
  clim_parq_prefix <- "hydrography90m/climate/chelsa_2041_2070_ssp370.parquet"
  clim_parq_https <- sprintf(
    "https://%s.s3.%s.amazonaws.com/%s",
    bucket,
    region,
    clim_parq_prefix
  )
  clim_local_parquet <- tempfile(fileext = ".parquet")
  clim_parq_object <- s3_client$get_object(Bucket = bucket, Key = clim_parq_prefix)
  writeBin(clim_parq_object$Body, clim_local_parquet)
  climate_file <- arrow::read_parquet(clim_local_parquet,col_select = all_of(clim_predictors), as_data_frame = TRUE)

  
} else if (climate_period == "2071-2100"){
  clim_parq_prefix <- "hydrography90m/climate/chelsa_2071_2100_ssp370.parquet"
  clim_parq_https <- sprintf(
    "https://%s.s3.%s.amazonaws.com/%s",
    bucket,
    region,
    clim_parq_prefix
  )
  clim_local_parquet <- tempfile(fileext = ".parquet")
  clim_parq_object <- s3_client$get_object(Bucket = bucket, Key = clim_parq_prefix)
  writeBin(clim_parq_object$Body, clim_local_parquet)
  climate_file <- arrow::read_parquet(clim_local_parquet,col_select = all_of(clim_predictors), as_data_frame = TRUE)
  
}

##Read in hydrography txt
cat("Loading hydrography variables from S3 bucket...\n")
hyd_predictors <- c(
  "subcID",
  "cti", "spi", "str_slope", "str_order", "elev_to_outlet"
)
hyd_parq_prefix <- "hydrography90m/hydrography/hydrography_v1.parquet"
hyd_parq_https <- sprintf(
  "https://%s.s3.%s.amazonaws.com/%s",
  bucket,
  region,
  hyd_parq_prefix
)
hyd_local_parquet <- tempfile(fileext = ".parquet")
hyd_parq_object <- s3_client$get_object(Bucket = bucket, Key = hyd_parq_prefix)
writeBin(hyd_parq_object$Body, hyd_local_parquet)
hyd <- arrow::read_parquet(hyd_local_parquet,   col_select = all_of(hyd_predictors), as_data_frame = TRUE)

##Read in landcover txt
cat("Loading landcover variables from S3 bucket...\n")
lc_predictors <- c(
  "subcID",
  "cropland", "forest", "shrub", "grassland", "urban", "bare"
)
lc_parq_prefix <- "hydrography90m/landcover/landcover_2020.parquet"
lc_parq_https <- sprintf(
  "https://%s.s3.%s.amazonaws.com/%s",
  bucket,
  region,
  lc_parq_prefix
)
lc_local_parquet <- tempfile(fileext = ".parquet")
lc_parq_object <- s3_client$get_object(Bucket = bucket, Key = lc_parq_prefix)
writeBin(lc_parq_object$Body, lc_local_parquet)
lc <- arrow::read_parquet(lc_local_parquet,col_select = all_of(lc_predictors), as_data_frame = TRUE)


# Read in and merge data and select predictor variables 
env_data <- climate_file %>%
  dplyr::left_join(hyd, by = "subcID") %>%
  dplyr::left_join(lc, by = "subcID")

# Keep only selected predictors and remove NAs
predictors <- c("bio02", "bio07", "bio08", "bio09", "bio10", 
                "bio15", "bio16", "bio17",
                "cti", "spi", "str_slope", "str_order", "elev_to_outlet",
                "cropland", "forest", "shrub", "grassland", "urban", "bare")

env_data <- env_data %>%
  select(subcID, all_of(predictors)) %>%
  na.omit() %>%
  as.data.table()


### 5. sample background  ----------
##sample background (pseudo-absences)
set.seed(123)

# Apply 10,000 background points
background_size <- 10000

# Background sampling (exclude presence subcatchments)
background_pool <- env_data[!subcID %in% sp_presence$subcID] ##still maybe combine env data? 

# Sample background points (pseudo-absences)
background_points <- background_pool[sample(.N, background_size), .(subcID)]
background_points[, `:=`(presence = 0, status = "absence")]

# Prepare presence data
presence_data <- copy(sp_presence)[, `:=`(presence = 1, status = "presence")]

# Combine data
sp_data <- rbind(
  presence_data[, .(subcID, presence, status)],
  background_points[, .(subcID, presence, status)]
)


# Create model data (sp.data & env.data)
model_data <- merge(sp_data, env_data, by = "subcID")


## 6. Train-test split and hypertune parameters -------------

# Use stratified splitting to maintain class distribution
train_indices <- caret::createDataPartition(model_data$presence, 
                                     p = 0.7, 
                                     list = FALSE)
train_data <- model_data[train_indices]
test_data <- model_data[-train_indices]


# Hyperparameter tunning
cat("Starting hyperparameter tuning for Random Forest model...\n")
best_params <- hyperparameter_tuning(train_data)


## 7. Train model and evaluate -----------
cat("Training Random Forest model with parameters: mtry =", best_params$mtry, "ntree =", best_params$ntree, "nodesize =", best_params$nodesize, "\n")

# Determine appropriate sample size for balanced training
presence_count_train <- sum(train_data$presence == 1)
background_count_train <- sum(train_data$presence == 0)

# Use balanced sampling: all presences + equal number of backgrounds
balanced_samp_size <- min(presence_count_train, 10000)  # Cap at 10,000 for efficiency

##Run random forest model
rf_model <- rf_model(train_data, best_params, balanced_samp_size)

print(rf_model)

##Model evaluation 
# Predict on test set
cat("Evaluating model on test data...\n")
test_probs <- predict(rf_model, 
                      test_data[, .(bio02, bio07, bio08, bio09, bio10, 
                                    bio15, bio16, bio17,
                                    cti, spi, str_slope, str_order, elev_to_outlet,
                                    cropland, forest, shrub, grassland, urban, bare)], 
                      type = "prob")[, "1"]

# ROC analysis
roc_test <- roc(test_data$presence, test_probs)
test_auc <- auc(roc_test)

optimal_thresh <- coords(roc_test, "best", ret = "threshold")$threshold

# Classification at optimal threshold
test_pred_class <- ifelse(test_probs > optimal_thresh, 1, 0)
conf_matrix <- table(Actual = test_data$presence, Predicted = test_pred_class)

# Calculate metrics
TN <- conf_matrix[1,1]
FP <- conf_matrix[1,2]
FN <- conf_matrix[2,1]
TP <- conf_matrix[2,2]

accuracy <- (TP + TN) / sum(conf_matrix)
sensitivity <- TP / (TP + FN)  # True Positive Rate (Recall)
specificity <- TN / (TN + FP)  # True Negative Rate
precision <- TP / (TP + FP)    # Positive Predictive Value
f1_score <- 2 * (precision * sensitivity) / (precision + sensitivity)
TSS <- sensitivity + specificity - 1


###Overfitting analysis 
# Training predictions
train_probs <- predict(rf_model, 
                       train_data[, ..predictors], 
                       type = "prob")[, "1"]

# Calculate AUC for both sets
train_auc <- auc(roc(train_data$presence, train_probs, quiet = TRUE))
test_auc <- auc(roc(test_data$presence, test_probs, quiet = TRUE))

# Calculate accuracy for both sets
train_pred_class <- ifelse(train_probs > optimal_thresh, 1, 0)
test_pred_class <- ifelse(test_probs > optimal_thresh, 1, 0)

train_acc <- mean(train_pred_class == train_data$presence)

test_acc <- mean(test_pred_class == test_data$presence)

# Create results table
results <- data.frame(
  Dataset = c("Training", "Test"),
  Samples = c(nrow(train_data), nrow(test_data)),
  Presence = c(sum(train_data$presence), sum(test_data$presence)),
  Background = c(sum(train_data$presence == 0), sum(test_data$presence == 0)),
  AUC = round(c(train_auc, test_auc), 4),
  Accuracy = round(c(train_acc, test_acc), 4)
)

# Calculate gaps
results$AUC_Gap <- c(NA, round(train_auc - test_auc, 4))
results$Accuracy_Gap <- c(NA, round(train_acc - test_acc, 4))

auc_gap <- train_auc - test_auc

##stakeholder summary statistics (we can update this based on user feedback in terms of what is most valuable output)
stakeholder_summary <- data.frame(
  species = target_species,
  
  known_occurrence_detection = paste0(round(sensitivity * 100, 1), "%"),
  
  background_separation = case_when(
    test_auc >= 0.8 ~ "Good",
    test_auc >= 0.7 ~ "Moderate",
    TRUE ~ "Weak"
  ),
  
  overfitting_risk = case_when(
    auc_gap < 0.05 ~ "Low",
    auc_gap < 0.10 ~ "Moderate",
    TRUE ~ "High"
  ),
  
  overall_confidence = case_when(
    test_auc >= 0.8 & sensitivity >= 0.8 & auc_gap < 0.05 ~ "High",
    test_auc >= 0.7 & sensitivity >= 0.6 & auc_gap < 0.10 ~ "Medium",
    TRUE ~ "Low"
  )
)

#Model confidence summarizes how well the model detects known occurrences, distinguishes them from sampled background locations, and avoids overfitting. 
#These categories are intended to guide interpretation of habitat suitability maps, not to represent true occurrence probability.

 ## 8. Variable Importance Analysis ----------------
 cat("Calculating variable importance...\n")
var_importance <- randomForest::importance(rf_model)
#print(var_importance)

# Calculate relative importance percentages
imp_df <- as.data.frame(var_importance)
imp_df$Variable <- rownames(imp_df)
imp_df

# Full names of predictors
var_labels <- c(
  "bio02" = "Mean diurnal range",
  "bio07" = "Temperature annual range",
  "bio08" = "Mean temp of wettest quarter",
  "bio09" = "Mean temp of driest quarter",
  "bio10" = "Mean temp of warmest quarter",
  "bio15" = "Precipitation seasonality",
  "bio16" = "Precip of wettest quarter",
  "bio17" = "Precip of driest quarter",
  "cti" = "Compound topographic index",
  "spi" = "Stream power index",
  "str_slope" = "Stream slope",
  "str_order" = "Stream order",
  "elev_to_outlet" = "Elevation to outlet",
  "cropland" = "Cropland",
  "forest" = "Forest",
  "shrub" = "Shrubland",
  "grassland" = "Grassland",
  "urban" = "Urban area",
  "bare" = "Bare land"
)

imp_df$FullName <- var_labels[match(imp_df$Variable, names(var_labels))]

# Using MeanDecreaseAccuracy for interpretation
total_importance <- sum(imp_df$MeanDecreaseAccuracy)
imp_df$Pct_Importance <- (imp_df$MeanDecreaseAccuracy / total_importance) * 100

# Sort by importance
imp_df <- imp_df[order(-imp_df$Pct_Importance), ]


p_importance <- variable_importance_plot(imp_df)
p_importance



## 9. Response curves of habitat suitability to the predictors -----------
cat("Generating habitat suitability response curves...\n")
response_curves <- habitat_suitability_response_curves(train_data, rf_model, predictors)

# Create separate plots for each variable type

# Define predictor groups
climate_vars <- c("bio02", "bio07", "bio08", "bio09", "bio10", "bio15", "bio16", "bio17")
hydro_vars <- c("cti", "spi", "str_slope", "str_order", "elev_to_outlet")
landcover_vars <- c("cropland", "forest", "shrub", "grassland", "urban", "bare")

# Consistent styling
base_font_size <- 10
axis_title_size <- 10
axis_text_size <- 9
text_color <- "black"


# Create plots for each group
# 1. Bioclimatical predictors' plot
climate_plot <- create_group_plots(climate_vars, "Bioclimatic predictors", 
                                   "darkorange", "orange", ncol = 2)

# 2. Hydrotopographic predictors' plot
hydro_plot <- create_group_plots(hydro_vars, "Hydrotopographic predictors", 
                                 "steelblue", "lightblue", ncol = 2)

# 3. LCLU's plot
landcover_plot <- create_group_plots(landcover_vars, "Land cover & use", 
                                     "forestgreen", "lightgreen", ncol = 2)


## 10.  Habitat suitability prediction & mapping --------------
cat("Predicting habitat suitability across the requested area...\n")
# Filter environmental data to AOI ONLY for prediction (to reduce volume from 40M to subset)
env_data_pred <- env_data
if (!is.null(aoi)) {
  cat("Filtering environmental data to AOI for prediction...\n")
  cat("  Before filtering:", nrow(env_data_pred), "rows\n")
  env_data_pred <- env_data_pred[subcID %in% aoi_subcIDs]
  cat("  After filtering:", nrow(env_data_pred), "rows\n")
}

#habitat suitability prediction based on selected climate scenario 
hs_prediction <- predict_chunk(env_data_pred, rf_model)
# Create prediction table
dist.pred <- data.table(
  subcID = env_data_pred$subcID,
  probability = hs_prediction
)
# Convert probability to percentage (0-100) for raster visualization
dist.pred$hs_prob <- as.integer(dist.pred$probability * 100)

##Map habitat suitability 
# Use data.table join for efficient mapping
rast_vals_dt <- data.table(subcID = as.integer(values(aoi_rast)))
pred_vals <- dist.pred[rast_vals_dt, on = "subcID"]

# Assign predictions directly to raster
hs_rast <- aoi_rast
values(hs_rast) <- pred_vals$hs_prob

### 11.  write outputs  -------------------
cat("Saving outputs \n")
output_dir <- "freshwater_sdm_IAS/outputs/"

##Plot of relative variable importance 
ggsave(filename = file.path(output_dir, paste0(target_species, "_", climate_period, "_variable_importance_plot.tif")),
       plot = p_importance
)

ggsave(filename = file.path(output_dir, paste0(target_species, "_", climate_period, "_climate_predictor_suitability.tif")),
       plot = climate_plot
)

ggsave(filename = file.path(output_dir, paste0(target_species, "_", climate_period, "_hydrography_predictor_suitability.tif")),
       plot = hydro_plot
)
ggsave(filename = file.path(output_dir, paste0(target_species, "_", climate_period, "_landuse_predictor_suitability.tif")),
  plot = landcover_plot
)


# save map - both tif spatial data and map image 
writeRaster(
  hs_rast,
  file.path(output_dir, paste0(target_species, "_", climate_period, "_habitat_suitability.tif")),
  overwrite = TRUE,
  gdal = c("BIGTIFF=YES")
)



## save stakeholder summary csv
write.csv(stakeholder_summary, file.path(output_dir, paste0(target_species, "_", climate_period, "_suitability_summary.csv")), row.names = FALSE )


