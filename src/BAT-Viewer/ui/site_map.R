# site_map.R - map helpers shared by the BAT-Viewer UI pages (R leaflet).
#
# The display behaviour follows docs/DOCS-marine_natura2000_extents_summary.html (PLAN.md 8.2), rebuilt with
# R leaflet where it has an equivalent and a small htmlwidgets::onRender() script for the rest:
#   * two-level display by zoom: clustered points below DETAIL_ZOOM, single points / outlines from DETAIL_ZOOM
#     (markerClusterOptions(disableClusteringAtZoom = DETAIL_ZOOM), groupOptions(zoomLevels = ...));
#   * map panes for the drawing order (boundary < habitats < Annex I < records < IAS/NIS on top);
#   * highlight of the selected polygon (highlightOptions), escaped popups (htmlEscape);
#   * point radius scaled with the zoom, zoom indicator, initial view from the URL (?lat=&lon=&zoom=),
#     OSM tile fallback and external links in a new tab (onRender, from the HTML file's script).

suppressPackageStartupMessages({
  library(leaflet)
  library(htmltools)
  library(htmlwidgets)
  library(sf)
  library(jsonlite)
})

# ---- settings ---------------------------------------------------------------------------------------------------------
DETAIL_ZOOM   <- 8            # clusters dissolve and outlines appear from this zoom (HTML file: detailZoom = 8)
CLUSTER_RADIUS <- 45          # maxClusterRadius of the HTML file
MAX_ZOOM      <- 18
PANES <- c(boundary = 350, habitats = 400, annex = 420, records = 450, alerts = 460)
CATEGORY_COLOURS <- c("IAS (Union list)" = "#d62728", "Non-indigenous" = "#eda100",
                      "Protected / listed" = "#6250d6", "Other" = "#2a78d6")
SELECTED_STYLE <- highlightOptions(weight = 4, color = "#ffd43b", fillOpacity = 0.65, bringToFront = TRUE)
EMODNET_WMS   <- "https://ows.emodnet-bathymetry.eu/wms"
EMODNET_LAYER <- "emodnet:mean_atlas_land"
# -----------------------------------------------------------------------------------------------------------------------

as_sf <- function(geojson) {
  if (is.null(geojson) || length(geojson$features) == 0) return(NULL)
  st_read(toJSON(geojson, auto_unbox = TRUE, digits = NA, null = "null"), quiet = TRUE)
}

esc <- function(x) htmlEscape(ifelse(is.na(x), "", as.character(x)))

# JavaScript added with onRender: ported from the inline script of docs/DOCS-marine_natura2000_extents_summary.html
MAP_JS <- "
function(el, x, data) {
  var map = this;
  // initial view from the URL (?lat=..&lon=..&zoom=..), as in the HTML file
  var q = new URLSearchParams(window.location.search);
  if (['lat','lon','zoom'].every(function(k){ return q.has(k); })) {
    var la = Number(q.get('lat')), lo = Number(q.get('lon')), z = Number(q.get('zoom'));
    if (isFinite(la) && isFinite(lo) && isFinite(z)) map.setView([la, lo], z);
  }
  // zoom indicator
  var Z = L.Control.extend({ options: { position: 'bottomright' },
    onAdd: function() { var d = L.DomUtil.create('div', 'zoom-level'); d.id = el.id + '-zoom'; return d; } });
  map.addControl(new Z());
  // point radius scaled with the zoom (sitePointRadius() of the HTML file)
  function radius() { return Math.min(10, Math.max(3, 3 + (map.getZoom() - 4) * 0.75)); }
  function resize() {
    var zl = document.getElementById(el.id + '-zoom');
    if (zl) zl.textContent = 'Map zoom z' + map.getZoom();
    map.eachLayer(function(l) {
      if (l.setRadius && l.options && l.options.scaleWithZoom) l.setRadius(radius());
    });
  }
  map.on('zoomend', resize); map.whenReady(resize);
  // OSM tile fallback (tile.openstreetmap.de -> tile.openstreetmap.fr)
  map.eachLayer(function(l) {
    if (l.on && l._url && l._url.indexOf('openstreetmap.de') >= 0) {
      l.on('tileerror', function(ev) {
        var t = ev.tile;
        if (t && t.dataset.fallbackTried !== 'true') {
          t.dataset.fallbackTried = 'true';
          t.src = t.src.replace('tile.openstreetmap.de', 'a.tile.openstreetmap.fr/osmfr');
        }
      });
    }
  });
  // links in popups / attribution open in a new tab, so the map view is kept
  el.addEventListener('click', function(e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.getAttribute('href').charAt(0) === '#') return;
    a.target = '_blank'; a.rel = 'noopener noreferrer';
  }, true);
}"

base_map <- function() {
  m <- leaflet(options = leafletOptions(zoomSnap = 0.5, maxZoom = MAX_ZOOM, preferCanvas = FALSE))
  for (p in names(PANES)) m <- addMapPane(m, p, zIndex = PANES[[p]])
  m |>
    # Esri ocean tiles end at about zoom 10 offshore ("Map data not yet available"): scale them up beyond that
    addProviderTiles("Esri.OceanBasemap", group = "Ocean basemap (Esri)",
                     options = providerTileOptions(maxNativeZoom = 10, maxZoom = MAX_ZOOM)) |>
    addTiles("https://tile.openstreetmap.de/{z}/{x}/{y}.png", group = "OpenStreetMap",
             options = tileOptions(maxZoom = MAX_ZOOM),
             attribution = "&copy; OpenStreetMap contributors") |>
    addProviderTiles("Esri.WorldImagery", group = "Satellite (Esri)") |>
    addWMSTiles(EMODNET_WMS, layers = EMODNET_LAYER, group = "EMODnet Bathymetry",
                options = WMSTileOptions(format = "image/png", transparent = FALSE),
                attribution = "EMODnet Bathymetry") |>
    addScaleBar(position = "bottomleft", options = scaleBarOptions(imperial = FALSE))
}

base_groups <- c("Ocean basemap (Esri)", "OpenStreetMap", "Satellite (Esri)", "EMODnet Bathymetry")

# Map <-> table link: see assets/table_map_link.html (loaded by both pages with include-after-body).


finish_map <- function(m, overlays, hide = character()) {
  m <- addLayersControl(m, baseGroups = base_groups, overlayGroups = overlays,
                        options = layersControlOptions(collapsed = TRUE))
  if (length(hide)) m <- hideGroup(m, hide)
  onRender(m, MAP_JS)
}

# Site map of the dashboard: EUSeaMap habitats, Annex I candidates, records (clustered below DETAIL_ZOOM), boundary.
site_map <- function(d, raw, show = c("habitats", "annex", "records")) {
  m <- base_map()
  overlays <- character()
  hab <- as_sf(raw$layers$habitats)
  if ("habitats" %in% show && !is.null(hab)) {
    pop <- sprintf("<b>%s</b> %s<br>%s km&sup2; (%s %% of the site)<br>%s, %s",
                   esc(hab$code), esc(hab$habitat), format(round(hab$area_km2, 2), big.mark = ","),
                   round(hab$share_pct, 1), esc(hab$biozone), esc(hab$substrate))
    # layerId = EUNIS code: a click on a table row with that code zooms the map to it (TABLE_LINK_JS)
    m <- addPolygons(m, data = hab, group = "EUSeaMap EUNIS habitats", layerId = ~code, fillColor = ~color,
                     fillOpacity = 0.78,
                     color = "#ffffff", weight = 0.4, popup = pop, label = ~paste(code, habitat),
                     highlightOptions = SELECTED_STYLE, options = pathOptions(pane = "habitats"))
    overlays <- c(overlays, "EUSeaMap EUNIS habitats")
  }
  if ("annex" %in% show && !is.null(hab) && length(d$annex1$by_class)) {
    a1 <- d$annex1$by_class
    a1 <- a1[a1$match != "unresolved", , drop = FALSE]
    if (nrow(a1)) {
      ah <- merge(hab, a1[, c("eunis", "match", "annex1_candidates")], by.x = "code", by.y = "eunis")
      col <- ifelse(ah$match == "single candidate", "#1b7837", "#b35806")
      pop <- sprintf("<b>%s</b> %s<br>Annex I: <b>%s</b> (%s)", esc(ah$code), esc(ah$habitat),
                     esc(ah$annex1_candidates), esc(ah$match))
      m <- addPolygons(m, data = ah, group = "Annex I candidates", layerId = paste0("annex:", ah$code), fill = TRUE,
                       fillColor = col,
                       fillOpacity = 0.25, color = col, weight = 2,
                       dashArray = ifelse(ah$match == "single candidate", NA, "6 4"), popup = pop,
                       highlightOptions = SELECTED_STYLE, options = pathOptions(pane = "annex"))
      overlays <- c(overlays, "Annex I candidates")
    }
  }
  am <- as_sf(raw$layers$annex1_maps)
  if ("annex1maps" %in% show && !is.null(am)) {
    pal <- colorFactor("Set1", domain = am$code)
    pop <- sprintf("<b>Annex I %s</b> (EMODnet map)<br>confidence: %s<br>maps: %s", esc(am$code), esc(am$confidence),
                   esc(am$maps))
    m <- addPolygons(m, data = am, group = "Annex I maps (EMODnet)", layerId = paste0("map:", seq_len(nrow(am))),
                     fillColor = ~pal(code), fillOpacity = 0.45, color = ~pal(code), weight = 1, popup = pop,
                     label = ~paste("Annex I", code), highlightOptions = SELECTED_STYLE,
                     options = pathOptions(pane = "annex"))
    overlays <- c(overlays, "Annex I maps (EMODnet)")
  }
  sv <- as_sf(raw$layers$habitats_survey)
  if ("survey" %in% show && !is.null(sv)) {
    pop <- sprintf("<b>%s</b> (survey map)<br>confidence score: %s<br>maps: %s", esc(sv$code), esc(sv$confidence),
                   esc(sv$maps))
    m <- addPolygons(m, data = sv, group = "Survey habitat maps", fill = FALSE, color = "#000000", weight = 1.5,
                     dashArray = "4 3", popup = pop, label = ~code, options = pathOptions(pane = "annex"))
    overlays <- c(overlays, "Survey habitat maps")
  }
  occ <- as_sf(raw$layers$occurrences)
  if ("records" %in% show && !is.null(occ)) {
    occ$colour <- unname(CATEGORY_COLOURS[occ$category])
    pop <- sprintf("<i>%s</i><br>%s · %s record(s), %s<br>%s", esc(occ$species), esc(occ$category), occ$n,
                   esc(occ$years), esc(occ$source))
    alert <- occ$category %in% c("IAS (Union list)", "Non-indigenous")
    if (any(!alert)) {
      o <- occ[!alert, ]
      m <- addCircleMarkers(m, data = o, group = "Occurrence records", radius = 4, stroke = TRUE, color = "#fff",
                            weight = 1, fillColor = o$colour, fillOpacity = 0.9, popup = pop[!alert],
                            clusterOptions = markerClusterOptions(
                              disableClusteringAtZoom = DETAIL_ZOOM, maxClusterRadius = CLUSTER_RADIUS,
                              showCoverageOnHover = FALSE, spiderfyOnMaxZoom = TRUE, chunkedLoading = TRUE),
                            options = pathOptions(pane = "records", scaleWithZoom = TRUE))
      overlays <- c(overlays, "Occurrence records")
    }
    if (any(alert)) {
      a <- occ[alert, ]
      m <- addCircleMarkers(m, data = a, group = "Invasive & non-indigenous", radius = 5, stroke = TRUE,
                            color = "#222", weight = 1, fillColor = a$colour, fillOpacity = 0.95,
                            popup = pop[alert], options = pathOptions(pane = "alerts", scaleWithZoom = TRUE))
      overlays <- c(overlays, "Invasive & non-indigenous")
    }
    m <- addLegend(m, "bottomright", colors = unname(CATEGORY_COLOURS), labels = names(CATEGORY_COLOURS),
                   title = "Records", opacity = 0.9)
  }
  b <- as_sf(raw$site_boundary)
  if (!is.null(b)) {
    m <- addPolylines(m, data = st_cast(b, "MULTILINESTRING"), color = "#222", weight = 1.6, group = "Site boundary",
                      options = pathOptions(pane = "boundary", interactive = FALSE))
    overlays <- c(overlays, "Site boundary")
    bb <- st_bbox(b)
    m <- fitBounds(m, bb[["xmin"]], bb[["ymin"]], bb[["xmax"]], bb[["ymax"]])
  }
  finish_map(m, overlays, hide = intersect(c("Annex I candidates", "Survey habitat maps"), overlays))
}

# Site picker map: clustered site points; outlines from DETAIL_ZOOM (groupOptions zoomLevels), as in the HTML file.
picker_map <- function(sites, outlines, rendered) {
  m <- base_map()
  has <- sites$site_code %in% rendered
  pop <- sprintf("<b>%s</b><br>%s · %s<br>%s km&sup2;<br>%s", esc(sites$site_name), esc(sites$site_code),
                 esc(sites$msfd_region), format(round(as.numeric(sites$area_km2), 1), big.mark = ","),
                 ifelse(has, sprintf("<a href='%s_dashboard.html'>Open dashboard</a>", esc(sites$site_code)),
                        sprintf("Run: <code>--site %s</code>", esc(sites$site_code))))
  m <- addCircleMarkers(m, lng = as.numeric(sites$lon), lat = as.numeric(sites$lat), group = "Natura 2000 sites",
                        radius = 5, color = "#fff", weight = 1, fillOpacity = 0.95,
                        fillColor = ifelse(has, "#2fb36b", "#c46a27"), popup = pop,
                        label = paste(sites$site_code, sites$site_name),
                        clusterOptions = markerClusterOptions(
                          disableClusteringAtZoom = DETAIL_ZOOM, maxClusterRadius = CLUSTER_RADIUS,
                          showCoverageOnHover = FALSE, spiderfyOnMaxZoom = TRUE, chunkedLoading = TRUE),
                        options = pathOptions(pane = "records", scaleWithZoom = TRUE))
  if (!is.null(outlines)) {
    outlines$has <- outlines$site_code %in% rendered
    m <- addPolygons(m, data = outlines, group = "Site outlines", layerId = ~site_code, color = ifelse(outlines$has, "#2fb36b", "#4c78a8"),
                     weight = 1.2, fillOpacity = 0.15, label = ~paste(site_code, site_name),
                     highlightOptions = SELECTED_STYLE, options = pathOptions(pane = "habitats")) |>
      groupOptions("Site outlines", zoomLevels = DETAIL_ZOOM:MAX_ZOOM)
  }
  m <- addLegend(m, "bottomright", colors = c("#2fb36b", "#c46a27"),
                 labels = c("Dashboard available", "Not yet run"), opacity = 0.9)
  m <- setView(m, lng = 10, lat = 52, zoom = 4)
  finish_map(m, c("Natura 2000 sites", "Site outlines"))
}
