#-----------------------------------------------------------------------------------------------------
# Environmental data preprocessing for European freshwater systems - BMD Project
#-----------------------------------------------------------------------------------------------------

##install hydrographr 
#library(remotes)
#remotes::install_github("glowabio/hydrographr")

# Libraries
library(hydrographr) ##note: hydrographr also requires that GRASS GIS, GDAL, and pktools are installed, see installation guide: https://glowabio.github.io/hydrographr/articles/hydrographr.html
library(data.table)
library(terra)
library(dplyr)
library(purrr)

# Select main working folder
##set main directory 
main_fr <- "BAT_sdm_IAS/"
# Create sub-folder for environmental data
env <- file.path(main_fr, "env.data")
dir.create(env, showWarnings = FALSE, recursive = TRUE)

#-----------------------------------------------------------------------------------------------------
# Download and merge subcatchment rasters (tiles) - NOTE: once downloaded once, don't need to re-run
#-----------------------------------------------------------------------------------------------------

# Define tile IDs covering European countries
tile_id <-c("h14v00","h14v02", "h14v04",
            "h16v00", "h16v02","h16v04",
            "h18v00","h18v02","h18v04",
            "h20v00","h20v02","h20v04")

# Download subcatchment raster tiles
download_tiles(variable = c("sub_catchment"),
               tile_id = tile_id, 
               file_format = "tif",
               download_dir = env)

# Merge downloaded tiles into single subcatchment raster
merge_tiles(
  tile_dir = file.path(env, "r.watershed", "sub_catchment_tiles20d"),
  tile_names = list.files(file.path(env, "r.watershed", "sub_catchment_tiles20d"), 
                          pattern = "\\.tif$", full.names = FALSE),
  out_dir = env,
  file_name = "subcatchments.tif",
  read = FALSE, 
  bigtiff = TRUE
)

# Clean up temporary download folder
unlink("r.watershed", recursive = TRUE)

#-----------------------------------------------------------------------------------------------------
# Process subcatchments.tif to European extent only
#-----------------------------------------------------------------------------------------------------

# Load subcatchment.tif
subcatchments <- rast(file.path(env, "subcatchments.tif"))

# Crop raster to European extent using bounding box
europe_ext <- ext(-24.6, 35.65, 34.6, 72)
subcatchments_europe <- crop(subcatchments, europe_ext)

# Save cropped European raster
writeRaster(subcatchments_europe, file.path(main_fr, "inputs/subcatchments_europe.tif"), overwrite = TRUE)

#-----------------------------------------------------------------------------------------------------
# Extract subcatchment IDs
#-----------------------------------------------------------------------------------------------------

# Extract subcatchment IDs from cropped European raster
subc_ids <- extract_ids(subc_layer = file.path(main_fr, "inputs/subcatchments_europe.tif"))
head(subc_ids)
dim(subc_ids)

#-----------------------------------------------------------------------------------------------------
# Preprocessing bioclim data
#-----------------------------------------------------------------------------------------------------

# Function: process_bioclim_variable
# Extract bioclim variable
# remove duplicated subcID + filter to Europe + unit conversion

process_bioclim_variable <- function(bio_var) {
  tile_files <- list_bio_tiles(bio_var)
  cat("Processing", bio_var, "with duplicate removal and unit conversion...\n")
  # Read all tiles
  tile_data_list <- lapply(tile_files, function(f) {
    cat("  Reading:", basename(f), "\n")
    fread(f, select = c("subcID", "mean"))
  })
  # Combine all tiles
  combined_data <- rbindlist(tile_data_list)
  # Remove subcID duplicates
  unique_data <- unique(combined_data, by = "subcID")
  # Keep only subcatchments in European bbox
  unique_data <- unique_data[subcID %in% subc_ids$subcatchment_id, ]
  # Apply unit conversion for bioclim variables
  if (bio_var %in% c("bio01", "bio05", "bio06", "bio08", "bio09", "bio10", "bio11")) {
    unique_data[, mean := (mean * 0.1) - 273.15]
  } else if (bio_var %in% c("bio02", "bio03", "bio07")) {
    unique_data[, mean := mean * 0.1]
  } else if (bio_var == "bio04") {
    unique_data[, mean := (mean * 0.1 / 100)]
  } else if (bio_var %in% c("bio12", "bio13", "bio14", "bio15", "bio16", "bio17", "bio18", "bio19")) {
    unique_data[, mean := mean * 0.1]
  }
  # Rename column
  setnames(unique_data, "mean", bio_var)
  cat("  Result: ", nrow(unique_data), "unique subcatchments (removed", 
      nrow(combined_data) - nrow(unique_data), "duplicates)\n\n")
  return(unique_data)
}

# Function: merge_bioclim_variables
# Merge multiple bioclim variables by subcID (chunked for memory safety)

merge_bioclim_variables <- function(..., output_file, chunk_size = 1000000) {
  data_list <- list(...)
  data_list <- data_list[!sapply(data_list, is.null)]
  if (length(data_list) == 0) return(NULL)
  total_rows <- nrow(data_list[[1]])
  cat("Total rows to process:", format(total_rows, big.mark = ","), "\n")
  cat("Chunk size:", format(chunk_size, big.mark = ","), "\n")
  cat("Number of chunks:", ceiling(total_rows / chunk_size), "\n\n")
  # Process in chunks
  for(chunk_start in seq(1, total_rows, by = chunk_size)) {
    chunk_end <- min(chunk_start + chunk_size - 1, total_rows)
    cat("Processing chunk", chunk_start, "to", chunk_end, "... ")
    # Extract the same chunk from all datasets
    chunk_data <- lapply(data_list, function(dt) {
      dt[chunk_start:chunk_end]
    })
    # Merge this chunk
    merged_chunk <- Reduce(function(x, y) {
      merge(x, y, by = "subcID", all = TRUE)
    }, chunk_data)
    # Write to file
    if(chunk_start == 1) {
      fwrite(merged_chunk, output_file)
    } else {
      fwrite(merged_chunk, output_file, append = TRUE)
    }
    cat("Done\n")
    # Clean up chunk memory
    rm(chunk_data, merged_chunk)
    gc()
  }
  cat("\n successfully saved", total_rows, "records to:", output_file, "\n")
  return(fread(output_file))
}

# Preprocessing bioclim data for 1981-2010 (observed)

# Download 19 bioclim variables for 1981-2010
download_observed_climate_tables(
  subset = c("bio01_1981-2010_observed", "bio02_1981-2010_observed", 
             "bio03_1981-2010_observed", "bio04_1981-2010_observed",
             "bio05_1981-2010_observed", "bio06_1981-2010_observed",
             "bio07_1981-2010_observed", "bio08_1981-2010_observed", 
             "bio09_1981-2010_observed", "bio10_1981-2010_observed", 
             "bio11_1981-2010_observed", "bio12_1981-2010_observed",
             "bio13_1981-2010_observed", "bio14_1981-2010_observed",
             "bio15_1981-2010_observed", "bio16_1981-2010_observed",
             "bio17_1981-2010_observed", "bio18_1981-2010_observed",
             "bio19_1981-2010_observed"),
  tile_ids = tile_id,
  download = TRUE,
  download_dir = env,
  file_format = "txt",
  delete_zips = TRUE,
  ignore_missing = FALSE,
  tempdir = NULL,
  quiet = FALSE
)

# Function to list bioclim tile files (1981-2010)
list_bio_tiles <- function(bio_var) {
  bio_folder <- file.path(env, "chelsa_bioclim_v2_1/1981-2010_observed", bio_var)
  if (!dir.exists(bio_folder)) {
    cat("Folder not found:", bio_folder, "\n")
    return(NULL)
  }
  tile_files <- list.files(bio_folder, pattern = "\\.txt$", full.names = TRUE)
  cat(bio_var, "- Found", length(tile_files), "tile files\n")
  if (length(tile_files) > 0) {
    print(basename(tile_files))
  }
  return(tile_files)
}

# Read all 19 bioclim variables for 1981-2010 (observed)
bio01_current <- process_bioclim_variable("bio01")
bio02_current <- process_bioclim_variable("bio02")
bio03_current <- process_bioclim_variable("bio03")
bio04_current <- process_bioclim_variable("bio04")
bio05_current <- process_bioclim_variable("bio05")
bio06_current <- process_bioclim_variable("bio06")
bio07_current <- process_bioclim_variable("bio07")
bio08_current <- process_bioclim_variable("bio08")
bio09_current <- process_bioclim_variable("bio09")
bio10_current <- process_bioclim_variable("bio10")
bio11_current <- process_bioclim_variable("bio11")
bio12_current <- process_bioclim_variable("bio12")
bio13_current <- process_bioclim_variable("bio13")
bio14_current <- process_bioclim_variable("bio14")
bio15_current <- process_bioclim_variable("bio15")
bio16_current <- process_bioclim_variable("bio16")
bio17_current <- process_bioclim_variable("bio17")
bio18_current <- process_bioclim_variable("bio18")
bio19_current <- process_bioclim_variable("bio19")

# Merge all bioclim data and save to "env.data" folder
climate_1981_2010 <- merge_bioclim_variables(
  bio01_current, bio02_current, bio03_current, bio04_current, bio05_current,
  bio06_current, bio07_current, bio08_current, bio09_current, bio10_current,
  bio11_current, bio12_current, bio13_current, bio14_current, bio15_current,
  bio16_current, bio17_current, bio18_current, bio19_current,
  output_file = file.path(main_fr, "inputs/climate_1981-2010.txt")
)

# Clean up large files no longer needed
rm(bio01_current, bio02_current, bio03_current, bio04_current, bio05_current,
   bio06_current, bio07_current, bio08_current, bio09_current, bio10_current,
   bio11_current, bio12_current, bio13_current, bio14_current, bio15_current,
   bio16_current, bio17_current, bio18_current, bio19_current)

rm(climate_1981_2010)

# Remove temporary bioclim folder (Optional)
#unlink(file.path(env, "chelsa_bioclim_v2_1"), recursive = TRUE)

# Preprocessing bioclim data for 2041-2070 (projected)

# Download 19 bioclim variables for 2041-2070 (SSP370 & MPI-ESM climate model)
download_projected_climate_tables(
  subset = c("bio01_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio02_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio03_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio04_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio05_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio06_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio07_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio08_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio09_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio10_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio11_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio12_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio13_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio14_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio15_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio16_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio17_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio18_2041-2070_mpi-esm1-2-hr_ssp370_v2_1",
             "bio19_2041-2070_mpi-esm1-2-hr_ssp370_v2_1"),
  tile_ids = tile_id,
  download = TRUE,
  download_dir = env,
  file_format = "txt",
  delete_zips = TRUE,
  ignore_missing = FALSE,
  tempdir = NULL,
  quiet = FALSE
)

# Function to list bioclim tile files
list_bio_tiles <- function(bio_var) {
  bio_folder <- file.path(env, "chelsa_bioclim_v2_1/2041-2070_projected", bio_var)
  if (!dir.exists(bio_folder)) {
    cat("Folder not found:", bio_folder, "\n")
    return(NULL)
  }
  tile_files <- list.files(bio_folder, pattern = "\\.txt$", full.names = TRUE)
  cat(bio_var, "- Found", length(tile_files), "tile files\n")
  if (length(tile_files) > 0) {
    print(basename(tile_files))
  }
  return(tile_files)
}

# Read all 19 bioclim variables for 2041-2070 (SSP370)
bio01_2041_2070 <- process_bioclim_variable("bio01")
bio02_2041_2070 <- process_bioclim_variable("bio02")
bio03_2041_2070 <- process_bioclim_variable("bio03")
bio04_2041_2070 <- process_bioclim_variable("bio04")
bio05_2041_2070 <- process_bioclim_variable("bio05")
bio06_2041_2070 <- process_bioclim_variable("bio06")
bio07_2041_2070 <- process_bioclim_variable("bio07")
bio08_2041_2070 <- process_bioclim_variable("bio08")
bio09_2041_2070 <- process_bioclim_variable("bio09")
bio10_2041_2070 <- process_bioclim_variable("bio10")
bio11_2041_2070 <- process_bioclim_variable("bio11")
bio12_2041_2070 <- process_bioclim_variable("bio12")
bio13_2041_2070 <- process_bioclim_variable("bio13")
bio14_2041_2070 <- process_bioclim_variable("bio14")
bio15_2041_2070 <- process_bioclim_variable("bio15")
bio16_2041_2070 <- process_bioclim_variable("bio16")
bio17_2041_2070 <- process_bioclim_variable("bio17")
bio18_2041_2070 <- process_bioclim_variable("bio18")
bio19_2041_2070 <- process_bioclim_variable("bio19")

# Merge all bioclim data for 2041-2070 (SSP370) and save to "env.data" folder
climate_2041_2070 <- merge_bioclim_variables(
  bio01_2041_2070, bio02_2041_2070, bio03_2041_2070, bio04_2041_2070, bio05_2041_2070,
  bio06_2041_2070, bio07_2041_2070, bio08_2041_2070, bio09_2041_2070, bio10_2041_2070,
  bio11_2041_2070, bio12_2041_2070, bio13_2041_2070, bio14_2041_2070, bio15_2041_2070,
  bio16_2041_2070, bio17_2041_2070, bio18_2041_2070, bio19_2041_2070,
  output_file = file.path(main_fr, "inputs/climate_2041-2070_ssp370.txt")
)

# Clean up large files no longer needed
rm(bio01_2041_2070, bio02_2041_2070, bio03_2041_2070, bio04_2041_2070, bio05_2041_2070,
   bio06_2041_2070, bio07_2041_2070, bio08_2041_2070, bio09_2041_2070, bio10_2041_2070,
   bio11_2041_2070, bio12_2041_2070, bio13_2041_2070, bio14_2041_2070, bio15_2041_2070,
   bio16_2041_2070, bio17_2041_2070, bio18_2041_2070, bio19_2041_2070)

rm(climate_2041_2070)

# Remove temporary bioclim folder
#unlink(file.path(env, "chelsa_bioclim_v2_1"), recursive = TRUE)

# Preprocessing bioclim data for 2071-2100 (projected)

# Download 19 bioclim variables for 2071-2100 (SSP370 & MPI-ESM climate model)
download_projected_climate_tables(
  subset = c("bio01_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio02_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio03_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio04_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio05_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio06_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio07_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio08_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio09_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio10_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio11_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio12_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio13_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio14_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio15_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio16_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio17_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio18_2071-2100_mpi-esm1-2-hr_ssp370_v2_1",
             "bio19_2071-2100_mpi-esm1-2-hr_ssp370_v2_1"),
  tile_ids = tile_id,
  download = TRUE,
  download_dir = env,
  file_format = "txt",
  delete_zips = TRUE,
  ignore_missing = FALSE,
  tempdir = NULL,
  quiet = FALSE
)

# Function to list bioclim tile files
list_bio_tiles <- function(bio_var) {
  bio_folder <- file.path(env, "chelsa_bioclim_v2_1/2071-2100_projected", bio_var)
  if (!dir.exists(bio_folder)) {
    cat("Folder not found:", bio_folder, "\n")
    return(NULL)
  }
  tile_files <- list.files(bio_folder, pattern = "\\.txt$", full.names = TRUE)
  cat(bio_var, "- Found", length(tile_files), "tile files\n")
  if (length(tile_files) > 0) {
    print(basename(tile_files))
  }
  return(tile_files)
}

# Read all 19 bioclim variables for 2071-2100 (SSP370)
bio01_2071_2100 <- process_bioclim_variable("bio01")
bio02_2071_2100 <- process_bioclim_variable("bio02")
bio03_2071_2100 <- process_bioclim_variable("bio03")
bio04_2071_2100 <- process_bioclim_variable("bio04")
bio05_2071_2100 <- process_bioclim_variable("bio05")
bio06_2071_2100 <- process_bioclim_variable("bio06")
bio07_2071_2100 <- process_bioclim_variable("bio07")
bio08_2071_2100 <- process_bioclim_variable("bio08")
bio09_2071_2100 <- process_bioclim_variable("bio09")
bio10_2071_2100 <- process_bioclim_variable("bio10")
bio11_2071_2100 <- process_bioclim_variable("bio11")
bio12_2071_2100 <- process_bioclim_variable("bio12")
bio13_2071_2100 <- process_bioclim_variable("bio13")
bio14_2071_2100 <- process_bioclim_variable("bio14")
bio15_2071_2100 <- process_bioclim_variable("bio15")
bio16_2071_2100 <- process_bioclim_variable("bio16")
bio17_2071_2100 <- process_bioclim_variable("bio17")
bio18_2071_2100 <- process_bioclim_variable("bio18")
bio19_2071_2100 <- process_bioclim_variable("bio19")

# Merge all bioclim data for 2071-2100 (SSP370) and save to "env.data" folder
climate_2071_2100 <- merge_bioclim_variables(
  bio01_2071_2100, bio02_2071_2100, bio03_2071_2100, bio04_2071_2100, bio05_2071_2100,
  bio06_2071_2100, bio07_2071_2100, bio08_2071_2100, bio09_2071_2100, bio10_2071_2100,
  bio11_2071_2100, bio12_2071_2100, bio13_2071_2100, bio14_2071_2100, bio15_2071_2100,
  bio16_2071_2100, bio17_2071_2100, bio18_2071_2100, bio19_2071_2100,
  output_file = file.path(main_fr, "inputs/climate_2071-2100_ssp370.txt")
)

# Clean up large files no longer needed
rm(bio01_2071_2100, bio02_2071_2100, bio03_2071_2100, bio04_2071_2100, bio05_2071_2100,
   bio06_2071_2100, bio07_2071_2100, bio08_2071_2100, bio09_2071_2100, bio10_2071_2100,
   bio11_2071_2100, bio12_2071_2100, bio13_2071_2100, bio14_2071_2100, bio15_2071_2100,
   bio16_2071_2100, bio17_2071_2100, bio18_2071_2100, bio19_2071_2100)

rm(climate_2071_2100)

# Remove temporary bioclim folder
#unlink(file.path(env, "chelsa_bioclim_v2_1"), recursive = TRUE)

#-----------------------------------------------------------------------------------------------------
# Preprocessing land cover and land use (lclu) data
#-----------------------------------------------------------------------------------------------------

# Downloading lclu data for latest available year
download_landcover_tables(
  base_vars = c("c10","c20","c50","c60","c70","c80","c90","c120","c130","c190","c200"),
  years = c("2020"),
  tile_ids = tile_id,
  download = TRUE,
  download_dir = env,
  file_format = "txt",
  delete_zips = TRUE,
  ignore_missing = FALSE,
  tempdir = NULL,
  quiet = FALSE
)

# Function - process_lc_variable
# Extract lclu:
# remove duplicated subcID + filter to Europe

process_lc_variable <- function(lc_var) {
  # Define folder path
  lc_folder <- file.path(env, "esa_cci_landcover_v2_1_1", lc_var)
  if (!dir.exists(lc_folder)) {
    cat("Folder not found:", lc_folder, "\n")
    return(NULL)
  }
  tile_files <- list.files(lc_folder, pattern = "\\.txt$", full.names = TRUE)
  cat(lc_var, "- Found", length(tile_files), "tile files\n")
  if (length(tile_files) == 0) {
    cat("No tile files found for", lc_var, "\n")
    return(NULL)
  }
  if (length(tile_files) > 0) {
    print(basename(tile_files))
  }
  cat("Processing", lc_var, "with duplicate removal and filtering to Europe...\n")
  # Read all tiles
  tile_data_list <- lapply(tile_files, function(f) {
    cat("  Reading:", basename(f), "\n")
    fread(f, select = c("subcID", paste0(lc_var, "_y2020")))
  })
  # Combine all tiles
  combined_data <- rbindlist(tile_data_list)
  # Remove duplicates
  unique_data <- unique(combined_data, by = "subcID")
  # Keep only subcatchments in European bbox
  unique_data <- unique_data[subcID %in% subc_ids$subcatchment_id, ]
  # Rename column
  setnames(unique_data, paste0(lc_var, "_y2020"), lc_var)
  cat("  Result: ", nrow(unique_data), "unique subcatchments (removed", 
      nrow(combined_data) - nrow(unique_data), "duplicates)\n\n")
  return(unique_data)
}

# Read lclu types
c10 <- process_lc_variable("c10")
c20 <- process_lc_variable("c20")
c50 <- process_lc_variable("c50")
c60 <- process_lc_variable("c60")
c70 <- process_lc_variable("c70")
c80 <- process_lc_variable("c80")
c90 <- process_lc_variable("c90")
c120 <- process_lc_variable("c120")
c130 <- process_lc_variable("c130")
c190 <- process_lc_variable("c190")
c200 <- process_lc_variable("c200")

# Remove temporary lclu folder
#unlink(file.path(env, "esa_cci_landcover_v2_1_1"), recursive = TRUE)

# Merge all lclu
landcover_merged <- Reduce(function(x, y) merge(x, y, by = "subcID", all = TRUE), 
                           list(c10, c20, c50, c60, c70, c80, c90, c120, c130, c190, c200))

# Clean up individual lclu variables
rm(c10, c20, c50, c60, c70, c80, c90, c120, c130, c190, c200)

# Create main categories and keep only needed columns
landcover_merged[, cropland := rowSums(.SD, na.rm = TRUE), .SDcols = c("c10", "c20")]
landcover_merged[, forest := rowSums(.SD, na.rm = TRUE), .SDcols = c("c50", "c60", "c70", "c80", "c90")]
landcover_merged[, shrub := c120]
landcover_merged[, grassland := c130]
landcover_merged[, urban := c190]
landcover_merged[, bare := c200]

landcover <- landcover_merged[, .(subcID, cropland, forest, shrub, grassland, urban, bare)]

# Clean up
rm(landcover_merged)

# Print out summary
cat("Final land cover data:", nrow(landcover), "subcatchments\n")
cat("Cropland range:", round(range(landcover$cropland, na.rm = TRUE), 4), "\n")
cat("Forest range:", round(range(landcover$forest, na.rm = TRUE), 4), "\n")
cat("Urban range:", round(range(landcover$urban, na.rm = TRUE), 4), "\n")

# Save
fwrite(landcover, file.path(main_fr, "inputs/lclu.txt"), sep = "\t")

rm(landcover)

#-----------------------------------------------------------------------------------------------------
# Preprocessing hydrographic variables
#-----------------------------------------------------------------------------------------------------

# Download hydrographic variables
download_hydrography90m_tables(
  subset = c("spi", "cti", "order_strahler", "slope_grad_dw_cel", "stream_dist_proximity", "outlet_diff_dw_basin"),
  tile_ids = tile_id,
  download = TRUE,
  download_dir = env,
  file_format = "txt",
  delete_zips = TRUE,
  ignore_missing = FALSE,
  tempdir = NULL,
  quiet = FALSE
)

# Function to list hydrography tile files
list_hydro_tiles <- function(hydro_var) {
  hydro_folder <- file.path(env, "hydrography90m_v1_0", hydro_var)
  if (!dir.exists(hydro_folder)) {
    cat("Folder not found:", hydro_folder, "\n")
    return(NULL)
  }
  tile_files <- list.files(hydro_folder, pattern = "\\.txt$", full.names = TRUE)
  cat(hydro_var, "- Found", length(tile_files), "tile files\n")
  if (length(tile_files) > 0) {
    print(basename(tile_files))
  }
  return(tile_files)
}

# Function for hydro variables with "mean" column (cti, slope_grad_dw_cel, spi)
# Add filter to Europe + remove duplicates
process_hydro_variable <- function(hydro_var) {
  tile_files <- list_hydro_tiles(hydro_var)
  cat("Processing", hydro_var, "with duplicate removal and filtering to Europe...\n")
  # Read all tiles
  tile_data_list <- lapply(tile_files, function(f) {
    cat("  Reading:", basename(f), "\n")
    fread(f, select = c("subcID", "mean"))
  })
  # Combine all tiles
  combined_data <- rbindlist(tile_data_list)
  # Remove duplicates - keep first occurrence
  unique_data <- unique(combined_data, by = "subcID")
  # Keep only subcatchments in European bbox (filter)
  unique_data <- unique_data[subcID %in% subc_ids$subcatchment_id, ]
  # Rename column
  setnames(unique_data, "mean", hydro_var)
  cat("  Result: ", nrow(unique_data), "unique subcatchments (removed", 
      nrow(combined_data) - nrow(unique_data), "duplicates)\n\n")
  return(unique_data)
}

# Function for strahler order (with filter to Europe)
process_strahler <- function() {
  tile_files <- list_hydro_tiles("order_strahler")
  cat("Processing strahler order...\n")
  # Read all tiles
  tile_data_list <- lapply(tile_files, function(f) {
    cat("  Reading:", basename(f), "\n")
    fread(f, select = c("subcID", "stream_strahler"))
  })
  # Combine all tiles
  combined_data <- rbindlist(tile_data_list)
  # Remove duplicates
  unique_data <- unique(combined_data, by = "subcID")
  # Keep only subcatchments in European bbox (filter)
  unique_data <- unique_data[subcID %in% subc_ids$subcatchment_id, ]
  # Rename column
  setnames(unique_data, "stream_strahler", "strahler")
  cat("  Result: ", nrow(unique_data), "unique subcatchments (removed", 
      nrow(combined_data) - nrow(unique_data), "duplicates)\n\n")
  return(unique_data)
}

# Read hydrography variables
cti <- process_hydro_variable("cti")
slope <- process_hydro_variable("slope_grad_dw_cel")
spi <- process_hydro_variable("spi")
strahler <- process_strahler()
stream_dist_proximity <- process_hydro_variable("stream_dist_proximity")
elev_to_outlet <- process_hydro_variable("outlet_diff_dw_basin")

# Remove temporary hydrography folder (after merge and cleanup)
#unlink(file.path(env, "hydrography90m_v1_0"), recursive = TRUE)

# Merge all hydrography data
hydrography <- Reduce(function(x, y) merge(x, y, by = "subcID", all = TRUE),
                           list(cti, slope, spi, strahler, 
                                stream_dist_proximity, elev_to_outlet))

# Remove large files no longer needed
rm(cti, slope, spi, strahler, 
   stream_dist_proximity, elev_to_outlet)

# Rename columns to preferred names
setnames(hydrography,
         old = c("slope_grad_dw_cel", "strahler", "stream_dist_proximity", "outlet_diff_dw_basin"),
         new = c("str_slope", "str_order", "str_dist_prox", "elev_to_outlet"))

# Convert scaled units of some variables to original values
hydrography[, `:=`(
  str_slope = str_slope * 1e-6,
  spi       = spi * 1e-3,
  cti       = cti * 1e-8
)]

# Summary
cat("Hydrography data:", nrow(hydrography), "subcatchments\n")
cat("Variables:", paste(names(hydrography), collapse = ", "), "\n")

# Save hydrography data
fwrite(hydrography, file.path(main_fr, "inputs/hydrography.txt"), sep = "\t")

rm(hydrography)

#-----------------------------------------------------------------------------------------------------
# Correlation among bioclimate variables (based on observed values 1981-2010)
#-----------------------------------------------------------------------------------------------------

# Calculate correlation matrix (exclude subcID column)
cor_matrix <- cor(climate_1981_2010[, -1], use = "pairwise.complete.obs")


# A. r > 0.80

high_corr_80 <- which(abs(cor_matrix) > 0.80 & upper.tri(cor_matrix), arr.ind = TRUE)

cor_results_80 <- data.frame(
  Variable1 = colnames(cor_matrix)[high_corr_80[, 1]],
  Variable2 = colnames(cor_matrix)[high_corr_80[, 2]],
  Correlation = round(cor_matrix[high_corr_80], 3)
)

print(cor_results_80)


# B. 0.70 < r ≤ 0.80

high_corr_70_80 <- which(abs(cor_matrix) > 0.70 & abs(cor_matrix) <= 0.80 & upper.tri(cor_matrix), arr.ind = TRUE)

cor_results_70_80 <- data.frame(
  Variable1 = colnames(cor_matrix)[high_corr_70_80[, 1]],
  Variable2 = colnames(cor_matrix)[high_corr_70_80[, 2]],
  Correlation = round(cor_matrix[high_corr_70_80], 3)
)

print(cor_results_70_80)

# C. Assessment
# Variables can be used as predictors
# bio02, bio07, bio08, bio09, bio10, bio15, bio16, bio17, see table corr.vars in BATs-freshwater
