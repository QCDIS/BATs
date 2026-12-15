#!/usr/bin/env Rscript
# render_dashboard.R - render the Natura2000 dashboard (natura2000_dashboard.qmd) from a JSON file.
#
# The JSON is read once, at render time. The output is ONE self-contained HTML file: the data,
# the map geometry, charts, JavaScript and CSS are embedded, so the page does not load the JSON
# or any other dataset when it is opened (only the background map tiles come from the web).
#
# Usage:
#   Rscript render_dashboard.R [--data=FILE.json] [--output=FILE.html]
# Arguments override environment variables (DASHBOARD_DATA, DASHBOARD_OUTPUT), which override
# the defaults below.
#
# Exit codes: 0 ok, 1 usage error, 2 invalid input data, 3 Quarto render failed.
# Writes summary.json next to the HTML file.

# ---- settings ---------------------------------------------------------------
DEFAULT_DATA   <- "data/natura2000_dashboard.json"
DEFAULT_OUTPUT <- "output/natura2000_dashboard.html"
QMD_FILE       <- "natura2000_dashboard.qmd"
QUARTO_BIN     <- Sys.getenv("QUARTO_PATH", "quarto")
REQUIRED_KEYS  <- c("meta", "kpis", "eunis", "annex1", "site_boundary", "species",
                    "sampling", "about")
TABLE_COLUMNS  <- c("code", "habitat", "area_km2", "share_pct", "species", "occurrences", "color")
# -----------------------------------------------------------------------------

suppressPackageStartupMessages(library(jsonlite))

script_dir <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f[1])) else getwd()
})

die <- function(code, ...) {
  message("ERROR: ", ...)
  quit(status = code, save = "no")
}

# ---- arguments ----------------------------------------------------------------
args <- commandArgs(trailingOnly = TRUE)
opt <- list(data = Sys.getenv("DASHBOARD_DATA", DEFAULT_DATA),
            output = Sys.getenv("DASHBOARD_OUTPUT", DEFAULT_OUTPUT))
for (a in args) {
  if (a %in% c("-h", "--help")) {
    cat("Usage: Rscript render_dashboard.R [--data=FILE.json] [--output=FILE.html]\n")
    quit(status = 0, save = "no")
  }
  kv <- regmatches(a, regexec("^--(data|output)=(.+)$", a))[[1]]
  if (length(kv) != 3) die(1, "unknown argument: ", a)
  opt[[kv[2]]] <- kv[3]
}
# relative paths are relative to the current directory, else to the script folder
resolve <- function(p, must_exist) {
  if (file.exists(p) || !must_exist) return(normalizePath(p, mustWork = FALSE))
  alt <- file.path(script_dir, p)
  if (file.exists(alt)) normalizePath(alt) else normalizePath(p, mustWork = FALSE)
}
data_file <- resolve(opt$data, TRUE)
out_file  <- resolve(opt$output, FALSE)
qmd       <- file.path(script_dir, QMD_FILE)

# ---- validate the input JSON -------------------------------------------------------
if (!file.exists(data_file)) die(2, "data file not found: ", data_file)
d <- tryCatch(fromJSON(data_file, simplifyVector = TRUE),
              error = function(e) die(2, "cannot parse JSON: ", conditionMessage(e)))
missing <- setdiff(REQUIRED_KEYS, names(d))
if (length(missing)) die(2, "JSON lacks top-level keys: ", paste(missing, collapse = ", "))
for (k in c("eunis", "annex1")) {
  miss <- setdiff(TABLE_COLUMNS, names(d[[k]]$table))
  if (length(miss)) die(2, k, ".table lacks columns: ", paste(miss, collapse = ", "))
  if (!identical(d[[k]]$geometry$type, "FeatureCollection"))
    die(2, k, ".geometry is not a GeoJSON FeatureCollection")
}
if (nrow(d$kpis) < 4) die(2, "kpis needs 4 entries, found ", nrow(d$kpis))

# ---- render ---------------------------------------------------------------------------
dir.create(dirname(out_file), showWarnings = FALSE, recursive = TRUE)
cmd_args <- c("render", shQuote(qmd), "-P", shQuote(paste0("data:", data_file)),
              "--output", shQuote(basename(out_file)),
              "--output-dir", shQuote(dirname(out_file)))
message("Rendering ", basename(qmd), " with ", data_file)
status <- system2(QUARTO_BIN, cmd_args)
if (!identical(as.integer(status), 0L) || !file.exists(out_file))
  die(3, "quarto render failed (status ", status, ")")

# ---- summary ------------------------------------------------------------------------------
summary <- list(
  status = "ok",
  input = data_file,
  output = out_file,
  output_bytes = file.size(out_file),
  self_contained = TRUE,
  site = d$meta$site_name,
  kpis = setNames(as.list(d$kpis$value), d$kpis$id),
  eunis_habitats = nrow(d$eunis$table),
  annex1_habitats = nrow(d$annex1$table),
  species_listed = nrow(d$species),
  rendered = format(Sys.time(), "%Y-%m-%dT%H:%M:%S%z"))
write_json(summary, file.path(dirname(out_file), "summary.json"), auto_unbox = TRUE,
           pretty = TRUE)
message("Wrote ", out_file, sprintf(" (%.1f MB)", file.size(out_file) / 1e6))
