##Download and store GBIF occurrences of target species 

### 1. read arguments 

##For this script, the arguments that need to be defined are the target species (this is what is selected by the user)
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
      
      # Convert comma-separated values to vector
      if (grepl(",", value)) {
        value <- strsplit(value, ",")[[1]]
      }
      
      arg_list[[name]] <- value
    }
  }
  return(arg_list)
}

args_list <- parse_args(args)

# Access arguments
target_species <- args_list$target_species

##Example arguments for testing/running code
##target_species <- "Eriocheir sinensis" 

output_path <- "freshwater_sdm_IAS/outputs"
if (!dir.exists(output_path)) {
  dir.create(output_path, recursive = TRUE)
}


### 2. check and load packages / functions ------------

##packages
packages <- c("rgbif", "dplyr", "data.table", "terra", "rlog")

for (pkg in packages) {
  library(pkg, character.only = TRUE)
}

##script with custom functions
source("freshwater_sdm_IAS/scripts/zzz_functions.R")

### 3. download GBIF ------------

# set spatial extent of download -- only download occurrences from Europe 
# EU bounding box (Cyprus as eastern/southern limit)
europe_ext <- ext(-24.6, 35.65, 34.6, 72)
europe_bbox <- "POLYGON((-24.6 34.6, 35.65 34.6, 35.65 72, -24.6 72, -24.6 34.6))"

##download gbif data within european bounding box
gbif_dl <- download_gbif_data(target_species, path = output_path)

### 4. clean GBIF data ----------------

#import the downloaded occurrence data 
occ_dat <- gbif_dl %>% 
  rgbif::occ_download_import()

##clean gbif data
occ_dat_clean <- clean_gbif_data(occ_dat, target_species)


if (nrow(occ_dat_clean) < 30) {
  rlog::log_error("Not enough occurrence records for training a species distribution model.")
  stop("Model stopped: fewer than 30 cleaned occurrence records.")
}

### 5. add subcatchment ID - download from STAC S3 data bucket --------- 
### User setting and AWS credentials for accessing STAC S3 data bucket 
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

### load environmental data & european subcatchment id raster & define AOI early ----
cat("Loading European subcatchment raster from S3 bucket...\n")
eu_subc_local_tif <- tempfile(fileext = ".tif")
eu_subc_tif_object <- s3_client$get_object(Bucket = bucket, Key = eu_subc_tif_prefix)
writeBin(eu_subc_tif_object$Body, eu_subc_local_tif)
# Subcatchment raster 
subcatchment_raster <- terra::rast(eu_subc_local_tif) ##this needs to be changed to be able to read a tif -- rast? 


if (exists("subcatchment_raster") && !is.null(subcatchment_raster)) {
  cat("\nAdding subcatchment IDs and removing NAs...\n")
  
  pts <- vect(occ_dat_clean[, c("longitude", "latitude")], 
              geom = c("longitude", "latitude"), crs = "EPSG:4326")
  pts <- project(pts, crs(subcatchment_raster))
  
  # Extract and add IDs
  extracted <- terra::extract(subcatchment_raster, pts)
  occ_dat_clean$subcatchment_id <- extracted[, 2]
  
  # Report and remove NAs
  valid <- sum(!is.na(occ_dat_clean$subcatchment_id))
  missing <- sum(is.na(occ_dat_clean$subcatchment_id))
  
  cat("\n=== SUBCATCHMENT ASSIGNMENT ===\n")
  cat(sprintf("  ✓ Freshwater points (with subcatchment ID): %d (%.1f%%)\n", 
              valid, 100 * valid / nrow(occ_dat_clean)))
  cat(sprintf("  ✗ Marine/coastal points (no subcatchment ID): %d (%.1f%%)\n", 
              missing, 100 * missing / nrow(occ_dat_clean)))
  
  cat("\n  REASON FOR REMOVAL:\n")
  cat("  • Points are in marine/coastal waters within EU bounding box\n")
  cat("  • Outside catchment raster (only covers inland basins)\n\n")
  
  # Remove marine/coastal points
  occ_dat_clean <- occ_dat_clean[!is.na(occ_dat_clean$subcatchment_id), ]
  
  cat(sprintf("\n  Final freshwater dataset: %d records with valid subcatchment IDs\n", nrow(occ_dat_clean)))
  cat(sprintf("  Removed %d marine/coastal records\n\n", missing))
  
} else {
  stop("Subcatchment raster not found")
}

# Remove duplicates per subcatchment
sp_presence <- occ_dat_clean %>%
  distinct(subcatchment_id, .keep_all = TRUE) %>%
  mutate(presence = 1) %>%
  select(subcID = subcatchment_id, 
         species,
         longitude,
         latitude,
         presence)

sp_presence <- as.data.table(sp_presence)

if (nrow(sp_presence) < 30) {
  rlog::log_error("Not enough occurrence records for training a species distribution model.")
  stop("Model stopped: fewer than 30 unique subcatchment occurrence records.")
}

### 5. download GBIF data to disk ---------
fname <- file.path(output_path, "presence_subcatchments.csv")
write.csv(sp_presence, fname, row.names = FALSE)


### 6. remove GBIF downloaded zip file(s) -----------
gbif_zip_files <- list.files(
  output_path,
  pattern = "\\.zip$",
  full.names = TRUE
)

if (length(gbif_zip_files) > 0) {
  file.remove(gbif_zip_files)
  cat("Removed GBIF zip file(s):\n")
  print(basename(gbif_zip_files))
}
