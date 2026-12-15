#!/usr/bin/env Rscript
# make_example_data.R - write the example dashboard dataset (data/natura2000_dashboard.json).
#
# The dashboard (natura2000_dashboard.qmd) reads everything it shows from one JSON file.
# This script builds an EXAMPLE file: the figures in the KPI boxes and the EUNIS table are
# taken from the BMD Natura2000 mock-up, and the habitat map is SYNTHETIC geometry
# (Voronoi-style habitat patches inside a made-up site outline). Replace the JSON with real
# BAT output to show a real site; the schema is documented in README.md.
#
# Usage:  Rscript make_example_data.R [output.json]

suppressPackageStartupMessages({
  library(sf)
  library(jsonlite)
})

# ---- settings ---------------------------------------------------------------
OUT_FILE      <- "data/natura2000_dashboard.json"
SEED          <- 42
SITE_CENTRE   <- c(-4.95, 36.68)   # lon, lat of the synthetic site (WGS84)
SITE_AREA_KM2 <- 296               # target area of the synthetic outline
EQUAL_AREA    <- 3035              # ETRS89-LAEA, for areas and the grid
CELL_SIZE_M   <- 450               # hexagon size of the habitat mosaic
N_PATCH_SEEDS <- 260               # number of habitat patches
COORD_DIGITS  <- 5                 # decimals kept in the GeoJSON coordinates
# -----------------------------------------------------------------------------

args <- commandArgs(trailingOnly = TRUE)
if (length(args) >= 1) OUT_FILE <- args[[1]]
set.seed(SEED)

# ---- tables -----------------------------------------------------------------
eunis <- data.frame(
  code = c("S51", "S61", "T3A", "T21", "R55", "T33", "R1A", "T19", "R1D", "V11", "T14"),
  habitat = c(
    "Mediterranean maquis and arborescent matorral",
    "Western basiphilous garrigue",
    "Mediterranean lowland to submontane Pinus forest",
    "Mediterranean evergreen Quercus forest",
    "Lowland moist or wet tall-herb and fern fringe",
    "Mediterranean mountain Abies forest",
    "Semi-dry perennial calcareous grassland (meadow steppe)",
    "Temperate and submediterranean thermophilous deciduous forest",
    "Mediterranean closely grazed dry grassland",
    "Intensive unmixed crops",
    "Mediterranean and Macaronesian riparian forest"),
  area_km2    = c(103.0, 42.3, 33.1, 23.2, 12.5, 8.6, 8.5, 7.9, 6.2, 5.4, 2.1),
  share_pct   = c(37.9, 15.6, 12.2, 8.5, 4.6, 3.1, 3.1, 2.9, 2.3, 2.0, 0.8),
  species     = c(336, 146, 141, 121, 198, 103, 70, 88, 64, 41, 57),
  occurrences = c(1616, 447, 418, 346, 645, 220, 156, 201, 132, 98, 143),
  color = c("#e8735a", "#b5e061", "#3f6b35", "#7a9a3a", "#9c6b43", "#24452a",
            "#ecd96b", "#8fbf5a", "#f2b880", "#d9c7a7", "#5aa9c9"),
  stringsAsFactors = FALSE)

# EUNIS -> Annex I crosswalk used for the Annex I map (one code each, for the example)
annex1 <- data.frame(
  code = c("5330", "9540", "9340", "6430", "9520", "6210", "9240", "6220*", "92A0"),
  eunis = c("S51", "T3A", "T21", "R55", "T33", "R1A", "T19", "R1D", "T14"),
  habitat = c(
    "Thermo-Mediterranean and pre-desert scrub",
    "Mediterranean pine forests with endemic Mesogean pines",
    "Quercus ilex and Quercus rotundifolia forests",
    "Hydrophilous tall herb fringe communities of plains and of the montane to alpine levels",
    "Abies pinsapo forests",
    "Semi-natural dry grasslands and scrubland facies on calcareous substrates",
    "Quercus faginea and Quercus canariensis Iberian woods",
    "Pseudo-steppe with grasses and annuals of the Thero-Brachypodietea",
    "Salix alba and Populus alba galleries"),
  priority = c(FALSE, FALSE, FALSE, FALSE, FALSE, FALSE, FALSE, TRUE, FALSE),
  color = c("#d95f02", "#1b9e77", "#66a61e", "#a6761d", "#1f3d2b", "#e6ab02",
            "#7570b3", "#e7298a", "#3690c0"),
  stringsAsFactors = FALSE)
m <- match(annex1$eunis, eunis$code)
annex1$area_km2    <- eunis$area_km2[m]
annex1$share_pct   <- eunis$share_pct[m]
annex1$species     <- eunis$species[m]
annex1$occurrences <- eunis$occurrences[m]

species <- data.frame(
  scientific_name = c(
    "Abies pinsapo", "Quercus ilex", "Quercus suber", "Pinus halepensis", "Pinus pinaster",
    "Juniperus oxycedrus", "Pistacia lentiscus", "Rosmarinus officinalis", "Cistus albidus",
    "Chamaerops humilis", "Arbutus unedo", "Olea europaea", "Narcissus bugei",
    "Capra pyrenaica", "Sus scrofa", "Vulpes vulpes", "Genetta genetta", "Herpestes ichneumon",
    "Aquila chrysaetos", "Aquila fasciata", "Gyps fulvus", "Bubo bubo", "Sylvia undata",
    "Timon lepidus", "Salamandra salamandra", "Pleurodeles waltl", "Euphydryas aurinia",
    "Graellsia isabelae", "Lucanus cervus", "Rhinolophus ferrumequinum"),
  vernacular_name = c(
    "Spanish fir", "Holm oak", "Cork oak", "Aleppo pine", "Maritime pine",
    "Prickly juniper", "Mastic", "Rosemary", "Grey-leaved cistus",
    "Mediterranean dwarf palm", "Strawberry tree", "Wild olive", "Bujeo daffodil",
    "Iberian ibex", "Wild boar", "Red fox", "Common genet", "Egyptian mongoose",
    "Golden eagle", "Bonelli's eagle", "Griffon vulture", "Eurasian eagle-owl", "Dartford warbler",
    "Ocellated lizard", "Fire salamander", "Iberian ribbed newt", "Marsh fritillary",
    "Spanish moon moth", "Stag beetle", "Greater horseshoe bat"),
  group = c(rep("Plants", 13), rep("Mammals", 5), rep("Birds", 5), "Reptiles",
            rep("Amphibians", 2), rep("Insects", 3), "Mammals"),
  occurrences = c(1284, 2310, 655, 1975, 812, 544, 1402, 1733, 968, 701, 889, 1210, 37,
                  623, 410, 288, 142, 96, 214, 88, 530, 121, 642, 177, 203, 64, 58, 12, 41, 77),
  habitats = c(4, 14, 9, 12, 8, 13, 15, 16, 12, 10, 11, 13, 2,
               11, 17, 18, 9, 7, 10, 6, 12, 8, 9, 10, 6, 4, 5, 2, 4, 7),
  eu_annex = c("", "", "", "", "", "", "", "", "", "", "", "", "HD II, IV",
               "HD V", "", "", "HD V", "HD V", "BD I", "BD I", "BD I", "BD I", "BD I",
               "", "", "", "HD II", "HD II, V", "HD II", "HD II, IV"),
  iucn_category = c("EN", "LC", "LC", "LC", "LC", "LC", "LC", "LC", "LC", "LC", "LC", "LC", "VU",
                    "LC", "LC", "LC", "LC", "LC", "LC", "LC", "LC", "LC", "NT", "LC", "VU",
                    "NT", "LC", "NT", "NT", "LC"),
  stringsAsFactors = FALSE)

years <- 2000:2024
occ_by_year <- round(seq(600, 3600, length.out = length(years)) * runif(length(years), 0.8, 1.2))
occ_by_year <- round(occ_by_year * 49828 / sum(occ_by_year))
occ_by_year[length(occ_by_year)] <- occ_by_year[length(occ_by_year)] + (49828 - sum(occ_by_year))

# ---- synthetic geometry -------------------------------------------------------
centre <- st_transform(st_sfc(st_point(SITE_CENTRE), crs = 4326), EQUAL_AREA)
cxy <- st_coordinates(centre)[1, ]
theta <- seq(0, 2 * pi, length.out = 181)[-181]
r <- 1 + 0.22 * sin(3 * theta + 1) + 0.12 * cos(5 * theta + 0.4) + 0.05 * sin(11 * theta) +
  runif(length(theta), -0.03, 0.03)
ring <- cbind(cos(theta) * r, sin(theta) * r * 1.25)
ring <- rbind(ring, ring[1, ])
poly <- st_polygon(list(ring))
scale <- sqrt(SITE_AREA_KM2 * 1e6 / as.numeric(st_area(poly)))
site <- st_sfc(poly * scale + cxy, crs = EQUAL_AREA)

cells <- st_make_grid(site, cellsize = CELL_SIZE_M, square = FALSE)
cells <- cells[lengths(st_intersects(cells, site)) > 0]
cells <- st_intersection(cells, site)
seeds <- st_sample(site, N_PATCH_SEEDS)
seed_code <- sample(eunis$code, N_PATCH_SEEDS, replace = TRUE, prob = eunis$share_pct)
cell_code <- seed_code[st_nearest_feature(st_centroid(cells), seeds)]

dissolve <- function(codes, keep) {
  out <- lapply(keep, function(k) st_union(cells[codes == k]))
  st_sfc(do.call(c, out), crs = EQUAL_AREA)
}
present  <- eunis$code[eunis$code %in% cell_code]
eunis_sf <- st_sf(code = present, geometry = dissolve(cell_code, present))
a1_code  <- annex1$code[match(cell_code, annex1$eunis)]
a1_keep  <- annex1$code[annex1$code %in% a1_code]
annex_sf <- st_sf(code = a1_keep,
                  geometry = dissolve(ifelse(is.na(a1_code), "", a1_code), a1_keep))

to_geojson <- function(x) {
  x <- st_transform(x, 4326)
  tmp <- tempfile(fileext = ".geojson")
  st_write(x, tmp, driver = "GeoJSON", quiet = TRUE,
           layer_options = c(paste0("COORDINATE_PRECISION=", COORD_DIGITS), "RFC7946=YES"))
  g <- fromJSON(tmp, simplifyVector = FALSE)
  g$name <- NULL                       # drop the temp-file layer name
  g
}

# ---- assemble -----------------------------------------------------------------
dataset <- list(
  meta = list(
    title = "Natura2000",
    site_name = "Example Natura 2000 site",
    site_code = "EXAMPLE0001",
    provider = "Biodiversity Meets Data (BMD)",
    generated = format(Sys.Date()),
    note = paste("Example data. KPI and EUNIS figures follow the BMD Natura2000 mock-up;",
                 "the map geometry is synthetic and does not represent a real site.")),
  kpis = list(
    list(id = "habitat_types", title = "Habitat types", value = 48, unit = "",
         icon = "map", color = "#0e7aa8"),
    list(id = "species", title = "Species recorded", value = 926, unit = "",
         icon = "bug", color = "#2fb36b"),
    list(id = "occurrences", title = "GBIF occurrences", value = 49828, unit = "",
         icon = "database", color = "#0e7aa8"),
    list(id = "study_area", title = "Study area", value = SITE_AREA_KM2, unit = "km²",
         icon = "globe", color = "#2fb36b")),
  eunis = list(table = eunis, geometry = to_geojson(eunis_sf)),
  annex1 = list(table = annex1, geometry = to_geojson(annex_sf)),
  site_boundary = to_geojson(st_sf(name = "Example Natura 2000 site", geometry = site)),
  species = species,
  sampling = list(
    occurrences_by_year = data.frame(year = years, occurrences = occ_by_year),
    basis_of_record = data.frame(
      basis = c("Human observation", "Preserved specimen", "Machine observation",
                "Material sample", "Occurrence"),
      occurrences = c(41250, 4120, 2310, 1205, 943)),
    quality = data.frame(
      indicator = c("Records with coordinates", "Coordinate uncertainty ≤ 1 km",
                    "Identified to species level", "Records with event date",
                    "Records after 2010", "Contributing datasets"),
      value = c(100, 78.4, 91.2, 97.6, 71.3, 214),
      unit = c("%", "%", "%", "%", "%", "datasets"))),
  about = list(
    paragraphs = c(
      paste("This dashboard summarises biodiversity data for a Natura 2000 site: the habitat",
            "types mapped with the EUNIS 2021 classification and the Annex I habitat types of",
            "the Habitats Directive, the species recorded in each habitat, and the quality of",
            "the underlying GBIF occurrence records."),
      paste("Habitat metrics give the mapped area of each habitat type, its share of the site,",
            "and the number of species and occurrence records that fall inside it."),
      paste("All figures, tables and map layers are read from one JSON file when the page is",
            "rendered and are embedded in this HTML file, so it works offline (except for the",
            "background map tiles).")),
    sources = data.frame(
      name = c("EUNIS habitat classification 2021", "Habitats Directive Annex I",
               "GBIF occurrence data", "Natura 2000 network (EEA)"),
      url = c("https://eunis.eea.europa.eu/habitats.jsp",
              "https://eur-lex.europa.eu/eli/dir/1992/43/oj",
              "https://www.gbif.org/",
              "https://www.eea.europa.eu/en/datahub/datahubitem-view/6fc8ad2d-195d-40f4-bdec-576e7d1268e4")))
)

dir.create(dirname(OUT_FILE), showWarnings = FALSE, recursive = TRUE)
write_json(dataset, OUT_FILE, auto_unbox = TRUE, dataframe = "rows", digits = NA, pretty = FALSE)
cat("Wrote", OUT_FILE, sprintf("(%.0f kB)\n", file.size(OUT_FILE) / 1024))
