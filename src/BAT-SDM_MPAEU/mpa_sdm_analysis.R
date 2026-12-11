#!/usr/bin/env Rscript
# =============================================================================
# mpa_sdm_analysis.R - fit an MPA Europe-style species distribution model for ONE
# species (WoRMS AphiaID) with the obissdm R package, and write the results in
# the layout and file names of the published bucket s3://obis-maps/sdm/species/,
# so that mpa_sdm_analysis.py --base-url <output_dir> can analyse them.
#
# Forked from the MPA Europe pipeline (src/BIO-MPA-mpaeu_sdm-main, codes/model_fit.R
# -> functions/model_species.R + functions/components_model_species.R), using the
# obissdm package (src/BIO-MPA-mpaeu_msdm-main) for downloading Bio-ORACLE,
# SAC thinning, quadrature, spatial blocks, hypothesis choice, model fitting,
# prediction and ensembling. Upstream steps that need the full OBIS/GBIF exports,
# the pre-computed sea-path distance grid or a 40-core server are replaced by
# small equivalents (see README.md, "R script: mpa_sdm_analysis.R").
#
# Steps (upstream reference in brackets):
#   1 species: WoRMS record -> SDM group, mode of life -> depth layer
#     [get_species_list_grid.R, get_listbygroup, .cm_check_habitat, hab_to_depth]
#   2 occurrences: OBIS + GBIF APIs inside --extent, QC as mp_standardize
#     (year >= 1950, no fossil/living specimens, geohash-6 + year duplicates,
#     land points moved to the nearest sea cell or dropped, geographic and
#     bathymetry outliers <= 1 % each, 1 point per 0.05 deg cell, one dataset held
#     out for evaluation) [get_species_data_full.R, prepare_dataqc.R, mp_standardize]
#   3 environment: Bio-ORACLE v3 via obissdm::get_env_data for --extent, current
#     (2000-2020) and the selected SSP x dec50 (2030-2050) / dec100 (2080-2100),
#     each the mean of two decades; terrain; wavefetch/distcoast from the MPA
#     Europe source bucket [get_env_data.R, get_add_env_data.R]
#   4 model_species(): >= 30 fit points, coastal check, realms + depth range
#     +/- 50 m fitting region, shallow check, outqc_sac_mantel thinning,
#     quadrature (1 % of cells, >= 10,000), get_block_grid + mp_prepare_blocks
#     (manual, 5 folds, 300/800 iterations), sdm_multhypo (rf), maxent/rf/xgboost
#     tuned on CBI (--fit-mode tune: grid search from scratch; --fit-mode pretrained:
#     the best hyper-parameters and variable set of an existing log.json, by default
#     the published model's; --fit-mode finetune: a small grid around those pretrained
#     hyper-parameters, updated on this run's data), good = mean CV CBI >= 0.3, predictions x100 uint8 COG,
#     median ensemble + SD band, thresholds (p10, mtp, predicts::threshold),
#     7-band mask, metrics, models, fit points, log.json.
#   5 ESM (--esm auto, 10-29 fit points; model_fit_esm.R / model_species_esm.R): first
#     hypothesis only, one Maxent per pair of variables (fit_esm, mirrors obissdm::
#     sdm_module_esm; tune / pretrained / finetune per pair), Somers' D scores, pairs < 0
#     dropped, good when the score-weighted mean CV CBI >= 0.3, prediction = score-weighted
#     mean of the pair predictions -> method=esm, threshold row "esm", log model_good = 1.
#
# Usage:  Rscript mpa_sdm_analysis.R --taxonid 151324 --extent=-80,25,55,85 --scenarios ssp245 --decades dec50
# Every parameter is a CLI flag (--name value or --name=value) or an environment
# variable SDMR_<NAME>; the CLI wins over the environment, which wins over the default.
# Exit codes: 0 succeeded | 1 other error, all models failed or no good model (incl. ESM) |
#             2 invalid input | 3 not found (unknown AphiaID, fewer than --esm-min-points / --min-points records)
# Logs go to stderr.
# =============================================================================

# ---- Settings (defaults) ----------------------------------------------------
SETTINGS <- list(
  # name            default                   type     help
  taxonid        = list(NA_integer_,          "int",   "WoRMS AphiaID (required)"),
  extent         = list("-41,20,47,89",       "str",   "bbox xmin,ymin,xmax,ymax (EPSG:4326) for occurrences, environment, fitting and prediction, or 'global'. Default = MPA Europe rectangle"),
  scenarios      = list("ssp245",             "str",   "SSPs to predict: 'all', 'none' or comma list of ssp126,ssp245,ssp370,ssp460,ssp585"),
  decades        = list("dec50",              "str",   "periods: 'all' or comma list of dec50,dec100"),
  algorithms     = list("maxent,rf,xgboost",  "str",   "comma list of maxent,rf,xgboost (upstream: all three)"),
  ensemble       = list(TRUE,                 "bool",  "median ensemble of the good models (when >= 2)"),
  occurrences    = list("api",                "str",   "'api' (OBIS + GBIF, QC here), 'mpaeu' (the pipeline's own QC'd points from the source bucket) or a .csv/.parquet path"),
  gbif           = list(TRUE,                 "bool",  "also download GBIF records (occurrences=api)"),
  gbif_max       = list(100000L,              "int",   "maximum GBIF records (API paging limit is 100,000)"),
  min_year       = list(1950L,                "int",   "oldest record year kept (upstream 1950)"),
  group          = list("auto",               "str",   "SDM group: auto (from WoRMS), seabirds, photosynthesizers, mammals, others"),
  hab_depth      = list("auto",               "str",   "auto (mode of life via obissdm::mp_get_ecoinfo), depthsurf or depthmean"),
  hypotheses     = list("all",                "str",   "variable sets to test: 'all' or comma list (basevars,coastal,complexity)"),
  min_points     = list(30L,                  "int",   "minimum fit points for full models (upstream 30)"),
  esm            = list("auto",               "str",   "ensemble of small models (ESM, bivariate Maxent, score-weighted mean) for rare species: 'auto' = when --esm-min-points <= fit points < --min-points (upstream model_fit_esm.R), 'never', or 'only' (ESM whatever the number of points)"),
  esm_min_points = list(10L,                  "int",   "minimum fit points for ESM (upstream 10)"),
  depth_buffer   = list(50,                   "num",   "metres added to the record depth range for the fitting region (upstream 50)"),
  limit_by_depth = list(TRUE,                 "bool",  "restrict the fitting region to the record depth range +/- depth_buffer"),
  quad_samp      = list(0.01,                 "num",   "quadrature points: share (0-1] of fitting-region cells (min 10,000) or a number"),
  fit_mode       = list("tune",               "str",   "'tune' = train from scratch: grid search of the hyper-parameters on the spatial CV folds; 'pretrained' = reuse the best hyper-parameters (and variable set) of an existing model's log.json, no grid search; 'finetune' = update the pretrained hyper-parameters: small grid around them (FINETUNE), best on this run's CV"),
  params_from    = list("published",          "str",   "fit-mode pretrained/finetune: 'published' (the species' MPA Europe model on s3://obis-maps) or a path/URL to a log.json (e.g. from an earlier run of this script)"),
  pretrained_variables = list(TRUE,           "bool",  "fit-mode pretrained/finetune: also reuse the log's variable set (skips the rf hypothesis choice)"),
  tuning         = list("upstream",           "str",   "fit-mode tune: hyper-parameter grids 'upstream' (model_fit.R) or 'fast' (smaller grids)"),
  tg_metric      = list("cbi",                "str",   "metric for good models (upstream cbi)"),
  tg_threshold   = list(0.3,                  "num",   "minimum mean CV metric for a good model (upstream 0.3)"),
  n_iterate      = list(300L,                 "int",   "block assignment iterations (upstream 300; retried with 800)"),
  save_models    = list(TRUE,                 "bool",  "write models/..._what=model.rds"),
  model_acro     = list("mpaeu",              "str",   "model acronym in paths and file names"),
  output_dir     = list("./output",           "str",   "results root (= --base-url for mpa_sdm_analysis.py)"),
  work_dir       = list("./work",             "str",   "cache for downloads (env layers, realms, occurrences)"),
  source_url     = list("https://obis-maps.s3.amazonaws.com/sdm/source/model=mpaeu", "str", "MPA Europe source bucket (realms, wavefetch, distcoast, QC'd species points)"),
  timeout        = list(600L,                 "int",   "download timeout (s)"),
  seed           = list(2023L,                "int",   "random seed (upstream 2023)"),
  log_level      = list("INFO",               "str",   "DEBUG, INFO, WARNING, ERROR")
)
ENV_PREFIX <- "SDMR_"
SSP_ALL <- c("ssp126", "ssp245", "ssp370", "ssp460", "ssp585")
DEC_ALL <- c("dec50", "dec100")
ALGO_ALL <- c("maxent", "rf", "xgboost")
GROUPS <- c("seabirds", "photosynthesizers", "mammals", "others")
# Bio-ORACLE time steps per period, two decades averaged (codes/get_env_data.R)
TIME_STEPS <- list(current = c("2000-01-01T00:00:00Z", "2010-01-01T00:00:00Z"),
                   dec50   = c("2030-01-01", "2040-01-01"),
                   dec100  = c("2080-01-01", "2090-01-01"))
# Bio-ORACLE current dataset id per variable (codes/get_env_data.R)
BO_DATASETS <- c(thetao = "thetao_baseline_2000_2019", so = "so_baseline_2000_2019",
                 par = "PAR_mean_baseline_2000_2020", sws = "sws_baseline_2000_2019",
                 siconc = "siconc_baseline_2000_2020", o2 = "o2_baseline_2000_2018",
                 no3 = "no3_baseline_2000_2018", tas = "tas_baseline_2000_2020",
                 phyc = "phyc_baseline_2000_2020", ph = "ph_baseline_2000_2018",
                 chl = "chl_baseline_2000_2018", si = "si_baseline_2000_2018",
                 mlotst = "mlotst_baseline_2000_2019")
SURFACE_ONLY_STATS <- c("range", "ltmin", "ltmax")   # upstream downloads these for depthsurf only
TERRAIN_BO <- c(bathymetry = "bathymetry_mean", rugosity = "terrain_ruggedness_index", slope = "slope")
TERRAIN_BUCKET <- c(wavefetch = "data/env/terrain/wavefetch.tif", distcoast = "data/env/terrain/distcoast.tif")
REALMS_FILES <- paste0("data/shapefiles/MarineRealms_BO.", c("shp", "shx", "dbf", "prj", "cpg"))
# sdm_conf.yml (file version 4, 2025-03-28): groups and variable hypotheses
SDM_CONF <- list(
  groups = list(
    seabirds = "class == 'Aves'",
    photosynthesizers = "kingdom == 'Chromista' | kingdom == 'Plantae'",
    mammals = "class == 'Mammalia'",
    others = "kingdom != 'Chromista' & kingdom != 'Plantae' & class != 'Aves' & class != 'Mammalia'"),
  variables = list(
    seabirds = list(
      basevars = c("tas_mean", "siconc_max", "thetao_max", "bathymetry_mean", "distcoast", "sws_max"),
      coastal = c("tas_mean", "siconc_max", "thetao_max", "bathymetry_mean", "distcoast", "sws_max", "wavefetch")),
    photosynthesizers = list(
      basevars = c("thetao_max", "bathymetry_mean", "sws_max", "so_min", "no3_min", "par_min"),
      coastal = c("thetao_max", "bathymetry_mean", "sws_max", "so_min", "no3_min", "par_min", "wavefetch", "rugosity"),
      complexity = c("thetao_max", "bathymetry_mean", "sws_max", "so_min", "no3_min", "par_min", "rugosity")),
    mammals = list(
      basevars = c("siconc_max", "thetao_max", "bathymetry_mean", "sws_max", "so_min"),
      coastal = c("siconc_max", "thetao_max", "bathymetry_mean", "sws_max", "so_min", "wavefetch"),
      complexity = c("siconc_max", "thetao_max", "bathymetry_mean", "sws_max", "so_min", "rugosity")),
    others = list(
      basevars = c("thetao_max", "thetao_range", "bathymetry_mean", "sws_max", "so_min", "o2_min"),
      coastal = c("thetao_max", "thetao_range", "bathymetry_mean", "sws_max", "so_min", "o2_min", "wavefetch", "rugosity"),
      complexity = c("thetao_max", "thetao_range", "bathymetry_mean", "sws_max", "so_min", "o2_min", "rugosity")))
)
COORDS <- c("decimalLongitude", "decimalLatitude")
# --fit-mode finetune: neighbourhood searched around each pretrained value p (the value itself is
# always included, so the CV result can only stay equal or improve). Values outside the valid range
# are dropped; duplicates removed.
FINETUNE <- list(
  maxent  = list(remult = function(p) p + c(-1, -0.5, 0, 0.5, 1),           # regularisation multiplier, > 0
                 features = function(p) p),                                 # feature class kept
  esm     = list(remult = function(p) p + c(-1, -0.5, 0, 0.5, 1),           # per variable pair (bivariate Maxent)
                 features = function(p) p),
  rf      = list(mtry = function(p) {                                       # pretrained mtry and its neighbours
                   o <- c("default", "double", "total"); i <- match(p, o)
                   if (is.na(i)) p else o[max(1, i - 1):min(3, i + 1)] }),
  xgboost = list(depth = function(p) p + c(-1, 0, 1),                       # tree depth, >= 1
                 rounds = function(p) round(p * c(0.5, 1, 2)),              # boosting rounds, >= 5
                 shrinkage = function(p) p * c(0.5, 1, 2))                  # learning rate, (0, 1]
)
# --fit-mode pretrained --params-from published: log.json of the published model
PUBLISHED_LOG <- "https://obis-maps.s3.amazonaws.com/sdm/species/taxonid=%d/model=mpaeu/taxonid=%d_model=mpaeu_what=log.json"

# ---- Logging and errors ------------------------------------------------------
LEVELS <- c(DEBUG = 10, INFO = 20, WARNING = 30, ERROR = 40)
.log_level <- 20
log_msg <- function(level, ...) {
  if (LEVELS[[level]] >= .log_level) {
    cat(format(Sys.time(), "%Y-%m-%d %H:%M:%S"), level, paste0(...), "\n", file = stderr())
  }
}
cond <- function(class, msg) structure(class = c(class, "error", "condition"),
                                       list(message = msg, call = NULL))
input_error <- function(...) stop(cond("input_error", paste0(...)))
notfound_error <- function(...) stop(cond("notfound_error", paste0(...)))

# ---- Parameters: CLI > environment > default ----------------------------------
parse_bool <- function(x, name) {
  v <- tolower(trimws(as.character(x)))
  if (v %in% c("true", "1", "yes", "on")) return(TRUE)
  if (v %in% c("false", "0", "no", "off")) return(FALSE)
  input_error("--", gsub("_", "-", name), ": not a boolean: ", x)
}
convert <- function(x, type, name) {
  if (is.null(x) || (length(x) == 1 && is.na(x))) return(x)
  switch(type,
         int = { v <- suppressWarnings(as.integer(x)); if (is.na(v)) input_error("--", gsub("_", "-", name), ": not an integer: ", x); v },
         num = { v <- suppressWarnings(as.numeric(x)); if (is.na(v)) input_error("--", gsub("_", "-", name), ": not a number: ", x); v },
         bool = if (is.logical(x)) x else parse_bool(x, name),
         as.character(x))
}
parse_params <- function(args) {
  cli_vals <- list()
  i <- 1
  while (i <= length(args)) {
    a <- args[i]
    if (a %in% c("-h", "--help")) {
      cat("Usage: Rscript mpa_sdm_analysis.R --taxonid ID [options]\n\n")
      for (n in names(SETTINGS)) {
        cat(sprintf("  --%-16s %-14s %s (default %s)\n", gsub("_", "-", n),
                    paste0(ENV_PREFIX, toupper(n)), SETTINGS[[n]][[3]], format(SETTINGS[[n]][[1]])))
      }
      quit(status = 0)
    }
    if (!startsWith(a, "--")) input_error("unexpected argument: ", a)
    kv <- sub("^--", "", a)
    if (grepl("=", kv, fixed = TRUE)) {
      key <- sub("=.*$", "", kv); val <- sub("^[^=]*=", "", kv)
    } else {
      key <- kv
      if (i == length(args)) input_error("missing value for --", key)
      val <- args[i + 1]; i <- i + 1
    }
    key <- gsub("-", "_", key)
    if (!key %in% names(SETTINGS)) input_error("unknown option --", gsub("_", "-", key))
    cli_vals[[key]] <- val
    i <- i + 1
  }
  p <- list()
  for (n in names(SETTINGS)) {
    v <- SETTINGS[[n]][[1]]
    ev <- Sys.getenv(paste0(ENV_PREFIX, toupper(n)), unset = NA)
    if (!is.na(ev) && nzchar(ev)) v <- ev
    if (!is.null(cli_vals[[n]])) v <- cli_vals[[n]]
    p[[n]] <- convert(v, SETTINGS[[n]][[2]], n)
  }
  p
}
split_list <- function(x) { x <- trimws(unlist(strsplit(x, ","))); x[nzchar(x)] }

validate_params <- function(p) {
  if (is.na(p$taxonid) || p$taxonid <= 0) input_error("--taxonid is required and must be a positive AphiaID")
  if (!toupper(p$log_level) %in% names(LEVELS)) input_error("--log-level must be one of ", paste(names(LEVELS), collapse = ", "))
  if (tolower(p$extent) == "global") {
    p$bbox <- c(-180, -90, 180, 90)
  } else {
    b <- suppressWarnings(as.numeric(split_list(p$extent)))
    if (length(b) != 4 || any(is.na(b))) input_error("--extent must be 'global' or xmin,ymin,xmax,ymax")
    if (b[1] >= b[3] || b[2] >= b[4] || b[1] < -180 || b[3] > 180 || b[2] < -90 || b[4] > 90)
      input_error("--extent: need -180 <= xmin < xmax <= 180 and -90 <= ymin < ymax <= 90, got ", p$extent)
    p$bbox <- b
  }
  sc <- tolower(p$scenarios)
  p$scen_list <- if (sc == "all") SSP_ALL else if (sc == "none") character(0) else split_list(sc)
  bad <- setdiff(p$scen_list, SSP_ALL)
  if (length(bad)) input_error("--scenarios: unknown ", paste(bad, collapse = ","), "; use all, none or ", paste(SSP_ALL, collapse = ","))
  dc <- tolower(p$decades)
  p$dec_list <- if (dc == "all") DEC_ALL else split_list(dc)
  bad <- setdiff(p$dec_list, DEC_ALL)
  if (length(bad) || !length(p$dec_list)) input_error("--decades: use all or a comma list of dec50,dec100")
  p$algo_list <- split_list(tolower(p$algorithms))
  bad <- setdiff(p$algo_list, ALGO_ALL)
  if (length(bad) || !length(p$algo_list)) input_error("--algorithms: comma list of ", paste(ALGO_ALL, collapse = ","))
  p$algo_list <- ALGO_ALL[ALGO_ALL %in% p$algo_list]   # keep upstream order
  if (!p$group %in% c("auto", GROUPS)) input_error("--group: auto or one of ", paste(GROUPS, collapse = ", "))
  if (!p$hab_depth %in% c("auto", "depthsurf", "depthmean")) input_error("--hab-depth: auto, depthsurf or depthmean")
  if (!p$tuning %in% c("upstream", "fast")) input_error("--tuning: upstream or fast")
  if (!p$fit_mode %in% c("tune", "pretrained", "finetune")) input_error("--fit-mode: tune, pretrained or finetune")
  if (p$fit_mode %in% c("pretrained", "finetune") && p$params_from != "published" && !grepl("^https?://", p$params_from) &&
      !file.exists(p$params_from)) input_error("--params-from: 'published', a URL or an existing log.json, got ", p$params_from)
  if (!p$tg_metric %in% c("cbi", "auc", "pr", "prg")) input_error("--tg-metric: cbi, auc, pr or prg")
  if (p$quad_samp <= 0) input_error("--quad-samp must be > 0")
  if (p$min_points < 5) input_error("--min-points must be >= 5")
  if (!p$esm %in% c("auto", "never", "only")) input_error("--esm: auto, never or only")
  if (p$esm_min_points < 5 || p$esm_min_points > p$min_points) input_error("--esm-min-points must be >= 5 and <= --min-points")
  occ <- p$occurrences
  if (!occ %in% c("api", "mpaeu") && !file.exists(occ)) input_error("--occurrences: 'api', 'mpaeu' or an existing file, got ", occ)
  p
}

# ---- Helpers -----------------------------------------------------------------
fetch <- function(url, dest, timeout) {
  if (file.exists(dest) && file.size(dest) > 0) return(dest)
  dir.create(dirname(dest), recursive = TRUE, showWarnings = FALSE)
  log_msg("DEBUG", "download ", url)
  old <- options(timeout = timeout); on.exit(options(old))
  st <- try(utils::download.file(url, dest, mode = "wb", quiet = TRUE), silent = TRUE)
  if (inherits(st, "try-error") || st != 0) {
    if (file.exists(dest)) file.remove(dest)
    stop("download failed: ", url)
  }
  dest
}
ext_tag <- function(b) paste0("ext_", paste(gsub("-", "m", format(b, trim = TRUE)), collapse = "_"))
in_bbox <- function(df, b) {
  df$decimalLongitude >= b[1] & df$decimalLongitude <= b[3] &
    df$decimalLatitude >= b[2] & df$decimalLatitude <= b[4]
}
as_scalar_list <- function(x) if (is.null(x)) list() else x
write_cog <- function(r, path, datatype = "INT1U") {
  dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE)
  terra::writeRaster(r, path, overwrite = TRUE, datatype = datatype, filetype = "COG",
                     gdal = c("COMPRESS=DEFLATE", "BLOCKSIZE=512"))
  path
}

# ---- Step 1: species, group, depth layer -------------------------------------
get_species <- function(p) {
  rec <- try(worrms::wm_record(p$taxonid), silent = TRUE)
  if (inherits(rec, "try-error") || is.null(rec) || nrow(rec) < 1)
    notfound_error("AphiaID ", p$taxonid, " not found in WoRMS")
  rec <- as.data.frame(rec)[1, ]
  sp <- list(taxonid = p$taxonid, name = rec$scientificname, status = rec$status,
             valid_aphiaid = rec$valid_AphiaID, kingdom = rec$kingdom,
             class = rec$class, rank = rec$rank)
  if (!identical(sp$rank, "Species")) log_msg("WARNING", "rank is ", sp$rank, " (the pipeline models species)")
  if (p$group == "auto") {
    kingdom <- ifelse(is.na(sp$kingdom), "", sp$kingdom); class <- ifelse(is.na(sp$class), "", sp$class)
    grp <- NA
    for (g in names(SDM_CONF$groups)) {
      if (isTRUE(eval(parse(text = SDM_CONF$groups[[g]])))) { grp <- g; break }
    }
    sp$group <- grp
  } else {
    sp$group <- p$group
  }
  if (p$hab_depth == "auto") {
    # .cm_check_habitat -> obissdm::mp_get_ecoinfo (SeaLifeBase -> FishBase -> WoRMS)
    eco <- try(suppressWarnings(suppressMessages(obissdm::mp_get_ecoinfo(
      species_list = p$taxonid, outfile = NULL, return_table = TRUE, show_progress = FALSE))), silent = TRUE)
    if (inherits(eco, "try-error") || is.null(eco) || !"mode_life" %in% names(eco)) {
      log_msg("WARNING", "mode of life lookup failed (", if (inherits(eco, "try-error")) trimws(eco) else "no result",
              "); using NOT_FOUND -> depthsurf as upstream")
      sp$mode_life <- "NOT_FOUND"
    } else {
      sp$mode_life <- as.character(eco$mode_life[1])
    }
    sp$hab_depth <- hab_to_depth(sp$mode_life)
  } else {
    sp$mode_life <- "set by --hab-depth"
    sp$hab_depth <- p$hab_depth
  }
  sp
}
# functions/components_model_species.R: hab_to_depth()
hab_to_depth <- function(hab, default = "depthsurf") {
  if (grepl("benthic|demersal|bottom", hab)) "depthmean"
  else if (grepl("pelagic_surface", hab)) "depthsurf"
  else if (grepl("NOT_FOUND", hab)) default
  else "depthsurf"
}

# ---- Step 3: environmental layers --------------------------------------------
# Download what the group's hypotheses need into <work>/env/<extent>/ with the
# folder layout and file names of obissdm::get_env_data, so get_envofgroup() works.
prepare_env <- function(p, sp, hyps, env_dir) {
  vars <- unique(unlist(hyps))
  parts <- do.call(rbind, lapply(vars, function(v) {
    s <- strsplit(v, "_")[[1]]; data.frame(var = v, name = s[1], stat = ifelse(length(s) > 1, s[2], NA))
  }))
  b <- p$bbox
  lat <- c(b[2] + 0.001, b[4] - 0.001); lon <- c(b[1] + 0.001, b[3] - 0.001)
  periods <- c("current", p$dec_list)
  dl <- function(datasets, scen, steps, stats = NULL, terrain = NULL) {
    obissdm::get_env_data(datasets = datasets, future_scenarios = scen, time_steps = steps,
                          variables = stats, terrain_vars = terrain, latitude = lat, longitude = lon,
                          outdir = env_dir, average_time = TRUE, keep_raw = FALSE,
                          verbose = .log_level <= 10)
  }
  # terrain from Bio-ORACLE
  terr <- unique(c("bathymetry_mean", TERRAIN_BO[intersect(parts$name, names(TERRAIN_BO))]))
  log_msg("INFO", "Bio-ORACLE terrain: ", paste(terr, collapse = ", "))
  dl(NULL, NULL, list(), NULL, terr)
  tri <- file.path(env_dir, "terrain", "terrain_ruggedness_index.tif")
  rug <- file.path(env_dir, "terrain", "rugosity.tif")
  if (file.exists(tri) && !file.exists(rug)) {
    r <- terra::rast(tri); names(r) <- "rugosity"; terra::writeRaster(r, rug)
  }
  bath_file <- file.path(env_dir, "terrain", "bathymetry_mean.tif")
  if (!file.exists(bath_file)) stop("Bio-ORACLE bathymetry download failed (", bath_file, ")")
  template <- terra::rast(bath_file)
  # wavefetch / distcoast: MPA Europe source bucket, put on the Bio-ORACLE grid
  for (nm in intersect(parts$name, names(TERRAIN_BUCKET))) {
    out <- file.path(env_dir, "terrain", paste0(nm, ".tif"))
    if (file.exists(out)) next
    src <- fetch(paste0(p$source_url, "/", TERRAIN_BUCKET[[nm]]),
                 file.path(p$work_dir, "source", basename(TERRAIN_BUCKET[[nm]])), p$timeout)
    r <- terra::rast(src)
    r <- terra::resample(terra::crop(r, terra::ext(template), snap = "out"), template, method = "near")
    names(r) <- nm
    terra::writeRaster(r, out, overwrite = TRUE)
    log_msg("INFO", nm, " from the source bucket -> ", out)
  }
  # ocean variables
  ocean <- parts[parts$name %in% names(BO_DATASETS), ]
  for (i in seq_len(nrow(ocean))) {
    nm <- ocean$name[i]; st <- ocean$stat[i]
    depths <- if (st %in% SURFACE_ONLY_STATS) "depthsurf" else unique(c(sp$hab_depth))
    for (dp in depths) {
      ds <- paste0(BO_DATASETS[[nm]], "_", dp)
      for (per in periods) {
        log_msg("INFO", "Bio-ORACLE ", ds, " ", st, " ", per,
                if (per != "current") paste0(" (", paste(p$scen_list, collapse = ","), ")") else "")
        if (per == "current") dl(ds, NULL, TIME_STEPS["current"], st)
        else if (length(p$scen_list)) dl(ds, p$scen_list, TIME_STEPS[per], st)
      }
      # Variables without a bottom layer: fetch the surface one too (get_envofgroup falls back to it)
      cur <- list.files(file.path(env_dir, "current"), pattern = paste0("^", tolower(sub("_mean$", "", sub("_baseline.*$", "", BO_DATASETS[[nm]]))), "_.*", dp, ".*_", st, "\\.tif$"))
      if (!length(cur) && dp != "depthsurf") {
        log_msg("WARNING", ds, " not available; using the surface layer as upstream does")
        ds2 <- paste0(BO_DATASETS[[nm]], "_depthsurf")
        dl(ds2, NULL, TIME_STEPS["current"], st)
        for (per in setdiff(periods, "current")) if (length(p$scen_list)) dl(ds2, p$scen_list, TIME_STEPS[per], st)
      }
    }
  }
  # Every file must be on the template grid
  for (f in list.files(env_dir, pattern = "\\.tif$", recursive = TRUE, full.names = TRUE)) {
    r <- terra::rast(f)
    if (!terra::compareGeom(r, template, stopOnError = FALSE)) {
      log_msg("DEBUG", "aligning ", f)
      r <- terra::resample(r, template, method = "near")
      tmp <- paste0(f, ".tmp.tif"); terra::writeRaster(r, tmp, overwrite = TRUE); file.rename(tmp, f)
    }
  }
  invisible(env_dir)
}

# ---- Step 2: occurrences + QC (mp_standardize equivalent) ---------------------
get_occurrences_api <- function(p, sp, cache_dir) {
  b <- p$bbox
  wkt <- sprintf("POLYGON((%s %s,%s %s,%s %s,%s %s,%s %s))", b[1], b[2], b[3], b[2], b[3], b[4], b[1], b[4], b[1], b[2])
  obis_cache <- file.path(cache_dir, "obis.rds")
  if (file.exists(obis_cache)) {
    obis <- readRDS(obis_cache)
  } else {
    log_msg("INFO", "OBIS: downloading records of ", sp$taxonid)
    obis <- robis::occurrence(taxonid = sp$taxonid, geometry = if (all(b == c(-180, -90, 180, 90))) NULL else wkt,
                              startdate = paste0(p$min_year, "-01-01"),
                              fields = c("decimalLongitude", "decimalLatitude", "date_year", "basisOfRecord",
                                         "dataset_id", "datasetName", "occurrenceStatus", "species", "absence"))
    obis <- as.data.frame(obis); saveRDS(obis, obis_cache)
  }
  n_obis_raw <- nrow(obis)
  if (n_obis_raw > 0) {
    if (!"absence" %in% names(obis)) obis$absence <- FALSE
    if (!"species" %in% names(obis)) obis$species <- sp$name
    obis <- data.frame(decimalLongitude = as.numeric(obis$decimalLongitude),
                       decimalLatitude = as.numeric(obis$decimalLatitude),
                       year = as.numeric(obis$date_year), basisOfRecord = obis$basisOfRecord,
                       datasetID = obis$dataset_id,
                       datasetName = if ("datasetName" %in% names(obis)) obis$datasetName else NA,
                       absence = obis$absence %in% TRUE |
                         tolower(ifelse(is.na(obis$occurrenceStatus), "", obis$occurrenceStatus)) == "absent",
                       species = ifelse(is.na(obis$species), sp$name, obis$species))
  } else obis <- NULL
  gbif <- NULL; n_gbif_raw <- 0; gbif_key <- NA
  if (p$gbif) {
    gbif_cache <- file.path(cache_dir, "gbif.rds")
    if (file.exists(gbif_cache)) {
      gb <- readRDS(gbif_cache)
    } else {
      bb <- try(rgbif::name_backbone(name = sp$name, strict = TRUE), silent = TRUE)
      key <- if (!inherits(bb, "try-error") && "speciesKey" %in% names(bb)) bb$speciesKey[1] else NA
      if (is.na(key)) {
        log_msg("WARNING", "GBIF: no backbone species key for ", sp$name, "; GBIF skipped")
        gb <- list(key = NA, data = NULL)
      } else {
        log_msg("INFO", "GBIF: downloading records of speciesKey ", key)
        args <- list(taxonKey = key, hasCoordinate = TRUE, hasGeospatialIssue = FALSE,
                     year = paste0(p$min_year, ",", format(Sys.Date(), "%Y")), limit = p$gbif_max)
        if (!all(b == c(-180, -90, 180, 90))) {
          args$decimalLongitude <- paste0(b[1], ",", b[3]); args$decimalLatitude <- paste0(b[2], ",", b[4])
        }
        res <- do.call(rgbif::occ_data, args)
        gb <- list(key = key, data = as.data.frame(res$data), count = res$meta$count)
        if (!is.null(gb$count) && gb$count > p$gbif_max)
          log_msg("WARNING", "GBIF has ", gb$count, " records; only the first ", p$gbif_max, " were read")
      }
      saveRDS(gb, gbif_cache)
    }
    gbif_key <- gb$key
    if (!is.null(gb$data) && nrow(gb$data) > 0) {
      d <- gb$data
      col <- function(n, default = NA) if (n %in% names(d)) d[[n]] else default
      gbif <- data.frame(decimalLongitude = as.numeric(col("decimalLongitude")),
                         decimalLatitude = as.numeric(col("decimalLatitude")),
                         year = as.numeric(col("year")), basisOfRecord = col("basisOfRecord"),
                         datasetkey = col("datasetKey"),
                         absence = toupper(ifelse(is.na(col("occurrenceStatus")), "", col("occurrenceStatus"))) == "ABSENT",
                         species = sp$name)
      n_gbif_raw <- nrow(gbif)
    }
  }
  list(obis = obis, gbif = gbif, n_obis_raw = n_obis_raw, n_gbif_raw = n_gbif_raw, gbif_key = gbif_key)
}

# Mean distance (km) to the k nearest records, great-circle; stands in for the
# pre-computed sea-path distances that outqc_geo reads (outqc_query_distances).
knn_dists <- function(pts, k = 15) {
  n <- nrow(pts); k <- min(k, n - 1)
  m <- as.matrix(pts[, COORDS])
  out <- matrix(NA_real_, n, k)
  chunk <- 2000
  for (s in seq(1, n, by = chunk)) {
    idx <- s:min(n, s + chunk - 1)
    d <- terra::distance(m[idx, , drop = FALSE], m, lonlat = TRUE) / 1000
    out[idx, ] <- t(apply(d, 1, function(r) sort(r)[2:(k + 1)]))
  }
  out
}
geo_outliers_isoforest <- function(pts, limit_rem = 0.01, th = 0.8) {
  dists <- knn_dists(pts)
  iso <- isotree::isolation.forest(dists, ndim = 2, ntrees = 500, nthreads = 1, penalize_range = FALSE,
                                   prob_pick_pooled_gain = 0, prob_pick_avg_gain = 0)
  v <- predict(iso, dists)
  to <- order(v, decreasing = TRUE)
  flag <- ifelse(v >= th, 1, 0)
  flag[-to[1:ceiling(length(flag) * limit_rem)]] <- 0
  flag
}

qc_occurrences <- function(raw, base, bath, sp, p) {
  basisrec <- c("FossilSpecimen", "FOSSIL_SPECIMEN", "LivingSpecimen", "LIVING_SPECIMEN")
  keep <- function(d) {
    if (is.null(d) || !nrow(d)) return(NULL)
    d <- d[!is.na(d$year) & d$year >= p$min_year & !(d$basisOfRecord %in% basisrec) & !d$absence &
             !is.na(d$decimalLongitude) & !is.na(d$decimalLatitude), ]
    d <- d[in_bbox(d, p$bbox), ]
    if (nrow(d)) d else NULL
  }
  obis <- keep(raw$obis); gbif <- keep(raw$gbif)
  n_abs <- sum(raw$obis$absence %in% TRUE) + sum(raw$gbif$absence %in% TRUE)
  if (is.null(obis) && is.null(gbif)) return(list(points = NULL, stats = list(after_filters = 0, absences = n_abs)))
  n_filt <- sum(nrow(obis), nrow(gbif))
  # duplicates by geohash (precision 6) + year across sources: obissdm::outqc_dup_check
  dl <- Filter(Negate(is.null), list(obis = obis, gbif = gbif))
  recs <- as.data.frame(obissdm::outqc_dup_check(dl))
  n_dedup <- nrow(recs)
  # land: move to an adjacent sea cell (queen) or drop (approximate_land, limit 1)
  pv <- terra::extract(base, recs[, COORDS])[, 2]
  moved <- 0
  if (any(is.na(pv))) {
    na_i <- which(is.na(pv))
    cells <- terra::cellFromXY(base, as.matrix(recs[na_i, COORDS]))
    for (j in seq_along(na_i)) {
      if (is.na(cells[j])) next
      adj <- as.vector(terra::adjacent(base, cells[j], directions = "queen"))
      av <- terra::extract(base, adj)[, 1]
      ok <- adj[!is.na(av)]
      if (length(ok)) {
        sel <- if (length(ok) == 1) ok else sample(ok, 1)
        recs[na_i[j], COORDS] <- terra::xyFromCell(base, sel)
        pv[na_i[j]] <- 1; moved <- moved + 1
      }
    }
  }
  recs <- recs[!is.na(pv), ]
  n_sea <- nrow(recs)
  if (!n_sea) return(list(points = NULL, stats = list(after_filters = n_filt, after_dedup = n_dedup, in_sea = 0)))
  # dataset id: GBIF datasetKey, else OBIS datasetName, else datasetID (mp_standardize)
  for (cn in c("datasetkey", "datasetName", "datasetID")) if (!cn %in% names(recs)) recs[[cn]] <- NA
  recs$unID <- ifelse(is.na(recs$datasetkey), ifelse(is.na(recs$datasetName), recs$datasetID, recs$datasetName), recs$datasetkey)
  recs$unID[is.na(recs$unID)] <- "NODATA"
  recs$cell <- terra::cellFromXY(base, as.matrix(recs[, COORDS]))
  # outliers on one point per cell
  cells_u <- recs[!duplicated(recs$cell), ]
  cells_u[, COORDS] <- terra::xyFromCell(base, cells_u$cell)
  n_geo <- n_env <- 0
  if (nrow(cells_u) >= 5) {
    geo <- geo_outliers_isoforest(cells_u[, COORDS])
    names(bath) <- "bathymetry"
    env <- obissdm::outqc_env(cells_u[, COORDS], variables = bath, methods = "mad", limit_rem = 0.01)
    env <- as.data.frame(env)[[1]]
    drop_cells <- cells_u$cell[(geo %in% 1) | (env %in% 1)]   # narm_out = FALSE: NA tags are kept
    n_geo <- sum(geo %in% 1); n_env <- sum(env %in% 1)
    recs <- recs[!recs$cell %in% drop_cells, ]
  }
  # evaluation dataset: among the most spread half of datasets (> 10 cells), the one with the
  # smallest share of cells, if <= 10 % (eval_max_impact)
  total_cells <- length(unique(recs$cell))
  ds <- do.call(rbind, lapply(unique(recs$unID), function(u) {
    cc <- unique(recs$cell[recs$unID == u]); xy <- terra::xyFromCell(base, cc)
    spread <- sqrt(sum(apply(xy, 2, function(x) sum((x - mean(x))^2))) / nrow(xy))
    data.frame(unID = u, spreadness = spread, n_recs = length(cc))
  }))
  ds <- ds[ds$n_recs > 10 & ds$unID != "NODATA" & !is.na(ds$spreadness), ]
  ds$impact <- ds$n_recs / total_cells * 100
  eval_id <- NA
  if (nrow(ds) > 1) {
    ds <- ds[order(ds$spreadness, decreasing = TRUE), ][1:ceiling(nrow(ds) * 0.5), ]
    if (min(ds$impact) <= 10) eval_id <- ds$unID[which.min(ds$impact)]
  }
  per_cell <- function(cc, type, sel = NA) {
    cc <- unique(cc); xy <- terra::xyFromCell(base, cc)
    data.frame(decimalLongitude = xy[, 1], decimalLatitude = xy[, 2], data_type = rep(type, length(cc)),
               dataset_sel = rep(sel, length(cc)))
  }
  fit <- per_cell(recs$cell[if (is.na(eval_id)) TRUE else recs$unID != eval_id], "fit_points")
  pts <- fit
  if (!is.na(eval_id)) pts <- rbind(fit, per_cell(recs$cell[recs$unID == eval_id], "eval_points", eval_id))
  pts$taxonID <- sp$taxonid; pts$species <- sp$name
  list(points = pts,
       stats = list(after_filters = n_filt, absences_excluded = n_abs, after_dedup = n_dedup,
                    moved_from_land = moved, in_sea = n_sea, geo_outlier_cells = n_geo,
                    env_outlier_cells = n_env, fit_points = sum(pts$data_type == "fit_points"),
                    eval_points = sum(pts$data_type == "eval_points"), eval_dataset = eval_id))
}

load_points <- function(p, sp, base, bath, cache_dir) {
  if (p$occurrences == "api") {
    raw <- get_occurrences_api(p, sp, cache_dir)
    log_msg("INFO", "records downloaded: OBIS ", raw$n_obis_raw, ", GBIF ", raw$n_gbif_raw)
    qc <- qc_occurrences(raw, base, bath, sp, p)
    qc$stats <- c(list(source = "api", obis_records = raw$n_obis_raw, gbif_records = raw$n_gbif_raw,
                       gbif_species_key = raw$gbif_key), qc$stats)
    return(qc)
  }
  if (p$occurrences == "mpaeu") {
    f <- fetch(paste0(p$source_url, "/data/species/key=", sp$taxonid, ".parquet"),
               file.path(p$work_dir, "source", "species", paste0("key=", sp$taxonid, ".parquet")), p$timeout)
    pts <- as.data.frame(arrow::read_parquet(f))
    n_all <- nrow(pts)
    pts <- pts[in_bbox(pts, p$bbox), ]
    return(list(points = pts, stats = list(source = "mpaeu (pipeline QC'd points, data/species/key=ID.parquet)",
                                           points_in_file = n_all, fit_points = sum(pts$data_type == "fit_points"),
                                           eval_points = sum(pts$data_type == "eval_points"))))
  }
  f <- p$occurrences
  pts <- if (grepl("\\.parquet$", f, ignore.case = TRUE)) as.data.frame(arrow::read_parquet(f)) else utils::read.csv(f)
  if (!all(COORDS %in% names(pts))) input_error("--occurrences file needs columns decimalLongitude, decimalLatitude")
  if (!"data_type" %in% names(pts)) pts$data_type <- "fit_points"
  pts <- pts[in_bbox(pts, p$bbox) & !is.na(terra::extract(base, pts[, COORDS])[, 2]), ]
  cells <- terra::cellFromXY(base, as.matrix(pts[, COORDS]))
  pts <- pts[!duplicated(paste(cells, pts$data_type)), ]
  pts[, COORDS] <- terra::xyFromCell(base, cells[!duplicated(paste(cells, pts$data_type))])
  list(points = pts, stats = list(source = f, fit_points = sum(pts$data_type == "fit_points"),
                                  eval_points = sum(pts$data_type == "eval_points")))
}

# ---- Step 4: model_species() -------------------------------------------------
algo_options <- function(p) {
  o <- obissdm::sdm_options()[p$algo_list]
  if ("maxent" %in% p$algo_list) { o$maxent$features <- c("lq", "h"); o$maxent$remult <- seq_len(4) }
  if ("xgboost" %in% p$algo_list) {
    o$xgboost$gamma <- c(0, 4); o$xgboost$shrinkage <- c(0.1, 0.3)
    o$xgboost$scale_pos_weight <- c("balanced", "equal")
  }
  if (p$tuning == "fast") {
    if ("maxent" %in% p$algo_list) o$maxent$remult <- c(1, 2)
    if ("xgboost" %in% p$algo_list) { o$xgboost$rounds <- c(50, 100); o$xgboost$gamma <- 0; o$xgboost$depth <- c(3, 5) }
    if ("rf" %in% p$algo_list) o$rf$mtry <- "default"
  }
  o
}

# ---- Model fit: train from scratch (tune), reuse (pretrained) or update (finetune) hyper-parameters ----
#
# All modes fit through the same obissdm modules (sdm_module_maxent / _rf / _xgboost). A module
#   1. expands its options into a grid of hyper-parameter combinations;
#   2. for each combination fits on 4 of the 5 spatial folds and predicts the 5th (5 times), giving
#      CV metrics (AUC, CBI, PR, PRG, threshold metrics) per fold;
#   3. keeps the combination with the highest mean CV --tg-metric (CBI);
#   4. refits it on all training data (the final model) and computes full metrics, plus
#      evaluation metrics on the held-out dataset when there is one.
# - tune: the grids of upstream codes/model_fit.R (or --tuning fast): maxent features lq|h x regmult
#   1-4 (8), rf mtry default|double|total (3), xgboost 48 combinations. Hyper-parameters are learnt
#   from this species' data.
# - pretrained: each grid is reduced to the ONE combination stored in model_bestparams of a log.json
#   (the published MPA Europe model by default). Step 2 still runs for that combination, so the CV
#   metrics and the good-model rule (mean CV CBI >= 0.3) stay valid; the model itself is refitted on
#   this run's data (obissdm models cannot be transferred between data sets / extents). xgboost's
#   scale_pos_weight is stored as a number (n_background / n_presence of the original run): a value
#   != 1 is reused as the rule "balanced" (recomputed for this data), 1 as "equal".
# - finetune: starts from the pretrained combination and searches the small FINETUNE neighbourhood
#   around it (maxent regmult +/- 0.5 and 1 with the same feature class: 5; rf the pretrained mtry
#   and its neighbours: 2-3; xgboost depth +/- 1 x rounds x 0.5/1/2 x shrinkage x 0.5/1/2: 27, gamma
#   and the class weighting kept). The pretrained combination is part of the grid, so the update is
#   only kept when it improves the mean CV CBI on this run's folds.

# Read a log.json (published or own) and return its best parameters and variable set
load_pretrained <- function(p) {
  src <- if (p$params_from == "published") sprintf(PUBLISHED_LOG, p$taxonid, p$taxonid) else p$params_from
  txt <- try(if (grepl("^https?://", src)) {
    con <- url(src); on.exit(close(con), add = TRUE); paste(readLines(con, warn = FALSE), collapse = "\n")
  } else paste(readLines(src, warn = FALSE), collapse = "\n"), silent = TRUE)
  if (inherits(txt, "try-error")) notfound_error("--fit-mode ", p$fit_mode, ": cannot read ", src,
                                                 if (p$params_from == "published") " (no published model for this AphiaID?)" else "")
  lg <- jsonlite::fromJSON(txt, simplifyVector = FALSE)
  flat <- function(x) {   # [{"remult":[2]}] / {"mtry":[["default"]]} -> list(remult = 2) / list(mtry = "default")
    if (is.null(x) || !length(x)) return(NULL)
    if (is.null(names(x))) x <- x[[1]]
    lapply(x, function(v) unlist(v, use.names = FALSE))
  }
  esm <- lg$model_bestparams$esm   # ESM: one parameter set per variable pair, kept as stored
  params <- lapply(lg$model_bestparams[setdiff(names(lg$model_bestparams), "esm")], flat)
  params <- params[!vapply(params, is.null, logical(1))]
  list(source = src, params = params,
       esm = if (!is.null(esm)) list(
         parameters = lapply(esm$individual_parameters, function(x) lapply(x, function(v) unlist(v, use.names = FALSE))),
         pairs = lapply(esm$variable_combinations, function(x) unlist(x, use.names = FALSE)),
         scores = unlist(esm$scores)),
       best_hypothesis = unlist(lg$model_details$best_hypothesis),
       variables = unlist(lg$model_details$variables),
       taxonid = unlist(lg$taxonID)[1], model_date = unlist(lg$model_date)[1],
       good = unlist(lg$model_good))
}

# Reduce the tuning grids to the pretrained combination; algorithms without stored parameters keep their grid
pretrained_options <- function(opts, pre) {
  mode <- setNames(rep("tune", length(opts)), names(opts))
  for (a in names(opts)) {
    bp <- pre$params[[a]]
    if (is.null(bp)) { log_msg("WARNING", "no pretrained parameters for ", a, " in ", pre$source, "; tuning it"); next }
    if (a == "maxent") {
      opts$maxent$features <- bp$features[1]; opts$maxent$remult <- as.numeric(bp$remult[1])
    } else if (a == "rf") {
      for (k in intersect(c("n_trees", "mtry", "method", "type"), names(bp))) opts$rf[[k]] <- bp[[k]][1]
      opts$rf$n_trees <- as.numeric(opts$rf$n_trees)
    } else if (a == "xgboost") {
      for (k in intersect(c("shrinkage", "gamma", "depth", "rounds"), names(bp))) opts$xgboost[[k]] <- as.numeric(bp[[k]][1])
      spw <- suppressWarnings(as.numeric(bp$scale_pos_weight[1]))
      opts$xgboost$scale_pos_weight <- if (is.na(spw)) bp$scale_pos_weight[1] else if (abs(spw - 1) < 1e-9) "equal" else "balanced"
    }
    mode[[a]] <- "pretrained"
  }
  list(opts = opts, mode = mode)
}

# Widen each pretrained combination into the FINETUNE neighbourhood (--fit-mode finetune)
finetune_options <- function(opts, mode) {
  for (a in names(opts)[mode[names(opts)] == "pretrained"]) {
    for (k in names(FINETUNE[[a]])) {
      v <- FINETUNE[[a]][[k]](opts[[a]][[k]])
      v <- switch(k,
                  remult = v[v > 0],
                  depth = v[v >= 1],
                  rounds = v[v >= 5],
                  shrinkage = v[v > 0 & v <= 1],
                  v)
      opts[[a]][[k]] <- unique(v)
    }
    mode[[a]] <- "finetune"
  }
  list(opts = opts, mode = mode)
}

# Fit every algorithm (.cm_model_fit); a failure is logged and returned as FALSE
# (the modules tune on CBI, as upstream; `metric` only sets what is logged)
fit_models <- function(sp_data, algo_list, algo_opts, fit_mode, metric) {
  lapply(algo_list, function(a) {
    n_comb <- nrow(expand.grid(algo_opts[[a]][vapply(algo_opts[[a]], function(v) length(v) > 0 && !is.list(v), logical(1))],
                               stringsAsFactors = FALSE))
    log_msg("INFO", "fitting ", a, " (", fit_mode[[a]], ", ", n_comb, " hyper-parameter combination",
            if (n_comb != 1) "s", " x 5 CV folds, then refit on all data)")
    t0 <- Sys.time()
    f <- try(do.call(getExportedValue("obissdm", paste0("sdm_module_", a)),
                     list(sp_data, verbose = .log_level <= 10, options = algo_opts[[a]])), silent = TRUE)
    if (inherits(f, "try-error")) { log_msg("WARNING", a, " failed: ", trimws(f)); return(FALSE) }
    log_msg("INFO", a, " done in ", round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1),
            " min, mean CV ", metric, " = ", round(mean(f$cv_metrics[[metric]], na.rm = TRUE), 3),
            ", parameters ", paste(names(f$parameters), unlist(lapply(f$parameters, function(v) paste(unlist(v), collapse = "|"))),
                                    sep = "=", collapse = " "))
    f
  })
}

# ---- ESM: ensemble of small models (rare species, upstream model_fit_esm.R) ----
# Mirrors obissdm::sdm_module_esm: one Maxent model per pair of variables (sdm_module_maxent, tuned on
# the spatial folds), score = Somers' D = 2 x mean CV AUC - 1, pairs scoring < 0 dropped. Written as a
# loop here so that each pair can take its own hyper-parameters:
#   tune       sdm_options("esm") for every pair (features lq x regmult 2, 3)
#   pretrained the pair's stored parameters (model_bestparams$esm$individual_parameters of a log.json)
#   finetune   the FINETUNE$esm neighbourhood around the pair's stored regmult
# A pair without stored parameters is tuned (warning).
fit_esm <- function(sp_data, vars, mode, ptr_esm) {
  pairs <- utils::combn(vars, 2, simplify = FALSE)
  base_opt <- obissdm::sdm_options("esm")
  parts <- lapply(seq_along(pairs), function(i) {
    pr <- pairs[[i]]
    opt <- base_opt; pmode <- "tune"
    if (mode != "tune" && !is.null(ptr_esm)) {
      j <- which(vapply(ptr_esm$pairs, function(x) setequal(x, pr), logical(1)))
      if (length(j)) {
        bp <- ptr_esm$parameters[[j[1]]]
        opt$features <- bp$features[1]; opt$remult <- as.numeric(bp$remult[1]); pmode <- "pretrained"
        if (mode == "finetune") {
          for (k in names(FINETUNE$esm)) opt[[k]] <- unique(FINETUNE$esm[[k]](opt[[k]]))
          opt$remult <- opt$remult[opt$remult > 0]; pmode <- "finetune"
        }
      } else log_msg("WARNING", "ESM pair ", paste(pr, collapse = "+"), " not in the pretrained log; tuning it")
    }
    sd <- sp_data
    sd$training <- sd$training[, c("presence", pr)]
    if (!is.null(sd$eval_data)) sd$eval_data <- sd$eval_data[, c("presence", pr)]
    f <- try(obissdm::sdm_module_maxent(sd, options = opt, verbose = .log_level <= 10), silent = TRUE)
    if (inherits(f, "try-error")) { log_msg("WARNING", "ESM pair ", paste(pr, collapse = "+"), " failed: ", trimws(f)); return(NULL) }
    score <- 2 * mean(f$cv_metrics$auc, na.rm = TRUE) - 1
    log_msg("INFO", sprintf("ESM pair %2d/%d %-34s %s, regmult %s, features %s, Somers' D %.3f, CV CBI %.3f",
                            i, length(pairs), paste(pr, collapse = " + "), pmode, f$parameters$remult,
                            f$parameters$features, score, mean(f$cv_metrics$cbi, na.rm = TRUE)))
    list(model = f, pair = pr, score = score, mode = pmode, part = i)
  })
  parts <- Filter(Negate(is.null), parts)
  keep <- vapply(parts, function(x) !is.na(x$score) && x$score >= 0, logical(1))   # esm_threshold = 0
  if (any(!keep)) log_msg("INFO", sum(!keep), " ESM pair(s) with Somers' D < 0 dropped")
  parts[keep]
}

# Score-weighted mean CV metric of the ESM (model_species_esm.R: a part with >= 3 NA folds counts 0)
esm_weighted_metric <- function(parts, metric) {
  v <- vapply(parts, function(x) { m <- x$model$cv_metrics[[metric]]; if (sum(is.na(m)) >= 3) 0 else mean(m, na.rm = TRUE) }, numeric(1))
  stats::weighted.mean(v, vapply(parts, `[[`, numeric(1), "score"))
}

check_good_models <- function(fits, metric, th) {   # .cm_check_good_models
  which(vapply(fits, function(m) {
    if (is.logical(m)) return(FALSE)
    v <- mean(m$cv_metrics[[metric]], na.rm = TRUE)
    !is.na(v) && v >= th && sum(is.na(m$cv_metrics[[metric]])) < 4
  }, logical(1)))
}

save_thresholds <- function(preds, sp_data, names_, file) {   # .cm_save_bin_info
  pres <- sp_data$coord_training[sp_data$training$presence == 1, ]
  bg <- sp_data$coord_training[sp_data$training$presence == 0, ]
  rows <- lapply(seq_along(preds), function(i) {
    pr <- preds[[i]] / 100
    v <- terra::extract(pr, pres, ID = FALSE)[, 1]
    v_ok <- sort(stats::na.omit(v), decreasing = TRUE)
    # upstream: rev(sort(v))[ceiling(0.9 * length(v))]; NAs are dropped before counting here
    th <- data.frame(model = names_[i], p10 = v_ok[ceiling(length(v_ok) * 0.9)], mtp = min(v_ok))
    a <- stats::na.omit(terra::extract(pr, bg, ID = FALSE)[, 1])
    ev <- predicts::pa_evaluate(p = v_ok, a = a)
    t2 <- as.data.frame(predicts::threshold(ev))
    ren <- c(kappa = "max_kappa", spec_sens = "max_spec_sens", prevalence = "equal_prevalence")
    for (o in names(ren)) if (o %in% names(t2) && !ren[[o]] %in% names(t2)) names(t2)[names(t2) == o] <- ren[[o]]
    cbind(th, t2)
  })
  out <- dplyr::bind_rows(rows)
  arrow::write_parquet(out, file)
  out
}

save_masks <- function(ecoreg_occ, ecoreg_sel, env, pred_ref, sp_data, bath, max_depth, file) {   # .cm_save_masks
  base <- bath; base[!is.na(base)] <- 1
  ecoreg_occ_mask <- terra::mask(base, ecoreg_occ)
  ecoreg_mask <- terra::mask(base, ecoreg_sel)
  fit_mask <- terra::extend(env$layers[[1]], pred_ref); fit_mask[!is.na(fit_mask)] <- 1
  bl <- terra::classify(bath, matrix(c(-999999, max_depth, NA), ncol = 3), right = FALSE)
  max_depth_mask <- terra::mask(fit_mask, bl)
  pv <- terra::vect(sp_data$coord_training[sp_data$training$presence == 1, ], geom = COORDS, crs = "EPSG:4326")
  conv <- terra::mask(base, terra::hull(pv, type = "convex"))
  circ <- terra::mask(base, terra::hull(pv, type = "circle"))
  buf <- terra::mask(base, terra::buffer(pv, width = 100000))
  masks <- c(ecoreg_occ_mask, ecoreg_mask, fit_mask, max_depth_mask, conv, circ, buf)
  base0 <- bath; base0[!is.na(base0)] <- 0
  masks <- terra::mask(base0, masks, updatevalue = 1, inverse = TRUE)
  names(masks) <- c("native_ecoregions", "fit_ecoregions", "fit_region", "fit_region_max_depth",
                    "convex_hull", "minbounding_circle", "buffer100m")
  write_cog(terra::as.int(masks), file)
}

reduce_model <- function(sdm) {   # .reduce_model_file
  if (grepl("rf_", sdm$name)) {
    for (f in c("err.rate", "predicted", "votes", "oob.times", "y")) sdm$model[[f]] <- NULL
  } else if (sdm$name == "maxent") { sdm$model$dev.ratio <- NULL; sdm$model$beta <- NULL
  } else if (sdm$name == "xgboost") { sdm$model$evaluation_log <- NULL; sdm$model$raw <- NULL }
  sdm
}

# ESM path of run_model (functions/model_species_esm.R): fit, accept, predict, thresholds, masks, log
run_esm <- function(p, sp, sp_data, env, ptr, model_log, summary, treg, t_start, occ, fit_pts,
                    eco_unique, ecoreg_occ, ecoreg_sel, bath, max_depth, conf_file, env_dir,
                    root, pre, pred_out, metric_out, mod_out, quad_n) {
  vars <- env$hypothesis[[1]]; hyp <- names(env$hypothesis)[1]
  mode <- if (p$fit_mode != "tune" && !is.null(ptr$esm)) p$fit_mode else "tune"
  if (p$fit_mode != "tune" && is.null(ptr$esm))
    log_msg("WARNING", "--fit-mode ", p$fit_mode, ": the log has no ESM parameters (model_bestparams$esm); tuning every pair")
  model_log$model_details$hypothesis_tested <- env$hypothesis
  model_log$model_details$best_hypothesis <- hyp
  model_log$model_details$variables <- vars
  sp_data$training <- sp_data$training[, c("presence", vars)]
  if (!is.null(sp_data$eval_data)) sp_data$eval_data <- sp_data$eval_data[, c("presence", vars)]
  log_msg("INFO", "ESM on hypothesis ", hyp, ": ", length(vars), " variables -> ", choose(length(vars), 2),
          " bivariate Maxent models (", mode, ")")

  # PART 5: fit
  parts <- fit_esm(sp_data, vars, mode, ptr$esm)
  treg <- obissdm::.get_time(treg, "Model fit")
  model_log$model_result$esm <- if (length(parts)) "succeeded" else "failed"
  scores <- vapply(parts, `[[`, numeric(1), "score")
  w_metric <- if (length(parts)) esm_weighted_metric(parts, p$tg_metric) else NA
  summary$cv_metrics <- list(esm = if (length(parts)) setNames(lapply(c("auc", "cbi", "pr", "prg"), function(m) esm_weighted_metric(parts, m)), c("auc", "cbi", "pr", "prg")))
  summary$fit <- list(mode = p$fit_mode, esm_mode = mode, params_from = if (!is.null(ptr)) ptr$source,
                      parts = lapply(parts, function(x) list(pair = x$pair, mode = x$mode, score = x$score,
                                                             parameters = x$model$parameters,
                                                             cv_cbi = mean(x$model$cv_metrics$cbi, na.rm = TRUE))))
  if (!length(parts)) { summary$status <- "all_failed"; e <- cond("model_status", "all ESM pairs failed or scored < 0"); e$summary <- summary; stop(e) }
  log_msg("INFO", "ESM: ", length(parts), " pairs kept, score-weighted mean CV ", p$tg_metric, " = ", round(w_metric, 3))
  if (is.na(w_metric) || w_metric < p$tg_threshold) {
    summary$status <- "no_good_model"
    e <- cond("model_status", paste0("ESM score-weighted mean CV ", p$tg_metric, " ", round(w_metric, 3), " < ", p$tg_threshold))
    e$summary <- summary; stop(e)
  }
  model_log$model_good <- 1; model_log$model_good_metric <- p$tg_metric; model_log$model_good_threshold <- p$tg_threshold

  # PART 6: predict every pair, then the score-weighted mean (x 100, uint8)
  scen <- data.frame(scenario = c("current", rep(p$scen_list, each = length(p$dec_list))),
                     year = c(NA, rep(p$dec_list, length(p$scen_list))))
  scen$tag <- ifelse(is.na(scen$year), scen$scenario, paste0(scen$scenario, "_", scen$year))
  files <- list()
  for (k in seq_len(nrow(scen))) {
    e <- obissdm::get_envofgroup(sp$group, depth = sp$hab_depth, load_all = FALSE, scenario = scen$scenario[k],
                                 period = if (is.na(scen$year[k])) NULL else scen$year[k], hypothesis = hyp,
                                 env_folder = env_dir, conf_file = conf_file, verbose = .log_level <= 10)
    e <- terra::subset(e, vars)
    if (hyp == "coastal") e <- terra::mask(e, env$layers[[1]])
    log_msg("INFO", "predicting esm ", scen$tag[k], " (", length(parts), " pairs)")
    stk <- terra::rast(lapply(parts, function(x) terra::as.int(predict(x$model, terra::subset(e, x$pair)) * 100)))
    ens <- terra::as.int(terra::weighted.mean(stk, scores, na.rm = TRUE))
    names(ens) <- scen$tag[k]
    out <- file.path(pred_out, paste0(pre, "_method=esm_scen=", scen$tag[k], "_cog.tif"))
    write_cog(ens, out); files[[length(files) + 1]] <- out
    if (scen$tag[k] == "current") esm_cur <- terra::rast(out)
  }
  treg <- obissdm::.get_time(treg, "Model prediction")

  # metrics: per-fold score-weighted CV metrics, full metrics, parts table, variable importance
  dir.create(metric_out, recursive = TRUE, showWarnings = FALSE)
  cvs <- lapply(parts, function(x) as.data.frame(x$model$cv_metrics))
  cvw <- as.data.frame(apply(simplify2array(lapply(cvs, as.matrix)), c(1, 2), stats::weighted.mean, w = scores, na.rm = TRUE))
  arrow::write_parquet(cvw, file.path(metric_out, paste0(pre, "_method=esm_what=cvmetrics.parquet")))
  fe <- terra::extract(esm_cur / 100, sp_data$coord_training, ID = FALSE)[, 1]
  om <- cbind(what = "full", as.data.frame(t(obissdm::eval_metrics(sp_data$training$presence, fe))))
  if (!is.null(sp_data$coord_eval)) {
    ev <- terra::extract(esm_cur / 100, sp_data$coord_eval, ID = FALSE)[, 1]
    om <- dplyr::bind_rows(om, cbind(what = "eval", as.data.frame(t(obissdm::eval_metrics(sp_data$eval_data$presence, ev)))))
  }
  arrow::write_parquet(om, file.path(metric_out, paste0(pre, "_method=esm_what=fullmetrics.parquet")))
  arrow::write_parquet(do.call(rbind, lapply(parts, function(x) data.frame(
    part = x$part, variable_1 = x$pair[1], variable_2 = x$pair[2], mode = x$mode, score = x$score,
    features = x$model$parameters$features, remult = x$model$parameters$remult,
    cv_auc = mean(x$model$cv_metrics$auc, na.rm = TRUE), cv_cbi = mean(x$model$cv_metrics$cbi, na.rm = TRUE)))),
    file.path(metric_out, paste0(pre, "_method=esm_what=parts.parquet")))
  esm_obj <- structure(lapply(parts, `[[`, "model"), scores = scores, class = c("sdm_esm_result", "list"))
  vi <- try(obissdm::variable_importance_esm(esm_obj, sdm_data = sp_data), silent = TRUE)
  if (!inherits(vi, "try-error")) arrow::write_parquet(as.data.frame(vi), file.path(metric_out, paste0(pre, "_method=esm_what=varimportance.parquet")))

  # PART 9-10: thresholds (row "esm") and masks
  summary$thresholds <- save_thresholds(list(esm_cur), sp_data, "esm", file.path(metric_out, paste0(pre, "_what=thresholds.parquet")))
  files[[length(files) + 1]] <- save_masks(ecoreg_occ, ecoreg_sel, env, esm_cur, sp_data, bath, max_depth,
                                           file.path(pred_out, paste0(pre, "_what=mask_cog.tif")))
  treg <- obissdm::.get_time(treg, "Masks")

  # PART 12: model, fit points, log (model_bestparams$esm in the published layout, so it can be reused)
  if (p$save_models) {
    dir.create(mod_out, recursive = TRUE, showWarnings = FALSE)
    saveRDS(structure(lapply(parts, function(x) reduce_model(x$model)), scores = scores, class = c("sdm_esm_result", "list")),
            file.path(mod_out, paste0(pre, "_method=esm_what=model.rds")))
  }
  model_log$model_bestparams$esm <- list(
    individual_parameters = lapply(parts, function(x) list(remult = x$model$parameters$remult,
                                                          features = x$model$parameters$features, part = x$part)),
    scores = round(scores, 4),
    variable_combinations = lapply(parts, `[[`, "pair"))
  arrow::write_parquet(sp_data$coord_training[sp_data$training$presence == 1, ], file.path(root, paste0(pre, "_what=fitocc.parquet")))
  model_log$other_details <- list(tool = "BAT-SDM_MPAEU mpa_sdm_analysis.R", extent = p$bbox, scenarios = scen$tag,
                                  occurrences = occ$stats, mode_life = sp$mode_life, esm = TRUE,
                                  fit_mode = mode, params_from = if (!is.null(ptr)) ptr$source)
  tr <- as.data.frame(unclass(treg)); model_log$timings <- data.frame(what = row.names(tr), time_mins = tr[, 1])
  obissdm::save_log(model_log, file.path(root, paste0(pre, "_what=log.json")))

  summary$status <- "succeeded"
  summary$model <- list(type = "esm", hab_depth = sp$hab_depth, ecoregions = eco_unique,
                        ecoregions_included = unique(ecoreg_sel$Realm), range_depth = model_log$range_depth,
                        fit_points_before_sac = nrow(fit_pts), fit_points = model_log$model_fit_points,
                        eval_points = model_log$model_eval_points, background = quad_n,
                        block_size = model_log$model_details$block_size, best_hypothesis = hyp, variables = vars,
                        esm_pairs = length(parts), esm_weighted_cv = setNames(list(w_metric), p$tg_metric),
                        good_models = "esm", ensemble = FALSE)
  summary$scenarios <- scen$tag
  summary$files <- unique(sub(paste0("^", normalizePath(p$output_dir, winslash = "/"), "/?"), "",
                              normalizePath(unlist(c(files, list.files(root, recursive = TRUE, full.names = TRUE))), winslash = "/")))
  summary$timings_min <- model_log$timings
  summary$runtime_min <- round(as.numeric(difftime(Sys.time(), t_start, units = "mins")), 2)
  summary
}

run_model <- function(p) {
  t_start <- Sys.time()
  sp_id <- p$taxonid; acro <- p$model_acro
  root <- file.path(p$output_dir, paste0("taxonid=", sp_id), paste0("model=", acro))
  pre <- paste0("taxonid=", sp_id, "_model=", acro)
  pred_out <- file.path(root, "predictions"); metric_out <- file.path(root, "metrics"); mod_out <- file.path(root, "models")
  summary <- list(tool = "mpa_sdm_analysis.R", obissdm_version = as.character(utils::packageVersion("obissdm")),
                  started = format(t_start, "%Y-%m-%dT%H:%M:%S%z"),
                  parameters = p[names(SETTINGS)], status = NA)
  treg <- obissdm::.get_time()

  # 1 species
  sp <- get_species(p)
  if (is.na(sp$group)) input_error("could not assign an SDM group; pass --group")
  log_msg("INFO", "species ", sp_id, " ", sp$name, " | group ", sp$group, " | mode of life ", sp$mode_life,
          " -> ", sp$hab_depth)
  summary$species <- sp
  hyps <- SDM_CONF$variables[[sp$group]]
  if (p$hypotheses != "all") {
    sel <- split_list(p$hypotheses); bad <- setdiff(sel, names(hyps))
    if (length(bad)) input_error("--hypotheses: ", paste(bad, collapse = ","), " not in ", paste(names(hyps), collapse = ","))
    hyps <- hyps[sel]
  }
  ptr <- NULL   # pretrained log (not `pre`, which is the file-name prefix)
  if (p$fit_mode %in% c("pretrained", "finetune")) {
    ptr <- load_pretrained(p)
    log_msg("INFO", "pretrained hyper-parameters from ", ptr$source, " (taxonID ", ptr$taxonid, ", model_date ",
            ptr$model_date, "): ", paste(c(names(ptr$params), if (!is.null(ptr$esm)) paste0("esm (", length(ptr$esm$pairs), " pairs)")), collapse = ", "))
    if (!is.null(ptr$taxonid) && !identical(as.integer(ptr$taxonid), as.integer(sp_id)))
      log_msg("WARNING", "the log.json is for taxonID ", ptr$taxonid, ", not ", sp_id)
    if (p$pretrained_variables && length(ptr$best_hypothesis) && ptr$best_hypothesis %in% names(hyps)) {
      hyps <- hyps[ptr$best_hypothesis]   # download and use only the pretrained variable set
    } else if (p$pretrained_variables) {
      log_msg("WARNING", "pretrained hypothesis '", paste(ptr$best_hypothesis, collapse = ","), "' not in group ",
              sp$group, "; the variable set is chosen as in --fit-mode tune")
    }
  }

  # 3 environment (needed for QC too)
  env_dir <- file.path(normalizePath(p$work_dir, mustWork = FALSE), "env", ext_tag(p$bbox))
  dir.create(env_dir, recursive = TRUE, showWarnings = FALSE)
  prepare_env(p, sp, hyps, env_dir)
  conf_file <- file.path(env_dir, "sdm_conf.yml")
  yaml::write_yaml(list(groups = SDM_CONF$groups,
                        variables = setNames(list(hyps), sp$group)), conf_file)
  bath <- terra::rast(file.path(env_dir, "terrain", "bathymetry_mean.tif"))
  treg <- obissdm::.get_time(treg, "Environmental data")

  # 2 occurrences
  cache_dir <- file.path(p$work_dir, "occurrences", paste0("taxonid=", sp_id), ext_tag(p$bbox))
  dir.create(cache_dir, recursive = TRUE, showWarnings = FALSE)
  base_file <- list.files(file.path(env_dir, "current"), pattern = "\\.tif$", full.names = TRUE)[1]
  base <- terra::rast(base_file)[[1]]
  occ <- load_points(p, sp, base, bath, cache_dir)
  summary$occurrences <- occ$stats
  pts <- occ$points
  if (!is.null(pts)) arrow::write_parquet(pts, file.path(cache_dir, paste0("key=", sp_id, ".parquet")))
  n_fit <- if (is.null(pts)) 0 else sum(pts$data_type == "fit_points")
  log_msg("INFO", "occurrences after QC: ", n_fit, " fit points, ",
          if (is.null(pts)) 0 else sum(pts$data_type == "eval_points"), " eval points")
  treg <- obissdm::.get_time(treg, "Species data loading")
  # full models (>= --min-points), ESM (--esm-min-points .. --min-points - 1, or --esm only), or stop
  use_esm <- p$esm == "only" || (p$esm == "auto" && n_fit < p$min_points)
  need <- if (use_esm) p$esm_min_points else p$min_points
  if (n_fit < need) {
    summary$status <- if (n_fit > 0) "low_data" else "no_data"
    e <- cond("notfound_error", paste0(summary$status, ": ", n_fit, " fit points (< ", need, ") inside the extent",
                                       if (!use_esm && p$esm == "never" && n_fit >= p$esm_min_points) "; --esm auto would fit an ESM" else ""))
    e$summary <- summary; stop(e)
  }
  if (use_esm) log_msg("INFO", "ESM (ensemble of small models): ", n_fit, " fit points",
                       if (p$esm == "only") " (--esm only)" else paste0(" < --min-points ", p$min_points))

  if (dir.exists(file.path(p$output_dir, paste0("taxonid=", sp_id)))) unlink(file.path(p$output_dir, paste0("taxonid=", sp_id)), recursive = TRUE)
  model_log <- obissdm::gen_log(if (use_esm) "esm" else p$algo_list)
  model_log$taxonID <- sp_id; model_log$scientificName <- sp$name; model_log$group <- sp$group
  model_log$hab_depth <- sp$hab_depth; model_log$model_acro <- acro; model_log$model_date <- Sys.Date()
  algo_opts <- algo_options(p)
  fit_mode <- setNames(rep("tune", length(algo_opts)), names(algo_opts))
  if (!is.null(ptr) && !use_esm) { po <- pretrained_options(algo_opts, ptr); algo_opts <- po$opts; fit_mode <- po$mode }
  if (p$fit_mode == "finetune" && !use_esm) { po <- finetune_options(algo_opts, fit_mode); algo_opts <- po$opts; fit_mode <- po$mode }
  for (o in names(algo_opts)) model_log$algorithms_parameters[[o]] <- algo_opts[[o]]

  # PART 1: data loading
  env <- obissdm::get_envofgroup(sp$group, depth = sp$hab_depth, load_all = TRUE, conf_file = conf_file,
                                 env_folder = env_dir, verbose = .log_level <= 10)
  fit_pts <- pts[pts$data_type == "fit_points", COORDS]
  eval_pts <- pts[pts$data_type == "eval_points", COORDS]
  if (!nrow(eval_pts)) eval_pts <- NULL
  model_log$n_init_points <- nrow(fit_pts)
  # .cm_check_coastal
  if ("coastal" %in% names(env$hypothesis) && "wavefetch" %in% names(env$layers)) {
    wv <- terra::extract(env$layers[["wavefetch"]], pts[, COORDS])[, 2]
    drop_coastal <- if (use_esm) (nrow(pts) - sum(is.na(wv))) < 10 else   # filter_mode "esm" / "normal"
      sum(is.na(wv)) > ceiling(nrow(pts) * 0.05) || (nrow(pts) - sum(is.na(wv))) < 15
    if (drop_coastal) {
      env$hypothesis <- env$hypothesis[names(env$hypothesis) != "coastal"]
      env$layers <- terra::subset(env$layers, "wavefetch", negate = TRUE)
      log_msg("INFO", "coastal hypothesis discarded (too many points without wavefetch)")
    }
  }
  if (use_esm) {   # model_species_esm.R: first hypothesis only (pretrained: the log's), no hypothesis test
    h1 <- if (!is.null(ptr) && p$pretrained_variables && length(ptr$best_hypothesis) &&
              ptr$best_hypothesis %in% names(env$hypothesis)) ptr$best_hypothesis else names(env$hypothesis)[1]
    env$hypothesis <- env$hypothesis[h1]
    env$layers <- terra::subset(env$layers, env$hypothesis[[1]])
  }
  # PART 2: realms + depth (.cm_check_ecoregions)
  realms_dir <- file.path(p$work_dir, "source", "shapefiles")
  for (f in REALMS_FILES) fetch(paste0(p$source_url, "/", f), file.path(realms_dir, basename(f)), p$timeout)
  ecoregions <- terra::vect(file.path(realms_dir, "MarineRealms_BO.shp"))
  allp <- rbind(fit_pts, if (!is.null(eval_pts)) eval_pts)
  pv <- terra::vect(allp, geom = COORDS, crs = "EPSG:4326")
  eco_unique <- ecoregions$Realm[terra::is.related(ecoregions, pv, "intersects")]
  model_log$model_details$ecoregions <- eco_unique
  ecoreg_occ <- ecoregions[ecoregions$Realm %in% eco_unique, ]
  sf::sf_use_s2(FALSE)
  buff <- suppressMessages(suppressWarnings(terra::vect(sf::st_buffer(sf::st_as_sf(pv), 0.2))))
  adj <- ecoregions$Realm[terra::is.related(ecoregions, buff, "intersects")]
  ecoreg_sel <- ecoregions[ecoregions$Realm %in% unique(c(eco_unique, adj)), ]
  model_log$model_details$ecoregions_included <- unique(ecoreg_sel$Realm)
  ecoreg_sel <- terra::crop(ecoreg_sel, terra::ext(bath))
  bath_m <- terra::mask(bath, ecoreg_sel)
  bath_pts <- terra::extract(bath_m, allp)
  bath_pts <- bath_pts[!is.na(bath_pts[, 2]), ]
  if (p$limit_by_depth) {
    br <- range(bath_pts[, 2]); br[1] <- br[1] - p$depth_buffer
    br[2] <- ifelse(br[2] + p$depth_buffer > 0, 0, br[2] + p$depth_buffer)
    bath_m[bath_m < br[1] | bath_m > br[2]] <- NA
    env$layers <- terra::mask(env$layers, bath_m)
    if ("coastal" %in% names(env$hypothesis)) env$layers <- terra::mask(env$layers, env$layers$wavefetch)
    model_log$model_details$limited_by_depth <- TRUE; model_log$model_details$depth_buffer <- p$depth_buffer
  } else {
    env$layers <- terra::mask(env$layers, ecoreg_sel)
    if ("coastal" %in% names(env$hypothesis)) env$layers <- terra::mask(env$layers, env$layers$wavefetch)
    model_log$model_details$limited_by_depth <- FALSE
  }
  model_log$range_depth <- range(bath_pts[, 2])
  max_depth <- min(bath_pts[, 2])
  # .cm_check_shallow
  if (min(bath_pts[, 2], na.rm = TRUE) >= -50) {
    for (v in c("bathymetry_mean", "distcoast")) if (v %in% names(env$layers)) {
      env$layers <- terra::subset(env$layers, v, negate = TRUE)
      env$hypothesis <- lapply(env$hypothesis, function(x) x[x != v])
    }
    log_msg("INFO", "shallow species: bathymetry/distcoast removed")
  }
  # SAC thinning
  fit_sac <- try(obissdm::outqc_sac_mantel(fit_pts, env_layers = terra::subset(env$layers, env$hypothesis[[1]]),
                                           plot_result = FALSE, verbose = .log_level <= 10), silent = TRUE)
  if (inherits(fit_sac, "try-error")) { log_msg("WARNING", "SAC thinning failed, all points kept"); fit_sac <- fit_pts }
  log_msg("INFO", "SAC thinning: ", nrow(fit_pts), " -> ", nrow(fit_sac), " fit points")
  # quadrature (.cm_calc_quad; the undefined est_size/model_log in its last branch fixed)
  env_size <- sum(!is.na(terra::values(env$layers[[1]], mat = FALSE)) &
                    stats::complete.cases(terra::values(env$layers)))
  quad <- p$quad_samp
  if (quad <= 1) { quad <- ceiling(env_size * quad); if (quad < 10000) quad <- 10000 }
  if (nrow(fit_sac) >= quad) {
    est <- nrow(fit_sac) * 2
    if (est > env_size) { quad <- env_size; fit_sac <- fit_sac[sample(nrow(fit_sac), floor(quad * 0.9)), ] } else quad <- est
  }
  quad_n <- ifelse(env_size < quad, round(env_size), quad)
  model_log$model_details$background_size <- quad_n
  sp_data <- obissdm::mp_prepare_data(fit_sac, eval_data = eval_pts, species_id = sp$name,
                                      env_layers = env$layers, quad_number = quad_n, verbose = .log_level <= 10)
  block_grid <- obissdm::get_block_grid(sp_data, env$layers, sel_vars = env$hypothesis[[1]], verbose = .log_level <= 10)
  sp_data <- obissdm::mp_prepare_blocks(sp_data, method = "manual", block_types = "spatial_grid",
                                        n_iterate = p$n_iterate, retry_if_zero = TRUE, manual_shp = block_grid,
                                        verbose = .log_level <= 10)
  if (any(table(sp_data$training$presence, sp_data$blocks$folds[["spatial_grid"]])[2, ] == 0)) {
    log_msg("WARNING", "empty fold; retrying blocks with 800 iterations")
    sp_data <- obissdm::mp_prepare_blocks(sp_data, method = "manual", block_types = "spatial_grid",
                                          n_iterate = 800, retry_if_zero = TRUE, manual_shp = block_grid,
                                          verbose = .log_level <= 10)
    if (any(table(sp_data$training$presence, sp_data$blocks$folds[["spatial_grid"]])[2, ] == 0))
      stop("Blocks with less than 1 point. Failed.")
  }
  model_log$model_details$block_size <- unname(sp_data$blocks$grid_resolution)
  model_log$model_fit_points <- sum(sp_data$training$presence)
  model_log$model_eval_points <- if (is.null(sp_data$eval_data)) 0 else sum(sp_data$eval_data$presence)
  log_msg("INFO", "fit points ", model_log$model_fit_points, ", eval points ", model_log$model_eval_points,
          ", background ", quad_n, ", block size ", round(model_log$model_details$block_size, 2), " deg")
  treg <- obissdm::.get_time(treg, "Data preparing")

  if (use_esm) return(run_esm(p, sp, sp_data, env, ptr, model_log, summary, treg, t_start, occ, fit_pts,
                               eco_unique, ecoreg_occ, ecoreg_sel, bath, max_depth, conf_file, env_dir,
                               root, pre, pred_out, metric_out, mod_out, quad_n))

  # PART 4: hypothesis selection (rf); pretrained: the log's variable set
  use_pre_vars <- !is.null(ptr) && p$pretrained_variables && length(ptr$variables) &&
    length(ptr$best_hypothesis) && ptr$best_hypothesis %in% names(env$hypothesis)
  if (use_pre_vars) {
    vars <- intersect(ptr$variables, env$hypothesis[[ptr$best_hypothesis]])
    miss <- setdiff(ptr$variables, vars)
    if (length(miss)) log_msg("WARNING", "pretrained variables not available here (dropped): ", paste(miss, collapse = ", "))
    multi <- list(best_model = ptr$best_hypothesis, best_variables = vars)
    log_msg("INFO", "variable set from the pretrained log (no hypothesis test)")
  } else if (length(env$hypothesis) != 1) {
    log_msg("INFO", "testing hypotheses ", paste(names(env$hypothesis), collapse = ", "), " with rf")
    multi <- obissdm::sdm_multhypo(sdm_data = sp_data, sdm_method = "rf", variables = env$hypothesis,
                                   options = algo_opts[["rf"]], verbose = .log_level <= 10)
  } else {
    multi <- list(best_model = names(env$hypothesis), best_variables = env$hypothesis[[1]])
  }
  model_log$model_details$hypothesis_tested <- env$hypothesis
  model_log$model_details$best_hypothesis <- multi$best_model
  model_log$model_details$variables <- multi$best_variables
  log_msg("INFO", "best hypothesis ", multi$best_model, ": ", paste(multi$best_variables, collapse = ", "))
  sp_data$training <- sp_data$training[, c("presence", multi$best_variables)]
  if (!is.null(sp_data$eval_data)) sp_data$eval_data <- sp_data$eval_data[, c("presence", multi$best_variables)]
  treg <- obissdm::.get_time(treg, "Model selection")

  # PART 5: fit (.cm_model_fit) - see "Model fit" above: tune = grid search, pretrained = one combination
  fits <- fit_models(sp_data, p$algo_list, algo_opts, fit_mode, p$tg_metric)
  for (i in seq_along(p$algo_list)) model_log$model_result[[p$algo_list[i]]] <- if (is.logical(fits[[i]])) "failed" else "succeeded"
  treg <- obissdm::.get_time(treg, "Model fit")
  summary$cv_metrics <- setNames(lapply(fits, function(f) if (is.logical(f)) NULL else
    as.list(colMeans(f$cv_metrics[, intersect(c("auc", "cbi", "pr", "prg"), names(f$cv_metrics)), drop = FALSE], na.rm = TRUE))),
    p$algo_list)
  if (!any(unlist(model_log$model_result) == "succeeded")) { summary$status <- "all_failed"; stop(cond("model_status", "all models failed")) }
  good <- check_good_models(fits, p$tg_metric, p$tg_threshold)
  if (!length(good)) {
    summary$status <- "no_good_model"
    e <- cond("model_status", paste0("no model reached mean CV ", p$tg_metric, " >= ", p$tg_threshold)); e$summary <- summary; stop(e)
  }
  good_names <- p$algo_list[good]
  model_log$model_good <- good_names; model_log$model_good_metric <- p$tg_metric; model_log$model_good_threshold <- p$tg_threshold
  log_msg("INFO", "good models: ", paste(good_names, collapse = ", "))

  # PART 6: predict (.cm_predict_models; no MESS/SHAPE)
  scen <- data.frame(scenario = c("current", rep(p$scen_list, each = length(p$dec_list))),
                     year = c(NA, rep(p$dec_list, length(p$scen_list))))
  scen$tag <- ifelse(is.na(scen$year), scen$scenario, paste0(scen$scenario, "_", scen$year))
  files <- list()
  env_pred <- lapply(seq_len(nrow(scen)), function(k) {
    e <- obissdm::get_envofgroup(sp$group, depth = sp$hab_depth, load_all = FALSE, scenario = scen$scenario[k],
                                 period = if (is.na(scen$year[k])) NULL else scen$year[k],
                                 hypothesis = multi$best_model, env_folder = env_dir, conf_file = conf_file,
                                 verbose = .log_level <= 10)
    e <- terra::subset(e, colnames(sp_data$training)[-1])
    if (multi$best_model == "coastal") e <- terra::mask(e, env$layers[[1]])
    e
  })
  preds <- list()   # integer rasters per model per scenario
  for (id in good) {
    mname <- fits[[id]]$name
    preds[[mname]] <- list()
    for (k in seq_len(nrow(scen))) {
      log_msg("INFO", "predicting ", mname, " ", scen$tag[k])
      pr <- predict(fits[[id]], env_pred[[k]])
      names(pr) <- scen$tag[k]
      pr <- terra::as.int(pr * 100)
      out <- file.path(pred_out, paste0(pre, "_method=", mname, "_scen=", scen$tag[k], "_cog.tif"))
      write_cog(pr, out)
      preds[[mname]][[scen$tag[k]]] <- terra::rast(out)
      files[[length(files) + 1]] <- out
    }
  }
  treg <- obissdm::.get_time(treg, "Model prediction")

  # response curves, variable importance (parquet only, no figures)
  dir.create(metric_out, recursive = TRUE, showWarnings = FALSE)
  for (id in good) {
    mname <- fits[[id]]$name
    rc <- try(obissdm::resp_curves(fits[[id]], terra::subset(env$layers, multi$best_variables), sdm_data = sp_data), silent = TRUE)
    if (!inherits(rc, "try-error")) arrow::write_parquet(as.data.frame(rc), file.path(metric_out, paste0(pre, "_method=", mname, "_what=respcurves.parquet")))
    vi <- try(obissdm::variable_importance(fits[[id]], sdm_data = sp_data), silent = TRUE)
    if (!inherits(vi, "try-error")) arrow::write_parquet(as.data.frame(vi), file.path(metric_out, paste0(pre, "_method=", mname, "_what=varimportance.parquet")))
  }

  # PART 8: ensemble (.cm_ensemble_models): median + SD of the good models' integer rasters
  cur_preds <- lapply(good, function(id) preds[[fits[[id]]$name]][["current"]])
  th_names <- good_names
  if (p$ensemble && length(good) > 1) {
    for (k in seq_len(nrow(scen))) {
      stk <- terra::rast(lapply(good, function(id) preds[[fits[[id]]$name]][[scen$tag[k]]]))
      ens <- obissdm::ensemble_models("median", stk)
      e1 <- terra::as.int(ens[[1]]); e2 <- terra::as.int(ens[[2]])
      names(e1) <- scen$tag[k]; names(e2) <- paste0(scen$tag[k], "_sd")
      out <- file.path(pred_out, paste0(pre, "_method=ensemble_scen=", scen$tag[k], "_cog.tif"))
      write_cog(c(e1, e2), out)
      files[[length(files) + 1]] <- out
      if (scen$tag[k] == "current") ens_cur <- terra::rast(out)[[1]]
    }
    model_log$model_result$ensemble <- "succeeded"
    cur_preds <- c(cur_preds, list(ens_cur)); th_names <- c(th_names, "ensemble")
    fe <- terra::extract(ens_cur / 100, sp_data$coord_training, ID = FALSE)[, 1]
    em <- obissdm::eval_metrics(sp_data$training$presence, fe)
    arrow::write_parquet(cbind(as.data.frame(t(em)), what = "full", origin = "fit_data"),
                         file.path(metric_out, paste0(pre, "_method=ensemble_what=cvmetrics.parquet")))
    treg <- obissdm::.get_time(treg, "Ensemble")
  }

  # PART 9: thresholds
  th <- save_thresholds(cur_preds, sp_data, th_names, file.path(metric_out, paste0(pre, "_what=thresholds.parquet")))
  summary$thresholds <- th
  # PART 10: masks
  mask_file <- save_masks(ecoreg_occ, ecoreg_sel, env, cur_preds[[1]], sp_data, bath, max_depth,
                          file.path(pred_out, paste0(pre, "_what=mask_cog.tif")))
  files[[length(files) + 1]] <- mask_file
  treg <- obissdm::.get_time(treg, "Masks")

  # PART 12: metrics, models, fit points, log
  for (id in good) {
    mname <- fits[[id]]$name; f0 <- file.path(metric_out, paste0(pre, "_method=", mname))
    arrow::write_parquet(as.data.frame(fits[[id]]$cv_metrics), paste0(f0, "_what=cvmetrics.parquet"))
    om <- dplyr::bind_rows(list(full = as.data.frame(t(fits[[id]]$full_metrics)),
                                eval = if (!is.null(fits[[id]]$eval_metrics)) as.data.frame(t(fits[[id]]$eval_metrics))), .id = "what")
    arrow::write_parquet(om, paste0(f0, "_what=fullmetrics.parquet"))
    if (p$save_models) {
      dir.create(mod_out, recursive = TRUE, showWarnings = FALSE)
      saveRDS(reduce_model(fits[[id]]), file.path(mod_out, paste0(pre, "_method=", mname, "_what=model.rds")))
    }
  }
  for (i in seq_along(p$algo_list)) if (!is.logical(fits[[i]])) model_log$model_bestparams[[p$algo_list[i]]] <- fits[[i]]$parameters
  arrow::write_parquet(sp_data$coord_training[sp_data$training$presence == 1, ], file.path(root, paste0(pre, "_what=fitocc.parquet")))
  model_log$other_details <- list(tool = "BAT-SDM_MPAEU mpa_sdm_analysis.R", extent = p$bbox,
                                  fit_mode = as.list(fit_mode), params_from = if (!is.null(ptr)) ptr$source,
                                  scenarios = scen$tag, occurrences = occ$stats,
                                  mode_life = sp$mode_life)
  tr <- as.data.frame(unclass(treg)); model_log$timings <- data.frame(what = row.names(tr), time_mins = tr[, 1])
  obissdm::save_log(model_log, file.path(root, paste0(pre, "_what=log.json")))

  summary$status <- "succeeded"
  summary$model <- list(hab_depth = sp$hab_depth, ecoregions = eco_unique, ecoregions_included = unique(ecoreg_sel$Realm),
                        range_depth = model_log$range_depth, fit_points_before_sac = nrow(fit_pts),
                        fit_points = model_log$model_fit_points, eval_points = model_log$model_eval_points,
                        background = quad_n, block_size = model_log$model_details$block_size,
                        hypotheses_tested = names(env$hypothesis), best_hypothesis = multi$best_model,
                        variables = multi$best_variables, good_models = good_names,
                        ensemble = isTRUE(model_log$model_result$ensemble == "succeeded"),
                        best_params = setNames(lapply(good, function(id) fits[[id]]$parameters), good_names))
  summary$fit <- list(mode = p$fit_mode, per_algorithm = as.list(fit_mode),
                      params_from = if (!is.null(ptr)) ptr$source,
                      pretrained_params = if (!is.null(ptr)) ptr$params[intersect(names(ptr$params), p$algo_list)],
                      chosen_params = setNames(lapply(fits, function(f) if (is.logical(f)) NULL else f$parameters), p$algo_list),
                      variables_from = if (use_pre_vars) "pretrained log" else if (length(env$hypothesis) != 1) "sdm_multhypo (rf)" else "single hypothesis",
                      options_used = algo_opts)
  summary$scenarios <- scen$tag
  summary$files <- sub(paste0("^", normalizePath(p$output_dir, winslash = "/"), "/?"), "",
                       normalizePath(unlist(c(files, list.files(root, recursive = TRUE, full.names = TRUE))), winslash = "/"))
  summary$files <- unique(summary$files)
  summary$timings_min <- model_log$timings
  summary$runtime_min <- round(as.numeric(difftime(Sys.time(), t_start, units = "mins")), 2)
  summary
}

# ---- Main --------------------------------------------------------------------
write_summary <- function(summary, p) {
  if (is.null(p$output_dir)) return(invisible(NULL))
  dir.create(p$output_dir, recursive = TRUE, showWarnings = FALSE)
  f <- file.path(p$output_dir, paste0("taxonid=", p$taxonid, "_run_summary.json"))
  jsonlite::write_json(summary, f, pretty = TRUE, auto_unbox = TRUE, null = "null", na = "null", digits = NA)
  log_msg("INFO", "summary: ", f)
}

main <- function() {
  p <- NULL; summary <- list(status = "error")
  code <- tryCatch({
    p <- parse_params(commandArgs(trailingOnly = TRUE))
    .log_level <<- LEVELS[[toupper(p$log_level)]]
    p <- validate_params(p)
    set.seed(p$seed)
    suppressPackageStartupMessages({ library(terra); library(obissdm) })
    terra::terraOptions(progress = 0)
    log_msg("INFO", "obissdm ", as.character(utils::packageVersion("obissdm")), ", terra ",
            as.character(utils::packageVersion("terra")), "; taxonid ", p$taxonid, ", extent ",
            paste(p$bbox, collapse = ","), ", scenarios ", paste(c("current", if (length(p$scen_list))
              paste0(rep(p$scen_list, each = length(p$dec_list)), "_", p$dec_list)), collapse = ","),
            ", algorithms ", paste(p$algo_list, collapse = ","))
    summary <- run_model(p)
    log_msg("INFO", "succeeded in ", summary$runtime_min, " min; results under ",
            file.path(p$output_dir, paste0("taxonid=", p$taxonid)))
    0L
  }, input_error = function(e) {
    log_msg("ERROR", conditionMessage(e)); summary$status <<- "invalid_input"; summary$error <<- conditionMessage(e); 2L
  }, notfound_error = function(e) {
    log_msg("ERROR", conditionMessage(e))
    if (!is.null(e$summary)) summary <<- e$summary else summary$status <<- "not_found"
    summary$error <<- conditionMessage(e); 3L
  }, model_status = function(e) {
    log_msg("ERROR", conditionMessage(e)); if (!is.null(e$summary)) summary <<- e$summary
    summary$error <<- conditionMessage(e); 1L
  }, error = function(e) {
    log_msg("ERROR", conditionMessage(e)); summary$error <<- conditionMessage(e); 1L
  })
  if (!is.null(p) && code != 2L) {
    if (is.null(summary$parameters)) summary$parameters <- p[names(SETTINGS)]
    try(write_summary(summary, p), silent = TRUE)
  }
  quit(status = code, save = "no")
}

if (sys.nframe() == 0L || !interactive()) main()
