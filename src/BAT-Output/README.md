# BAT-Output: Natura2000 dashboard

Renders a BMD **Natura2000** dashboard (Quarto + R) from one JSON file into **one self-contained HTML page**.
The page has four sections: Species Lists, Habitat Type Maps (KPI boxes, EUNIS and Annex I habitat maps, and
habitat metrics tables), Sampling and Data Quality, and About. It opens on Habitat Type Maps.

Everything shown on the page (KPIs, tables, map polygons, chart data, About text) is read from the JSON
file **at render time**. The rendered HTML embeds the data, the map geometry, the charts and all
JavaScript/CSS (`embed-resources: true`), so it never loads the JSON or any other dataset when opened.
Only the background map tiles (Esri) are fetched from the web.

## Files

| File | Role |
|---|---|
| `natura2000_dashboard.qmd` | Quarto dashboard; R chunks read `params$data` (the JSON) and build the value boxes, leaflet maps, DT tables and ggplot charts |
| `render_dashboard.R` | Main script: validates the JSON, runs `quarto render`, writes `summary.json` |
| `make_example_data.R` | Writes the example `data/natura2000_dashboard.json` |
| `data/natura2000_dashboard.json` | Example input data |
| `assets/` | Theme (`theme.scss`), BMD logo (navbar left), LifeWatch ERIC logo (`LogoLW_ERIC_outline.svg`, navbar right, added by `partner_logo.html`), script that opens the Habitat Type Maps page first |
| `Dockerfile` | `rocker/geospatial:4.5.1` (R, Quarto 1.7, sf, leaflet, ggplot2) + DT |
| `output/` | Rendered `natura2000_dashboard.html` and `summary.json` |

**Example data.** The KPI values and EUNIS table follow the BMD Natura2000 mock-up. The map polygons are
**synthetic**: Voronoi-style habitat patches inside a made-up site outline, not a real Natura 2000 site.
Replace the JSON with real BAT outputs to show a real site.

## Usage

Docker (no local R or Quarto needed):

```bash
cd src/BAT-Output
docker build -t bmd-bat-output:1.0.0 .
docker run --rm --network none -v "$PWD/output:/out" bmd-bat-output:1.0.0
# your own data:
docker run --rm --network none -v "$PWD/output:/out" -v "$PWD/mydata:/data" \
  bmd-bat-output:1.0.0 --data=/data/site.json --output=/out/site.html
```

Locally (needs R with jsonlite, sf, leaflet, DT, ggplot2, htmltools, and the Quarto CLI ≥ 1.4):

```bash
Rscript render_dashboard.R --data=data/natura2000_dashboard.json --output=output/natura2000_dashboard.html
```

Arguments override the environment variables `DASHBOARD_DATA` and `DASHBOARD_OUTPUT`, which override the
defaults. `QUARTO_PATH` points to a Quarto binary that is not on `PATH`.
Exit codes: `0` ok, `1` usage error, `2` invalid input JSON, `3` Quarto render failed.

## JSON schema

| Key | Content |
|---|---|
| `meta` | `title`, `site_name`, `site_code`, `provider`, `generated`, `note` |
| `kpis` | 4 objects in display order: `id`, `title`, `value`, `unit`, `icon` ([Bootstrap icon](https://icons.getbootstrap.com/) name), `color` (CSS colour) |
| `eunis.table` | rows: `code`, `habitat`, `area_km2`, `share_pct`, `species`, `occurrences`, `color` |
| `eunis.geometry` | GeoJSON FeatureCollection (WGS84), property `code` matching `eunis.table.code` |
| `annex1.table` | as `eunis.table`, plus `eunis` (crosswalk code) and `priority` (boolean) |
| `annex1.geometry` | GeoJSON FeatureCollection, property `code` matching `annex1.table.code` |
| `site_boundary` | GeoJSON FeatureCollection with the site outline |
| `species` | rows: `scientific_name`, `vernacular_name`, `group`, `occurrences`, `habitats`, `eu_annex`, `iucn_category` |
| `sampling` | `occurrences_by_year` (`year`, `occurrences`), `basis_of_record` (`basis`, `occurrences`), `quality` (`indicator`, `value`, `unit`) |
| `about` | `paragraphs` (array of strings), `sources` (rows: `name`, `url`) |

`render_dashboard.R` checks the top-level keys, the habitat table columns and the GeoJSON type before rendering.
