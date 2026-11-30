# Export EUNIS marine 2022 <-> Habitats Directive Annex I crosswalks from the
# CRAN package eunis.habitats 0.1.0 (data redistributed from the EEA EUNIS
# database). Run: Rscript --vanilla export_eunis_crosswalk.R  (from the folder root)
setwd("raw/eunis")
e <- new.env(); load("eunis.habitats/R/sysdata.rda", envir = e)
ct <- e$crosswalks_tbl
fr <- ct[["from"]]; to <- ct[["to"]]; cw <- ct[["crosswalk"]]
for (i in seq_along(fr)) {
  if (!(fr[i] %in% c("Annex_I", "EUNIS_M_2022") && to[i] %in% c("Annex_I", "EUNIS_M_2022"))) next
  x <- cw[[i]]; a <- x[[1]]; b <- x[[2]]
  out <- character(0)
  for (j in seq_along(a)) { v <- unlist(b[[j]]); if (length(v) == 0) v <- ""; out <- c(out, paste0(a[j], ",", v)) }
  writeLines(c("from,to", out), sprintf("crosswalk_%s_to_%s.csv", fr[i], to[i]))
}
d <- new.env(); load("eunis.habitats/data/eunis_habitats.rda", envir = d)
h <- d$eunis_habitats
k <- h[["classification"]] == "EUNIS_M_2022"
nm <- gsub('"', "'", h[["name"]][k])
writeLines(c("code,level,name", paste0(h[["code"]][k], ",", h[["level"]][k], ",\"", nm, "\"")), "eunis_marine_2022_codes.csv")
cat("ok\n")
