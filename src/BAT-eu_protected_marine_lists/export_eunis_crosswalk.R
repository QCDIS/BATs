# Export EUNIS marine 2022 <-> Habitats Directive Annex I crosswalks from the
# CRAN package eunis.habitats 0.1.0 (data redistributed from the EEA EUNIS
# database). Run: Rscript --vanilla export_eunis_crosswalk.R  (from the folder root)
#
# Why this script exists: the EEA publishes the EUNIS <-> Annex I crosswalk only
# inside the eunis.habitats R package, not as a plain table. build_lists.py is
# pure Python, so this one-off script turns the package data into CSV files that
# build_lists.py reads (load_eunis()). Re-run it only when the package is updated.
#
# Input  (the CRAN source tarball raw/eunis/eunis.habitats_0.1.0.tar.gz unpacked in
#         place; the package does not need to be installed):
#   raw/eunis/eunis.habitats/R/sysdata.rda          internal data: crosswalks_tbl
#   raw/eunis/eunis.habitats/data/eunis_habitats.rda exported data: eunis_habitats
# Output (written to raw/eunis/):
#   crosswalk_Annex_I_to_EUNIS_M_2022.csv   columns from,to (Annex I code -> EUNIS 2022 code)
#   crosswalk_EUNIS_M_2022_to_Annex_I.csv   columns from,to (EUNIS 2022 code -> Annex I code)
#   eunis_marine_2022_codes.csv             columns code,level,name (all EUNIS marine 2022 habitats)

# ---- Settings ---------------------------------------------------------------
WORK_DIR      <- "raw/eunis"                               # inputs are read and outputs written here
SYSDATA_RDA   <- "eunis.habitats/R/sysdata.rda"           # package-internal data (crosswalks_tbl)
HABITATS_RDA  <- "eunis.habitats/data/eunis_habitats.rda" # package data (eunis_habitats)
ANNEX_I       <- "Annex_I"                                 # package name of the Habitats Directive Annex I list
EUNIS_MARINE  <- "EUNIS_M_2022"                            # package name of the EUNIS marine 2022 classification
KEEP_CLASSIFICATIONS <- c(ANNEX_I, EUNIS_MARINE)           # export only crosswalks between these two
CROSSWALK_FILE_PATTERN <- "crosswalk_%s_to_%s.csv"         # filled with the from / to classification names
CODES_FILE    <- "eunis_marine_2022_codes.csv"             # list of all EUNIS marine 2022 habitats

setwd(WORK_DIR)

# ---- 1. Crosswalks --------------------------------------------------------
# crosswalks_tbl is a table with one row per pair of classifications: `from` and
# `to` name the two classifications, and `crosswalk` holds the mapping itself.
# load() into a separate environment so the package data does not clutter the
# global workspace.
e <- new.env(); load(SYSDATA_RDA, envir = e)
ct <- e$crosswalks_tbl
fr <- ct[["from"]]; to <- ct[["to"]]; cw <- ct[["crosswalk"]]
for (i in seq_along(fr)) {
  # Keep only the two crosswalks between Annex I and EUNIS marine 2022
  # (the package also links other classifications, e.g. EUNIS 2012).
  if (!(fr[i] %in% KEEP_CLASSIFICATIONS && to[i] %in% KEEP_CLASSIFICATIONS)) next
  # Each crosswalk is a two-column table: column 1 = source code (a),
  # column 2 = a list of the matching target codes (b), one list per source code.
  x <- cw[[i]]; a <- x[[1]]; b <- x[[2]]
  out <- character(0)
  # Flatten to one "from,to" line per pair. A source code with no target still
  # gets a line with an empty `to`, so "no crosswalk" stays visible in the CSV.
  for (j in seq_along(a)) { v <- unlist(b[[j]]); if (length(v) == 0) v <- ""; out <- c(out, paste0(a[j], ",", v)) }
  writeLines(c("from,to", out), sprintf(CROSSWALK_FILE_PATTERN, fr[i], to[i]))
}

# ---- 2. EUNIS marine 2022 code list ----------------------------------------
# eunis_habitats lists every habitat of every EUNIS classification; keep the
# marine 2022 one. build_lists.py uses it to look up habitat names by code.
d <- new.env(); load(HABITATS_RDA, envir = d)
h <- d$eunis_habitats
k <- h[["classification"]] == EUNIS_MARINE
# Names are quoted in the CSV (they contain commas), so replace any double
# quotes inside a name with single quotes to keep the CSV valid.
nm <- gsub('"', "'", h[["name"]][k])
writeLines(c("code,level,name", paste0(h[["code"]][k], ",", h[["level"]][k], ",\"", nm, "\"")), CODES_FILE)
cat("ok\n")
