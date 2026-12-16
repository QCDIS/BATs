#!/usr/bin/env Rscript
# render_ui.R - render the BAT-Viewer UI (R + leaflet + Quarto, modelled on BAT-Output/render_dashboard.R). # nolint: line_length_linter.
#
# For each site_viewer.py output folder it renders
#   <SITE>_dashboard.html  self-contained site dashboard (data, maps and the brief PDF embedded)
#   <SITE>_brief.pdf       the BAT-Policy brief as a PDF (Quarto -> Typst), when a brief.json is given
# and once for all of them
#   site_picker.html       map + searchable table of the marine Natura 2000 sites, linking the rendered dashboards.
#
# Usage:
#   Rscript render_ui.R --viewer=SITE=FOLDER[,SITE=FOLDER...] [--briefs=DIR] [--output=DIR] [--sites=DIR]
#                       [--pages=dashboard,brief,picker]
#   --viewer  site_viewer.py output folders (each holds dashboard.json and overview.png)
#   --briefs  BAT-Policy --viewer output folder (holds viewer/<SITE>/brief.json); optional
#   --output  output folder (default output_ui)
#   --sites   folder with natura2000_marine_sites.csv/.geojson (default: ../data/sites next to this script)
# Arguments override the environment variables UI_VIEWER, UI_BRIEFS, UI_OUTPUT, UI_SITES, UI_PAGES, which override
# the defaults. QUARTO_PATH points to a Quarto binary that is not on PATH.
#
# Exit codes: 0 ok, 1 usage error, 2 invalid input, 3 Quarto render failed. Writes ui_summary.json.

# ---- settings ---------------------------------------------------------------------------------------------------------
DEFAULTS <- list(viewer = "", briefs = "", output = "output_ui", sites = "", pages = "dashboard,brief,picker")
QUARTO_BIN <- Sys.getenv("QUARTO_PATH", "quarto")
UI_FILES <- c("site_dashboard.qmd", "brief.qmd", "site_picker.qmd", "site_map.R")
REQUIRED_KEYS <- c("meta", "kpis", "site_boundary", "layers", "eunis", "annex1", "species", "conservation",
                   "characteristic", "ias", "sampling", "modules", "about")
# -----------------------------------------------------------------------------------------------------------------------

suppressPackageStartupMessages(library(jsonlite))
script_dir <- local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f)) dirname(normalizePath(f[1])) else getwd()
})
die <- function(code, ...) { message("ERROR: ", ...); quit(status = code, save = "no") }

# ---- arguments: CLI > env > default ----------------------------------------------------------------------------------
opt <- DEFAULTS
for (k in names(opt)) { v <- Sys.getenv(paste0("UI_", toupper(k)), ""); if (nzchar(v)) opt[[k]] <- v }
for (a in commandArgs(trailingOnly = TRUE)) {
  if (a %in% c("-h", "--help")) {
    cat("Usage: Rscript render_ui.R --viewer=SITE=FOLDER[,..] [--briefs=DIR] [--output=DIR] [--sites=DIR]",
        "[--pages=dashboard,brief,picker]\n"); quit(status = 0, save = "no")
  }
  kv <- regmatches(a, regexec("^--(viewer|briefs|output|sites|pages)=(.*)$", a))[[1]]
  if (length(kv) != 3) die(1, "unknown argument: ", a)
  opt[[kv[2]]] <- kv[3]
}
pages <- trimws(strsplit(opt$pages, ",")[[1]])
if (any(!pages %in% c("dashboard", "brief", "picker"))) die(1, "--pages must be from dashboard,brief,picker")
sites_dir <- if (nzchar(opt$sites)) opt$sites else file.path(script_dir, "..", "data", "sites")
out_dir <- normalizePath(opt$output, mustWork = FALSE)
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

specs <- list()
for (item in trimws(strsplit(opt$viewer, ",")[[1]])) {
  if (!nzchar(item)) next
  p <- strsplit(item, "=", fixed = TRUE)[[1]]
  if (length(p) != 2) die(1, "--viewer item '", item, "' must be SITE=FOLDER")
  specs[[p[1]]] <- normalizePath(p[2], mustWork = FALSE)
}
if (!length(specs) && !identical(pages, "picker")) die(1, "--viewer SITE=FOLDER is required (or --pages=picker)")

# ---- Quarto renders in a private work folder (the image's /app is read-only for the non-root user) --------------------
work <- file.path(tempdir(), "bat-viewer-ui")
dir.create(file.path(work, "assets"), recursive = TRUE, showWarnings = FALSE)
file.copy(file.path(script_dir, UI_FILES), work, overwrite = TRUE)
file.copy(list.files(file.path(script_dir, "assets"), full.names = TRUE), file.path(work, "assets"), overwrite = TRUE)
setwd(work)   # Quarto writes --output relative to the working directory

quarto <- function(qmd, out_name, params) {
  args <- c("render", shQuote(file.path(work, qmd)), "--output", shQuote(out_name))
  for (k in names(params)) args <- c(args, "-P", shQuote(paste0(k, ":", params[[k]])))
  message("Rendering ", qmd, " -> ", out_name)
  status <- system2(QUARTO_BIN, args)
  produced <- file.path(work, out_name)
  if (!identical(as.integer(status), 0L) || !file.exists(produced)) die(3, "quarto render of ", qmd, " failed")
  file.copy(produced, file.path(out_dir, out_name), overwrite = TRUE)
  unlink(produced)
  file.path(out_dir, out_name)
}

# ---- validate and render per site --------------------------------------------------------------------------------------
done <- list()
for (site in names(specs)) {
  folder <- specs[[site]]
  dj <- file.path(folder, "dashboard.json")
  if (!file.exists(dj)) die(2, "dashboard.json not found in ", folder)
  d <- tryCatch(fromJSON(dj, simplifyVector = FALSE), error = function(e) die(2, "cannot parse ", dj, ": ",
                                                                               conditionMessage(e)))
  miss <- setdiff(REQUIRED_KEYS, names(d))
  if (length(miss)) die(2, dj, " lacks keys: ", paste(miss, collapse = ", "))
  if (!identical(d$meta$site_code, site)) die(2, dj, " holds site ", d$meta$site_code, ", not ", site)
  bj <- if (nzchar(opt$briefs)) file.path(opt$briefs, "viewer", site, "brief.json") else ""
  if (nzchar(bj) && !file.exists(bj)) { message("WARNING no brief for ", site, " (", bj, ")"); bj <- "" }
  pdf <- ""
  if ("brief" %in% pages && nzchar(bj)) {
    # Typst reads images only from inside the project folder: copy the map next to brief.qmd
    ov <- paste0("overview_", site, ".png")
    if (file.exists(file.path(folder, "overview.png"))) file.copy(file.path(folder, "overview.png"),
                                                                  file.path(work, ov), overwrite = TRUE)
    pdf <- quarto("brief.qmd", paste0(site, "_brief.pdf"), list(brief = normalizePath(bj), overview = ov))
  }
  html <- ""
  if ("dashboard" %in% pages) {
    html <- quarto("site_dashboard.qmd", paste0(site, "_dashboard.html"),
                   list(data = normalizePath(dj), brief = if (nzchar(bj)) normalizePath(bj) else "", pdf = pdf))
  }
  done[[site]] <- list(dashboard = html, brief_pdf = pdf, brief_json = bj,
                       dashboard_bytes = if (nzchar(html)) file.size(html) else NA,
                       pdf_bytes = if (nzchar(pdf)) file.size(pdf) else NA)
}

# ---- site picker ---------------------------------------------------------------------------------------------------------
picker <- ""
if ("picker" %in% pages) {
  csv <- file.path(sites_dir, "natura2000_marine_sites.csv")
  if (!file.exists(csv)) die(2, "site catalogue not found: ", csv)
  rendered <- sub("_dashboard\\.html$", "", list.files(out_dir, pattern = "_dashboard\\.html$"))
  picker <- quarto("site_picker.qmd", "site_picker.html",
                   list(sites = normalizePath(csv),
                        outlines = normalizePath(file.path(sites_dir, "natura2000_marine_sites.geojson"),
                                                 mustWork = FALSE),
                        rendered = paste(rendered, collapse = ",")))
}

summary <- list(status = "ok", rendered = format(Sys.time(), "%Y-%m-%dT%H:%M:%S%z"), sites = done,
                site_picker = picker, pages = pages, self_contained = TRUE)
write_json(summary, file.path(out_dir, "ui_summary.json"), auto_unbox = TRUE, pretty = TRUE, null = "null", na = "null")
message("Wrote ", length(done), " site page(s) and ", ifelse(nzchar(picker), "the site picker", "no picker"), " to ",
        out_dir)
