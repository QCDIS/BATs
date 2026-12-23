"""Render the report into one self-contained page, RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude.html, with a left
table of contents, a six-mode language switch (English, Dutch, Simplified Chinese, or any two of them), rendered
equations (KaTeX), highlighted example code with copy buttons, and an OpenLayers map viewer of live datasets for
EBVs, ECVs and EOVs (OBIS and GBIF coverage, EMODnet habitats and benthos, NASA GIBS satellite ECVs, Natura 2000,
JRC Global Surface Water) plus the main essential-variable data portals.

Inputs (this folder):
    RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude.md      English report (authoritative)
    RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude.nl.md   Dutch translation
    RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude.zh.md   Simplified Chinese translation
    i18n/ui.{en,nl,zh}.json                               page, map, layer and portal strings

The translations must follow the English file line for line (same headings, paragraphs, list items, table cells,
equations and code): the script pairs them block by block and stops with an error naming the first block that no
longer corresponds. A missing translation falls back to English with a warning. check_translations.py checks the
line structure before building.

Display equations are lines of the form $$ ... $$; they and fenced code blocks are shown once (not per language).
Adapted from docs/Research/RESEARCH-Marine_Mammel_EBV-Claude/build_html.py (left unchanged).

Usage (needs markdown and beautifulsoup4):
    python docs/Research/RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude/build_html.py
"""
import html
import json
import re
import sys
from pathlib import Path

import markdown
from bs4 import BeautifulSoup, Tag

HERE = Path(__file__).resolve().parent
BASE = "RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude"
DST = HERE / f"{BASE}.html"
OL_VERSION = "10.6.1"
KATEX_VERSION = "0.16.22"
HLJS_VERSION = "11.11.1"
LANGS = ["en", "nl", "zh"]
HTML_LANG = {"en": "en", "nl": "nl", "zh": "zh-Hans"}
# Language modes offered in the switch: value -> label. Labels use each language's own name.
MODES = [
    ("en", "English"), ("nl", "Nederlands"), ("zh", "简体中文"),
    ("en nl", "English + Nederlands"), ("en zh", "English + 简体中文"), ("nl zh", "Nederlands + 简体中文"),
]
# The map section is inserted just before the first h2 whose id starts with this prefix.
MAP_BEFORE = "datasets"
LS_KEY = "ev-research-lang"
MATH_LINE = re.compile(r"^\$\$(.+)\$\$[ \t]*$", re.M)


# ---------------------------------------------------------------- strings
def load_ui():
    ui = {}
    en = json.loads((HERE / "i18n" / "ui.en.json").read_text(encoding="utf-8"))
    for lang in LANGS:
        p = HERE / "i18n" / f"ui.{lang}.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            missing = [k for k in en if k not in d]
            if missing:
                print(f"warning: ui.{lang}.json lacks {len(missing)} keys, e.g. {missing[:3]}; using English for them")
            ui[lang] = {**en, **d}
        else:
            print(f"warning: {p.name} not found; using English for {lang}")
            ui[lang] = dict(en)
    return ui


UI = load_ui()
# Species in the map pickers: scientific name, GBIF key, whether OBIS holds records, common names
SPECIES = json.loads((HERE / "i18n" / "species.json").read_text(encoding="utf-8"))
SPECIES_GROUPS = list(dict.fromkeys(s["group"] for s in SPECIES))
for _s in SPECIES:
    for _l in LANGS:
        UI[_l]["sp." + _s["sci"]] = _s["sci"] if _s["sci"] in _s[_l] else f'{_s[_l][:1].upper() + _s[_l][1:]} ({_s["sci"]})'
TOC_KEYS = sorted((k[4:] for k in UI["en"] if k.startswith("toc.") and k not in ("toc.title", "toc.map")),
                  key=len, reverse=True)


def fmt(s, **kw):
    for k, v in kw.items():
        s = s.replace("{" + k + "}", v)
    return s


def T(key, tag="span", **kw):
    """All three languages of a UI string; CSS shows the selected ones."""
    return "".join(f'<{tag} data-l="{l}" lang="{HTML_LANG[l]}">{fmt(UI[l][key], **kw)}</{tag}>' for l in LANGS)


# ---------------------------------------------------------------- report
def slug(text):
    s = re.sub(r"<[^>]+>", "", text).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60]


def md_blocks(path):
    """Markdown -> (title, top-level tags, equations). Equations are replaced by MATHBLOCKn placeholders first so
    that Markdown does not touch their underscores, asterisks and backslashes."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"#\s+(.+)\n", text)
    title = m.group(1).strip()
    maths = []

    def keep(mm):
        maths.append(mm.group(1).strip())
        return f"MATHBLOCK{len(maths) - 1}"
    body_md = MATH_LINE.sub(keep, text[m.end():])
    body = markdown.markdown(body_md, extensions=["tables", "sane_lists", "fenced_code"])
    body = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)
    soup = BeautifulSoup(body, "html.parser")
    return title, [c for c in soup.children if isinstance(c, Tag)], maths


def inner(tag):
    return "".join(str(c) for c in tag.children)


def spans(parts, tag="span"):
    return "".join(f'<{tag} data-l="{l}" lang="{HTML_LANG[l]}">{parts[l]}</{tag}>' for l in LANGS)


def describe(tag):
    return f"<{tag.name}> {tag.get_text(' ', strip=True)[:80]!r}"


def render_code(pre):
    code = pre.find("code")
    cls = " ".join(code.get("class", [])) if code else ""
    lang = cls.replace("language-", "") if cls.startswith("language-") else ""
    label = {"python": "Python", "r": "R"}.get(lang, lang)
    return (f'<div class="code-wrap"><div class="code-bar"><span class="code-lang">{html.escape(label)}</span>'
            f'<button class="copy" type="button">{T("code.copy")}</button></div>{pre}</div>')


def pair_blocks(blocks, maths, map_html):
    """blocks: {lang: [Tag, ...]} -> merged HTML and table of contents."""
    out, toc, used = [], [], set()
    map_done = False
    n = len(blocks["en"])
    for l in LANGS:
        if len(blocks[l]) != n:
            for i in range(min(n, len(blocks[l]))):
                if blocks[l][i].name != blocks["en"][i].name:
                    sys.exit(f"{l}: {len(blocks[l])} top-level blocks, English has {n}; first mismatch at block {i}: "
                             f"English {describe(blocks['en'][i])} vs {l} {describe(blocks[l][i])}")
            sys.exit(f"{l}: {len(blocks[l])} top-level blocks, English has {n}")
    for i in range(n):
        b = {l: blocks[l][i] for l in LANGS}
        name = b["en"].name
        for l in LANGS:
            if b[l].name != name:
                sys.exit(f"block {i}: English {describe(b['en'])} but {l} {describe(b[l])}")
        mm = re.fullmatch(r"MATHBLOCK(\d+)", b["en"].get_text(strip=True)) if name == "p" else None
        if mm:  # display equation: shown once, identical in every language
            tex = maths["en"][int(mm.group(1))]
            out.append(f'<div class="math-block">\\[{html.escape(tex, quote=False)}\\]</div>')
        elif name == "pre":  # code: shown once
            out.append(render_code(b["en"]))
        elif name in ("h2", "h3", "h4"):
            sid = slug(inner(b["en"]))
            while sid in used:
                sid += "-x"
            used.add(sid)
            if name == "h2":
                if not map_done and sid.startswith(MAP_BEFORE):
                    out.append(map_html)
                    toc.append(("map-viewer", T("toc.map")))
                    map_done = True
                key = next((k for k in TOC_KEYS if sid.startswith(k)), None)
                toc.append((sid, T("toc." + key) if key else spans({l: inner(b[l]) for l in LANGS})))
            out.append(f'<{name} id="{sid}">{spans({l: inner(b[l]) for l in LANGS})}</{name}>')
        elif name in ("ul", "ol"):
            items = {l: b[l].find_all("li", recursive=False) for l in LANGS}
            for l in LANGS:
                if len(items[l]) != len(items["en"]):
                    sys.exit(f"block {i} ({describe(b['en'])}): {l} has {len(items[l])} list items, English {len(items['en'])}")
            lis = "".join(f"<li>{spans({l: inner(items[l][j]) for l in LANGS}, 'div')}</li>" for j in range(len(items["en"])))
            start = f' start="{b["en"]["start"]}"' if b["en"].get("start") else ""
            out.append(f"<{name}{start}>{lis}</{name}>")
        elif name == "table":
            cells = {l: b[l].find_all(["th", "td"]) for l in LANGS}
            for l in LANGS:
                if len(cells[l]) != len(cells["en"]):
                    sys.exit(f"block {i} (table): {l} has {len(cells[l])} cells, English {len(cells['en'])}")
            for j, c in enumerate(cells["en"]):
                content = spans({l: inner(cells[l][j]) for l in LANGS}, "div")
                c.clear()
                c.append(BeautifulSoup(content, "html.parser"))
            out.append(f'<div class="table-wrap">{b["en"]}</div>')
        elif name == "hr":
            out.append("<hr>")
        else:  # p, blockquote and anything else
            out.append(f"<{name}>{spans({l: inner(b[l]) for l in LANGS})}</{name}>")
    if not map_done:
        out.append(map_html)
        toc.append(("map-viewer", T("toc.map")))
    body = "\n".join(out)
    # Raw URLs in table cells (Markdown does not autolink them) become links.
    body = re.sub(r'(<td><div[^>]*>)(https?://[^\s<]+)(</div>)',
                  lambda m: f'{m.group(1)}<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(2)}</a>{m.group(3)}', body)
    body = re.sub(r'(?<![="\'>/])(https?://[^\s<"\')]+)(?=[\s<])',
                  lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">{m.group(1)}</a>', body)
    return body, toc


def render_report(map_html):
    titles, blocks, maths = {}, {}, {}
    for l in LANGS:
        p = HERE / (f"{BASE}.md" if l == "en" else f"{BASE}.{l}.md")
        if not p.exists():
            print(f"warning: {p.name} not found; using English for {l}")
            p = HERE / f"{BASE}.md"
        titles[l], blocks[l], maths[l] = md_blocks(p)
    for l in LANGS:
        if maths[l] != maths["en"]:
            bad = next(i for i, (a, b) in enumerate(zip(maths["en"], maths[l])) if a != b) if len(maths[l]) == len(maths["en"]) else "count"
            sys.exit(f"{l}: equations differ from English (equation {bad})")
    body, toc = pair_blocks(blocks, maths, map_html)
    return titles, body, toc


# ---------------------------------------------------------------- map: datasets, portals
EMOD = "https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms"
VLIZ = "https://geo.vliz.be/geoserver/wms"
EEA_N2K = "https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer"
GIBS = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/{layer}/default/{time}/{tms}/{z}/{y}/{x}.png"
GBIF_TILE = "https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@1x.png?srs=EPSG:3857&style=purpleYellow.poly&bin=hex&hexPerTile=48"
GSW = "https://storage.googleapis.com/global-surface-water/tiles2021/occurrence/{z}/{x}/{y}.png"


def caps(url):
    return f"{url}?service=WMS&request=GetCapabilities&version=1.3.0"


def gibs(layer, tms, time="default"):
    return GIBS.replace("{layer}", layer).replace("{tms}", tms).replace("{time}", time)


# Every dataset layer of the map viewer. Titles, notes, dataset, provider, licence and coverage are in
# i18n/ui.*.json under layer.<id>.*; licences are as stated by the providers, check before reuse.
# kind: wms | xyz | obis | gbif. fw: the framework the layer illustrates (ebv | ecv | eov | cross).
LAYERS = [
    dict(id="obis", group="species", fw="eov", kind="obis", opacity=0.7,
         endpoint="https://api.obis.org/v3/occurrence/grid/{precision}?scientificname=…&startdate=…",
         links=[("link.obis_docs", "https://api.obis.org/"),
                ("link.example", "https://api.obis.org/v3/occurrence/grid/2?scientificname=Mammalia")]),
    dict(id="gbif", group="species", fw="ebv", kind="gbif", opacity=0.75, url=GBIF_TILE, maxZoom=14,
         endpoint=GBIF_TILE + "&taxonKey=…",
         links=[("link.gbif_maps", "https://techdocs.gbif.org/en/openapi/v2/maps")]),
    dict(id="benthos", group="species", fw="ebv", kind="wms", url=VLIZ, layer="Emodnetbio:benthos_europe", opacity=0.85,
         endpoint=VLIZ, links=[("link.getcaps", caps(VLIZ)), ("link.emodnet_bio", "https://emodnet.ec.europa.eu/en/biology")]),
    dict(id="seagrass_poly", group="habitat", fw="eov", kind="wms", url=EMOD, layer="seagrass_eov_poly_2025", opacity=0.9,
         endpoint=EMOD, links=[("link.getcaps", caps(EMOD)),
                               ("link.metadata", "https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5")]),
    dict(id="seagrass_pts", group="habitat", fw="eov", kind="wms", url=EMOD, layer="seagrass_eov_points_2025", opacity=0.9,
         endpoint=EMOD, links=[("link.getcaps", caps(EMOD))]),
    dict(id="euseamap", group="habitat", fw="ebv", kind="wms", url=EMOD, layer="eusm2025_eunis2019_full", opacity=0.6,
         endpoint=EMOD, links=[("link.getcaps", caps(EMOD)), ("link.databox", "https://emodnet.ec.europa.eu/en/seabed-habitats-databox")]),
    dict(id="sst", group="ecv_ocean", fw="ecv", kind="xyz", url=gibs("GHRSST_L4_MUR_Sea_Surface_Temperature", "GoogleMapsCompatible_Level7"),
         maxZoom=7, opacity=0.8, legend="https://gibs.earthdata.nasa.gov/legends/GHRSST_Sea_Surface_Temperature_H.png",
         endpoint=gibs("GHRSST_L4_MUR_Sea_Surface_Temperature", "GoogleMapsCompatible_Level7"),
         links=[("link.dataset", "https://doi.org/10.5067/GHGMR-4FJ04"), ("link.gibs", "https://nasa-gibs.github.io/gibs-api-docs/")]),
    dict(id="chl", group="ecv_ocean", fw="ecv", kind="xyz", url=gibs("OCI_PACE_Chlorophyll_a", "GoogleMapsCompatible_Level7"),
         maxZoom=7, opacity=0.85, legend="https://gibs.earthdata.nasa.gov/legends/MODIS_Chlorophyll_H.png",
         endpoint=gibs("OCI_PACE_Chlorophyll_a", "GoogleMapsCompatible_Level7"),
         links=[("link.gibs", "https://nasa-gibs.github.io/gibs-api-docs/"), ("link.pace", "https://pace.gsfc.nasa.gov/")]),
    dict(id="ice", group="ecv_ocean", fw="ecv", kind="xyz", url=gibs("AMSRU2_Sea_Ice_Concentration_12km", "GoogleMapsCompatible_Level6", "2025-03-01"),
         maxZoom=6, opacity=0.85, legend="https://gibs.earthdata.nasa.gov/legends/AMSR_Sea_Ice_Concentration_H.png",
         endpoint=gibs("AMSRU2_Sea_Ice_Concentration_12km", "GoogleMapsCompatible_Level6", "2025-03-01"),
         links=[("link.gibs", "https://nasa-gibs.github.io/gibs-api-docs/")]),
    dict(id="landcover", group="ecv_land", fw="ecv", kind="xyz", url=gibs("MODIS_Combined_L3_IGBP_Land_Cover_Type_Annual", "GoogleMapsCompatible_Level8"),
         maxZoom=8, opacity=0.75, legend="https://gibs.earthdata.nasa.gov/legends/MODIS_IGBP_Land_Cover_Type_H.png",
         endpoint=gibs("MODIS_Combined_L3_IGBP_Land_Cover_Type_Annual", "GoogleMapsCompatible_Level8"),
         links=[("link.gibs", "https://nasa-gibs.github.io/gibs-api-docs/")]),
    dict(id="lai", group="ecv_land", fw="ecv", kind="xyz", url=gibs("MODIS_Combined_L4_LAI_8Day", "GoogleMapsCompatible_Level8"),
         maxZoom=8, opacity=0.8, legend="https://gibs.earthdata.nasa.gov/legends/MODIS_Leaf_Area_Index_H.png",
         endpoint=gibs("MODIS_Combined_L4_LAI_8Day", "GoogleMapsCompatible_Level8"),
         links=[("link.gibs", "https://nasa-gibs.github.io/gibs-api-docs/")]),
    dict(id="ndvi", group="ecv_land", fw="ebv", kind="xyz", url=gibs("MODIS_Terra_L3_NDVI_16Day", "GoogleMapsCompatible_Level9"),
         maxZoom=9, opacity=0.8, legend="https://gibs.earthdata.nasa.gov/legends/MODIS_L3_NDVI_H.png",
         endpoint=gibs("MODIS_Terra_L3_NDVI_16Day", "GoogleMapsCompatible_Level9"),
         links=[("link.gibs", "https://nasa-gibs.github.io/gibs-api-docs/")]),
    dict(id="n2k", group="connect", fw="ebv", kind="wms", url=EEA_N2K, layer="0", opacity=0.6,
         endpoint=EEA_N2K, links=[("link.getcaps", caps(EEA_N2K)), ("link.n2k_viewer", "https://natura2000.eea.europa.eu/")]),
    dict(id="gsw", group="connect", fw="ebv", kind="xyz", url=GSW, maxZoom=13, opacity=0.85,
         endpoint=GSW, links=[("link.gsw_explorer", "https://global-surface-water.appspot.com/"),
                              ("link.paper", "https://doi.org/10.1038/nature20584")]),
]
GROUP_ORDER = ["species", "habitat", "ecv_ocean", "ecv_land", "connect"]
PRESETS = {
    "abundance": dict(on=["obis", "gbif"], taxon="Mammalia", gbif="212", palette="rec", center=[0, 25], zoom=1.6),
    "species": dict(on=["obis", "gbif"], taxon="Phocoena phocoena", gbif="5219173", palette="rec", center=[8, 54], zoom=3.4),
    "gaps": dict(on=["obis"], taxon="Mammalia", palette="gap", center=[0, 25], zoom=1.6),
    "habitats": dict(on=["seagrass_poly", "seagrass_pts", "euseamap"], center=[5, 48], zoom=3.8),
    "benthos": dict(on=["benthos", "euseamap"], center=[6, 56], zoom=4.3),
    "ecv_ocean": dict(on=["sst", "ice"], center=[0, 30], zoom=1.6),
    "ecv_land": dict(on=["landcover"], center=[10, 30], zoom=1.8),
    "connect": dict(on=["n2k", "gsw"], center=[10, 50], zoom=4),
    "portals": dict(on=[], portals=True, center=[-10, 45], zoom=2.4),
}
# Host locations are approximate (city of the hosting institution or secretariat), for orientation only.
PORTALS = [
    # id, framework (ebv | ecv | eov | cross), lon, lat, url
    ("geobon", "ebv", -73.58, 45.50, "https://geobon.org/"),
    ("ebvportal", "ebv", 12.40, 51.32, "https://portal.geobon.org/"),
    ("europabon", "ebv", 11.97, 51.48, "https://europabon.org/"),
    ("gbif", "ebv", 12.56, 55.70, "https://www.gbif.org/"),
    ("mol", "ebv", -72.92, 41.31, "https://mol.org/"),
    ("lpi", "ebv", -0.155, 51.535, "https://www.livingplanetindex.org/"),
    ("biotime", "ebv", -2.79, 56.34, "https://biotime.st-andrews.ac.uk/"),
    ("pecbms", "ebv", 14.42, 50.08, "https://pecbms.info/"),
    ("ebms", "ebv", -1.11, 51.60, "https://butterfly-monitoring.net/"),
    ("dopa", "ebv", 8.63, 45.81, "https://dopa.jrc.ec.europa.eu/"),
    ("eea", "ebv", 12.59, 55.68, "https://www.eea.europa.eu/"),
    ("gcos", "ecv", 6.135, 46.22, "https://gcos.wmo.int/"),
    ("ecvinv", "ecv", 8.63, 49.86, "https://climatemonitoring.info/"),
    ("cds", "ecv", -0.95, 51.42, "https://cds.climate.copernicus.eu/"),
    ("cci", "ecv", -1.31, 51.57, "https://climate.esa.int/"),
    ("clms", "ecv", 8.60, 45.83, "https://land.copernicus.eu/"),
    ("goos", "eov", 2.306, 48.85, "https://goosocean.org/"),
    ("bioeco", "eov", 2.90, 51.25, "https://bioeco.goosocean.org/"),
    ("obis", "eov", 2.92, 51.23, "https://obis.org/"),
    ("emodbio", "eov", 2.94, 51.21, "https://emodnet.ec.europa.eu/en/biology"),
    ("cmems", "eov", 1.48, 43.56, "https://marine.copernicus.eu/"),
    ("oceanops", "eov", -4.49, 48.39, "https://www.ocean-ops.org/"),
    ("ices", "eov", 12.60, 55.68, "https://www.ices.dk/"),
    ("cpr", "eov", -4.14, 50.37, "https://www.cprsurvey.org/"),
    ("nvs", "eov", -2.97, 53.41, "https://vocab.nerc.ac.uk/"),
    ("mbon", "cross", -82.64, 27.76, "https://marinebon.org/"),
    ("geo", "cross", 6.14, 46.225, "https://earthobservations.org/"),
]
OBIS_GROUPS = [
    ("Mammalia", "mammals"), ("Aves", "birds"), ("Testudines", "turtles"), ("Actinopteri", "fish"),
    ("Copepoda", "copepods"), ("Scleractinia", "corals"), ("Zosteraceae", "seagrass"),
]
GBIF_TAXA = [("", "all"), ("212", "birds"), ("797", "lepidoptera"), ("359", "mammals"), ("216", "insects"), ("6", "plants")]


def link(url, text_html=None):
    u = html.escape(url, quote=True)
    return f'<a href="{u}" target="_blank" rel="noopener">{text_html or html.escape(url)}</a>'


def render_sources():
    rows = []
    for m in LAYERS:
        i = m["id"]
        endpoint = html.escape(m["endpoint"]) if ("{" in m["endpoint"] or "…" in m["endpoint"]) else link(m["endpoint"])
        lname = f"<code>{html.escape(m['layer'])}</code>" if m.get("layer") else "—"
        links = "<br>".join(link(u, T(k)) for k, u in m["links"])
        rows.append(
            f'<tr id="src-{i}"><td><b>{T(f"layer.{i}.title")}</b><br><span class="muted">{T("group." + m["group"])} · {T("fw." + m["fw"])}</span></td>'
            f'<td>{T(f"layer.{i}.dataset")}</td><td>{T(f"layer.{i}.provider")}</td><td>{T("svc." + m["kind"])}</td>'
            f'<td><code class="url">{endpoint}</code><br>{lname}</td><td>{links}</td>'
            f'<td>{T(f"layer.{i}.licence")}</td><td>{T(f"layer.{i}.coverage")}</td></tr>')
    heads = "".join(f"<th>{T('src.col.' + c)}</th>" for c in
                    ["layer", "dataset", "provider", "service", "endpoint", "links", "licence", "coverage"])
    prow = "".join(
        f'<tr id="portal-{pid}"><td><i class="dot {fw}"></i> <b>{T(f"portal.{pid}.name")}</b></td><td>{T("fw." + fw)}</td>'
        f'<td>{T(f"portal.{pid}.role")}</td><td>{link(url)}</td></tr>' for pid, fw, lon, lat, url in PORTALS)
    pheads = "".join(f"<th>{T('portals.col.' + c)}</th>" for c in ("name", "framework", "role", "url"))
    return f"""<h3 id="map-layer-sources">{T('src.heading')}</h3>
  <p class="note intro">{T('src.intro')}</p>
  <div class="table-wrap"><table class="sources"><thead><tr>{heads}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>
  <h3 id="map-portals">{T('portals.heading')}</h3>
  <div class="table-wrap"><table class="portals"><thead><tr>{pheads}</tr></thead><tbody>{prow}</tbody></table></div>"""


def species_options(value, keep=lambda s: True):
    """<optgroup>s of single species for a map picker; value(s) gives the option value."""
    out = ""
    for g in SPECIES_GROUPS:
        opts = "".join(f'<option value="{value(s)}" data-i18n="sp.{s["sci"]}"></option>' for s in SPECIES if s["group"] == g and keep(s))
        out += f'<optgroup data-i18n-label="spgroup.{g}">{opts}</optgroup>' if opts else ""
    return out


def link_species(body):
    """Make each scientific name in the report that is in the map pickers open that species on the map."""
    known = {s["sci"]: s for s in SPECIES}

    def sub(m):
        s = known.get(m.group(1))
        if not s:
            return m.group(0)
        return (f'<a class="sp" href="#map-viewer" data-obis="{s["sci"] if s["obis"] else ""}" data-gbif="{s["gbif"]}" '
                f'data-i18n-title="sp.show"><em>{s["sci"]}</em></a>')
    return re.sub(r"<em>([A-Z][a-z]+(?: [a-z]+){1,2})</em>", sub, body)


def render_map():
    groups = "".join(f'<option value="{n}" data-i18n="taxon.{k}"></option>' for n, k in OBIS_GROUPS) + species_options(lambda s: s["sci"], lambda s: s["obis"])
    gbif_opts = "".join(f'<option value="{k}" data-i18n="gbif.{n}"></option>' for k, n in GBIF_TAXA) + species_options(lambda s: s["gbif"])
    legend = "".join(f'<span class="pl"><i class="dot {fw}"></i>{T("fw." + fw)}</span>' for fw in ("ebv", "ecv", "eov", "cross"))
    presets = "".join(f'<button class="preset" type="button" data-preset="{k}">{T("preset." + k)}</button>' for k in PRESETS)
    return f"""<section class="map-section" id="map-viewer">
  <h2>{T('map.heading')}</h2>
  <p class="note intro">{T('map.intro')}</p>
  <div class="presets" role="group">{presets}</div>
  <div id="preset-text"></div>
  <div class="map-shell">
    <div class="map-area"><div id="map"></div></div>
    <div id="panel">
      <button id="panel-toggle" type="button" aria-expanded="false" aria-controls="panel-body">{T('panel.toggle')}</button>
      <div class="panel-body" id="panel-body">
        <h3>{T('panel.heading')}</h3>
        <div class="basemap"><label for="basemap" class="bi-inline">{T('panel.basemap')}</label>
          <select id="basemap"><option value="light" data-i18n="basemap.light"></option><option value="ocean" data-i18n="basemap.ocean"></option><option value="osm" data-i18n="basemap.osm"></option></select></div>
        <div id="layer-list"></div>
        <fieldset><legend>{T('panel.portals')}</legend>
          <label class="row"><input type="checkbox" id="portals-on"> <span class="bi-inline">{T('panel.portals_show')}</span></label>
          <div class="pleg">{legend}</div>
        </fieldset>
        <p class="note">{T('panel.status')}</p>
      </div>
    </div>
  </div>
  <template id="obis-controls-tpl"><div class="obis-controls">
    <label><span class="bi-inline">{T('obis.taxon')}</span> <select id="obis-taxon">{groups}</select></label>
    <label><span class="bi-inline">{T('obis.grid')}</span> <select id="obis-precision"><option value="2" data-i18n="obis.grid2"></option><option value="3" data-i18n="obis.grid3"></option></select></label>
    <label><span class="bi-inline">{T('obis.since')}</span> <select id="obis-since"><option value="" data-i18n="obis.allyears"></option><option>2000</option><option>2010</option><option>2015</option><option>2020</option></select></label>
    <label><span class="bi-inline">{T('obis.colour')}</span> <select id="obis-palette"><option value="gap" data-i18n="obis.pal_gap"></option><option value="rec" data-i18n="obis.pal_rec"></option></select></label>
    <div id="obis-legend"></div><p id="obis-summary" class="note"></p>
  </div></template>
  <template id="gbif-controls-tpl"><div class="obis-controls">
    <label><span class="bi-inline">{T('obis.taxon')}</span> <select id="gbif-taxon">{gbif_opts}</select></label>
  </div></template>
  <div id="popup" class="ol-popup"><a href="#" id="popup-close" data-i18n-title="popup.close">×</a><div id="popup-content"></div></div>
  <p class="disclaimer">{T('map.disclaimer', olv=OL_VERSION)}</p>
  {render_sources()}
</section>"""


# ---------------------------------------------------------------- scripts
I18N_JS = r"""
// ---- i18n ----
const LANGS = ['en','nl','zh'], HTML_LANG = {en:'en', nl:'nl', zh:'zh-Hans'};
const NUM_LOCALE = {en:'en-GB', nl:'nl-NL', zh:'zh-CN'};
function fill(s, p){ return s.replace(/\{(\w+)\}/g, (m,k)=> p && k in p ? (typeof p[k]==='function' ? p[k](L) : p[k]) : m); }
let L = 'en';
// T: HTML holding every language (CSS shows the selected ones); params may be functions of the language
function T(key, p){
  return LANGS.map(l=>{ L = l; return `<span data-l="${l}" lang="${HTML_LANG[l]}">${fill(I18N[l][key] ?? I18N.en[key], p)}</span>`; }).join('');
}
function shown(){ return (document.documentElement.dataset.lang || 'en').split(' '); }
// P: plain text in the first selected language (for <option> and title attributes)
function P(key, p){ L = shown()[0]; return fill(I18N[L][key] ?? I18N.en[key], p); }
function num(x){ return l => x.toLocaleString(NUM_LOCALE[l]); }

function relabel(){
  document.querySelectorAll('option[data-i18n]').forEach(o=>{ o.textContent = P(o.dataset.i18n); });
  document.querySelectorAll('optgroup[data-i18n-label]').forEach(o=>{ o.label = P(o.dataset.i18nLabel); });
  document.querySelectorAll('[data-i18n-title]').forEach(e=>{ e.title = P(e.dataset.i18nTitle); });
  document.title = PAGE_TITLE;  // the tab always shows the file name
}
function setLang(mode){
  const ls = mode.split(' ').filter(l=>LANGS.includes(l));
  if(!ls.length) return;
  const root = document.documentElement;
  root.dataset.lang = ls.join(' ');
  root.dataset.second = ls[1] || '';
  root.lang = HTML_LANG[ls[0]];
  root.classList.toggle('bi', ls.length > 1);
  document.getElementById('lang-select').value = ls.join(' ');
  try{ localStorage.setItem(LS_KEY, ls.join(' ')); }catch(e){}
  const u = new URL(location.href); u.searchParams.set('lang', ls.join('-')); history.replaceState(null, '', u);
  relabel();
}
"""

APP_JS = r"""
// ---- Language (first, so the page is readable even if a CDN library fails to load) ----
document.getElementById('lang-select').onchange = e=>setLang(e.target.value);
(function initLang(){
  let mode = new URL(location.href).searchParams.get('lang');
  if(mode) mode = mode.replace(/[-+_,]/g,' ');
  if(!mode){ try{ mode = localStorage.getItem(LS_KEY); }catch(e){} }
  setLang(mode || 'en');
})();

// ---- Equations and code ----
function renderMath(){
  if(window.renderMathInElement) renderMathInElement(document.querySelector('article'),
    {delimiters:[{left:'\\[', right:'\\]', display:true}], throwOnError:false});
}
if(window.renderMathInElement) renderMath(); else addEventListener('load', renderMath);
function highlight(){ if(window.hljs) document.querySelectorAll('pre code').forEach(c=>hljs.highlightElement(c)); }
if(window.hljs) highlight(); else addEventListener('load', highlight);
document.querySelectorAll('.code-wrap button.copy').forEach(b=>{
  b.onclick = async ()=>{
    const text = b.closest('.code-wrap').querySelector('pre code').innerText;
    try{ await navigator.clipboard.writeText(text); b.classList.add('done'); setTimeout(()=>b.classList.remove('done'), 1500); }catch(e){}
  };
});

// ---- ToC scroll-spy ----
const tocLinks = [...document.querySelectorAll('nav.toc a')];
const targets = tocLinks.map(a=>document.getElementById(decodeURIComponent(a.hash.slice(1)))).filter(Boolean);
function spy(){
  let cur = targets[0];
  for(const t of targets){ if(t.getBoundingClientRect().top <= 90) cur = t; }
  tocLinks.forEach(a=>{
    const on = a.hash.slice(1) === cur.id;
    a.classList.toggle('active', on);
    if(on && getComputedStyle(a).display==='inline-block') a.scrollIntoView({block:'nearest', inline:'nearest'});
  });
}
addEventListener('scroll', spy, {passive:true}); spy();

document.getElementById('panel-toggle').onclick = ()=>{
  const p = document.getElementById('panel'); const open = p.classList.toggle('open');
  document.getElementById('panel-toggle').setAttribute('aria-expanded', open);
};

// ---- Map ----
function statusSet(id, state, key, p){
  const el = document.querySelector(`[data-status="${id}"]`);
  if(!el) return;
  el.className = 'status ' + state; el.dataset.i18nTitle = key; el.title = P(key, p);
}
if(typeof ol === 'undefined'){
  document.getElementById('map').innerHTML = `<p class="map-fail">${T('map.noload')}</p>`;
} else {
const fromLonLat = ol.proj.fromLonLat;
const layers = {};
const basemaps = {
  light: new ol.layer.Tile({source: new ol.source.XYZ({
    url:'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    attributions:'Esri, HERE, Garmin, OpenStreetMap contributors', maxZoom:16})}),
  ocean: new ol.layer.Tile({visible:false, source: new ol.source.XYZ({
    url:'https://server.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{z}/{y}/{x}',
    attributions:'Esri, GEBCO, NOAA, National Geographic, DeLorme, HERE, Geonames.org', maxZoom:13})}),
  osm: new ol.layer.Tile({visible:false, source: new ol.source.OSM()}),
};
function watchSource(id, source){
  let pending = 0, errors = 0;
  source.on('change', ()=>{ if(pending<=0) errors = 0; });
  source.on('tileloadstart', ()=>{pending++; statusSet(id,'loading','status.loading');});
  source.on('tileloadend', ()=>{pending--; if(pending<=0) statusSet(id, errors?'error':'ok', errors?'status.partial':'status.loaded');});
  source.on('tileloaderror', ()=>{pending--; errors++; statusSet(id,'error','status.error');});
}
// GBIF answers 204 (no content) where a species has no records: show an empty tile, not an error or the previous species
const EMPTY_TILE = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';
async function loadGbifTile(tile, src){
  const img = tile.getImage();
  try{
    const r = await fetch(src);
    if(!r.ok) throw new Error(r.status);
    if(r.status===204){ img.src = EMPTY_TILE; return; }
    const u = URL.createObjectURL(await r.blob());
    img.addEventListener('load', ()=>URL.revokeObjectURL(u), {once:true});
    img.src = u;
  }catch(e){ tile.setState(3); }  // ol/TileState.ERROR
}
const GIBS_ATTR = 'NASA EOSDIS GIBS';
LAYERS.forEach(d=>{
  let source = null;
  if(d.kind==='wms'){
    source = new ol.source.TileWMS({url:d.url, params:{LAYERS:d.layer, TILED:true, TRANSPARENT:true, FORMAT:'image/png'}, transition:0});
  } else if(d.kind==='xyz'){
    source = new ol.source.XYZ({url:d.url, maxZoom:d.maxZoom, attributions: d.url.includes('gibs') ? GIBS_ATTR : (d.id==='gsw' ? 'JRC Global Surface Water' : '')});
  } else if(d.kind==='gbif'){
    source = new ol.source.XYZ({url:d.url, maxZoom:d.maxZoom, attributions:'GBIF.org', tileLoadFunction:loadGbifTile});
  }
  if(source){ watchSource(d.id, source); layers[d.id] = new ol.layer.Tile({source, opacity:d.opacity, visible:false}); }
});
let gbifTaxon = '212';
function setGbif(k){
  gbifTaxon = k;
  layers.gbif.getSource().setUrl(LAYERS.find(d=>d.id==='gbif').url + (k ? '&taxonKey='+k : ''));
}
setGbif(gbifTaxon);

// OBIS occurrence grid (vector, fetched on demand, global)
const obisSource = new ol.source.Vector();
const obisState = {taxon:'Mammalia', precision:2, since:'', palette:'gap', max:1};
const PAL = {
  rec:['#fde725','#7ad151','#22a884','#2a788e','#414487','#440154'],
  gap:['#b2182b','#ef8a62','#fddbc7','#d1e5f0','#67a9cf','#2166ac'],
};
function cellColor(n){
  const t = Math.log10(n+1)/Math.log10(obisState.max+1);
  const p = PAL[obisState.palette];
  return p[Math.min(p.length-1, Math.floor(t*p.length))];
}
layers.obis = new ol.layer.Vector({source:obisSource, opacity:0.7, visible:false,
  style: f => new ol.style.Style({fill:new ol.style.Fill({color:cellColor(f.get('n'))}),
                                  stroke:new ol.style.Stroke({color:'rgba(255,255,255,0.35)', width:0.5})})});
let obisReq = 0;
async function loadObis(){
  if(!layers.obis.getVisible()) return;
  const my = ++obisReq;
  statusSet('obis','loading','status.obis_loading');
  const q = new URLSearchParams({scientificname: obisState.taxon});
  if(obisState.since) q.set('startdate', obisState.since+'-01-01');
  const url = `https://api.obis.org/v3/occurrence/grid/${obisState.precision}?${q}`;
  const summary = document.getElementById('obis-summary');
  try{
    const r = await fetch(url);
    if(!r.ok) throw new Error(r.status);
    const gj = await r.json();
    if(my !== obisReq) return;
    const feats = new ol.format.GeoJSON().readFeatures(gj, {featureProjection:'EPSG:3857'});
    obisState.max = Math.max(1, ...feats.map(f=>f.get('n')));
    obisSource.clear(); obisSource.addFeatures(feats);
    const total = feats.reduce((a,f)=>a+f.get('n'),0);
    summary.innerHTML = T('obis.summary', {total:num(total), cells:num(feats.length), max:num(obisState.max)});
    drawObisLegend();
    statusSet('obis','ok','status.obis_ok', {cells:String(feats.length)});
  }catch(e){
    if(my !== obisReq) return;
    statusSet('obis','error','status.obis_error');
    summary.innerHTML = T('obis.failed');
  }
}
function drawObisLegend(){
  const p = PAL[obisState.palette];
  document.getElementById('obis-legend').innerHTML = `<div class="ramp">${p.map(c=>`<span style="background:${c}"></span>`).join('')}</div>
    <div class="ramp-labels"><span>1</span><span>${T(obisState.palette==='gap'?'obis.legend_gap':'obis.legend_rec')}</span><span>${obisState.max.toLocaleString()}</span></div>`;
}

// Portals (points)
const FW_COLOR = {ebv:'#2e7d32', ecv:'#c0392b', eov:'#1565c0', cross:'#7b1fa2'};
const portalLayer = new ol.layer.Vector({zIndex:20, visible:false,
  source: new ol.source.Vector({features: PORTALS.map(([id, fw, lon, lat, url])=>
    new ol.Feature({geometry:new ol.geom.Point(fromLonLat([lon, lat])), pid:id, fw, url}))}),
  style: f => new ol.style.Style({image:new ol.style.Circle({radius:6, fill:new ol.style.Fill({color:FW_COLOR[f.get('fw')]}),
                                   stroke:new ol.style.Stroke({color:'#fff', width:1.5})})})});

const BELOW = ['landcover','lai','ndvi','sst','chl','ice','gsw','euseamap'];
const map = new ol.Map({
  target:'map',
  layers:[basemaps.light, basemaps.ocean, basemaps.osm,
          ...BELOW.map(id=>layers[id]),
          ...LAYERS.filter(d=>!BELOW.includes(d.id)).map(d=>layers[d.id]), portalLayer],
  view:new ol.View({center:fromLonLat([0,30]), zoom:1.6, minZoom:1, maxZoom:14}),
  controls: ol.control.defaults.defaults().extend([new ol.control.ScaleLine(), new ol.control.FullScreen()]),
});

// Layer panel
function legendHtml(d){
  if(d.legend) return `<img class="legend wide" alt="" loading="lazy" src="${d.legend}" onerror="this.remove()">`;
  if(d.kind!=='wms') return '';
  const u = d.url.includes('arcgis') ? `${d.url}?request=GetLegendGraphic&version=1.3.0&format=image/png&layer=${d.layer}`
    : `${d.url}?service=WMS&version=1.3.0&request=GetLegendGraphic&format=image/png&layer=${encodeURIComponent(d.layer)}&LEGEND_OPTIONS=fontAntiAliasing:true;fontSize:10`;
  return `<img class="legend" alt="" loading="lazy" src="${u}" onerror="this.remove()">`;
}
function buildPanel(){
  const box = document.getElementById('layer-list');
  GROUP_ORDER.forEach(g=>{
    const sec = document.createElement('fieldset');
    sec.innerHTML = `<legend>${T('group.'+g)}</legend>`;
    LAYERS.filter(d=>d.group===g).forEach(d=>{
      const row = document.createElement('div');
      row.className = 'layer-row';
      row.innerHTML = `
        <label><input type="checkbox" data-layer="${d.id}"> <span class="status idle" data-status="${d.id}"></span> <i class="dot ${d.fw}"></i><span class="lt">${T('layer.'+d.id+'.title')}</span></label>
        <div class="layer-extra" hidden>
          <p class="note">${T('layer.'+d.id+'.note')} <a href="#src-${d.id}" class="bi-inline">${T('panel.source_details')}</a></p>
          <label class="opacity"><span class="bi-inline">${T('panel.opacity')}</span> <input type="range" min="0" max="1" step="0.05" value="${d.opacity}" data-opacity="${d.id}"></label>
          <div class="extra-${d.kind}"></div>${legendHtml(d)}
        </div>`;
      sec.appendChild(row);
    });
    box.appendChild(sec);
  });
  box.querySelector('.extra-obis').appendChild(document.getElementById('obis-controls-tpl').content.cloneNode(true));
  box.querySelector('.extra-gbif').appendChild(document.getElementById('gbif-controls-tpl').content.cloneNode(true));
  box.addEventListener('change', e=>{ const id = e.target.dataset.layer; if(id) setVisible(id, e.target.checked); });
  box.addEventListener('input', e=>{ const id = e.target.dataset.opacity; if(id) layers[id].setOpacity(+e.target.value); });
  document.getElementById('obis-taxon').onchange = e=>{obisState.taxon=e.target.value; loadObis();};
  document.getElementById('obis-precision').onchange = e=>{obisState.precision=+e.target.value; loadObis();};
  document.getElementById('obis-since').onchange = e=>{obisState.since=e.target.value; loadObis();};
  document.getElementById('obis-palette').onchange = e=>{obisState.palette=e.target.value; layers.obis.changed(); drawObisLegend();};
  document.getElementById('gbif-taxon').onchange = e=>setGbif(e.target.value);
}
function setVisible(id, on){
  layers[id].setVisible(on);
  const cb = document.querySelector(`[data-layer="${id}"]`);
  if(cb){ cb.checked = on; cb.closest('.layer-row').querySelector('.layer-extra').hidden = !on; }
  if(!on) statusSet(id,'idle','status.off');
  if(id==='obis' && on) loadObis();
}
function applyPreset(key){
  const p = PRESETS[key];
  document.querySelectorAll('.preset').forEach(b=>b.setAttribute('aria-pressed', b.dataset.preset===key));
  if(p.taxon){ obisState.taxon = p.taxon; document.getElementById('obis-taxon').value = p.taxon; }
  obisState.palette = p.palette || 'gap'; document.getElementById('obis-palette').value = obisState.palette;
  if(p.gbif !== undefined){ document.getElementById('gbif-taxon').value = p.gbif; setGbif(p.gbif); }
  Object.keys(layers).forEach(id=>setVisible(id, p.on.includes(id)));
  portalLayer.setVisible(!!p.portals); document.getElementById('portals-on').checked = !!p.portals;
  map.getView().animate({center:fromLonLat(p.center), zoom:p.zoom, duration:600});
  document.getElementById('preset-text').innerHTML = `<p>${T('presettext.'+key)}</p>`;
}
// Scientific names in the report open that species on the map
document.addEventListener('click', e=>{
  const a = e.target.closest('a.sp'); if(!a) return;
  const {obis, gbif} = a.dataset;
  if(obis){ obisState.taxon = obis; document.getElementById('obis-taxon').value = obis; }
  document.getElementById('gbif-taxon').value = gbif; setGbif(gbif);
  document.querySelectorAll('.preset').forEach(b=>b.setAttribute('aria-pressed', false));
  Object.keys(layers).forEach(id=>setVisible(id, id===(obis ? 'obis' : 'gbif')));
  portalLayer.setVisible(false); document.getElementById('portals-on').checked = false;
  map.getView().animate({center:fromLonLat([10,25]), zoom:1.6, duration:600});  // whole world: ranges differ widely
  document.getElementById('preset-text').innerHTML = `<p>${T('sp.shown', {name: l=>I18N[l]['sp.'+a.textContent] , src: obis ? 'OBIS' : 'GBIF'})}</p>`;
});
document.getElementById('basemap').onchange = e=>{ Object.entries(basemaps).forEach(([k,l])=>l.setVisible(k===e.target.value)); };
document.getElementById('portals-on').onchange = e=>portalLayer.setVisible(e.target.checked);

// Popup: portals, OBIS cell count, WMS GetFeatureInfo (GeoServer layers)
const popup = new ol.Overlay({element:document.getElementById('popup'), autoPan:{animation:{duration:200}}});
map.addOverlay(popup);
document.getElementById('popup-close').onclick = ()=>{popup.setPosition(undefined); return false;};
map.on('singleclick', async evt=>{
  const parts = [];
  map.forEachFeatureAtPixel(evt.pixel, (f, layer)=>{
    if(layer===portalLayer){
      const id = f.get('pid');
      parts.push(`<b>${T('portal.'+id+'.name')}</b><div class="muted">${T('fw.'+f.get('fw'))}</div><div>${T('portal.'+id+'.role')}</div>
        <a href="${f.get('url')}" target="_blank" rel="noopener">${f.get('url')}</a>`);
    } else if(layer===layers.obis){
      const key = document.querySelector(`#obis-taxon option[value="${obisState.taxon}"]`).dataset.i18n;
      parts.push(`<b class="bi-inline">OBIS</b> ${T('obis.popup', {taxon: l=>I18N[l][key], n:num(f.get('n'))})}`);
    }
  });
  const view = map.getView();
  const content = document.getElementById('popup-content');
  const queries = LAYERS.filter(d=>d.kind==='wms' && !d.url.includes('arcgis') && layers[d.id].getVisible()).map(async d=>{
    const url = layers[d.id].getSource().getFeatureInfoUrl(evt.coordinate, view.getResolution(), 'EPSG:3857',
      {INFO_FORMAT:'application/json', FEATURE_COUNT:3});
    try{
      const r = await fetch(url); if(!r.ok) return;
      const j = await r.json();
      (j.features||[]).slice(0,2).forEach(f=>{
        const props = Object.entries(f.properties||{}).filter(([k,v])=>v!==null && v!=='' && typeof v!=='object' && !/^(gid|objectid|fid|shape|the_geom)/i.test(k)).slice(0,8);
        if(props.length) parts.push(`<b>${T('layer.'+d.id+'.title')}</b><table>${props.map(([k,v])=>`<tr><th>${k}</th><td>${String(v).slice(0,120)}</td></tr>`).join('')}</table>`);
      });
    }catch(e){}
  });
  if(!parts.length && !queries.length){ popup.setPosition(undefined); return; }
  popup.setPosition(evt.coordinate);
  content.innerHTML = parts.length ? parts.join('<hr>') : `<i>${T('popup.querying')}</i>`;
  await Promise.all(queries);
  if(!parts.length){ content.innerHTML = `<i>${T('popup.none')}</i>`; return; }
  content.innerHTML = parts.join('<hr>');
});
map.on('pointermove', e=>{ map.getTargetElement().style.cursor = map.hasFeatureAtPixel(e.pixel, {layerFilter:l=>l===portalLayer||l===layers.obis}) ? 'pointer' : ''; });

buildPanel();
relabel();
document.querySelectorAll('.preset').forEach(b=>b.onclick=()=>applyPreset(b.dataset.preset));
applyPreset('abundance');
}
"""

# ---------------------------------------------------------------- styles
CSS = r"""
:root{--ink:#14213d;--muted:#5b6478;--line:#d9dee8;--bg:#f6f8fb;--card:#fff;--accent:#1d5c4d;--accent2:#e07a2f;--second:#7a4b14;}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}
[lang="zh-Hans"]{font-family:system-ui,"Microsoft YaHei","PingFang SC","Noto Sans SC","Segoe UI",sans-serif;line-height:1.75}

/* language visibility: html[data-lang] lists the shown languages, html[data-second] the second one */
html:not([data-lang~="en"]) [data-l="en"], html:not([data-lang~="nl"]) [data-l="nl"], html:not([data-lang~="zh"]) [data-l="zh"]{display:none !important}
html.bi [data-l]{display:block}
html.bi .bi-inline [data-l], html.bi nav.toc [data-l], html.bi legend [data-l], html.bi .pl [data-l], html.bi .preset [data-l], html.bi button.copy [data-l]{display:inline}
html.bi .bi-inline [data-l]+[data-l]::before, html.bi legend [data-l]+[data-l]::before, html.bi .pl [data-l]+[data-l]::before, html.bi .preset [data-l]+[data-l]::before, html.bi button.copy [data-l]+[data-l]::before{content:" / ";color:inherit;opacity:.6}
html.bi nav.toc [data-l]+[data-l]{display:block;font-size:.85em}
html[data-second="nl"] [data-l="nl"], html[data-second="zh"] [data-l="zh"]{color:var(--second)}
html.bi article p>[data-l]+[data-l], html.bi article li>[data-l]+[data-l], html.bi article blockquote>[data-l]+[data-l], html.bi section.map-section p.intro>[data-l]+[data-l], html.bi #preset-text p>[data-l]+[data-l]{margin-top:.35em;padding-left:.8em;border-left:3px solid #ead7bf}
html.bi article h2>[data-l]+[data-l], html.bi article h3>[data-l]+[data-l], html.bi article h4>[data-l]+[data-l], html.bi header.hero h1>[data-l]+[data-l]{font-size:.72em;font-weight:600;margin-top:2px}
html.bi header.hero [data-l]+[data-l]{color:#ffe3bf}
html.bi td>[data-l]+[data-l], html.bi th>[data-l]+[data-l], html.bi td [data-l]+[data-l]{margin-top:4px}
html.bi .note [data-l]+[data-l]{margin-top:2px}
html.bi .ramp-labels [data-l]{display:block;text-align:center}
html.bi .layer-row .lt [data-l]+[data-l]{font-size:.92em}

header.hero{background:linear-gradient(120deg,#123c33,#1d5c4d 55%,#2f6f8f);color:#fff;padding:28px 24px 22px}
header.hero .wrap{max-width:1480px;margin:0 auto;display:flex;gap:24px;align-items:flex-start;justify-content:space-between;flex-wrap:wrap}
header.hero .titles{flex:1;min-width:280px}
header.hero h1{margin:0 0 6px;font-size:clamp(1.5rem,3vw,2.2rem);line-height:1.2}
header.hero p{margin:0;opacity:.92;max-width:900px}
header.hero .meta{margin-top:10px;font-size:.85rem;opacity:.85}
header.hero .meta a{color:#fff}
.lang-box{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.3);border-radius:8px;padding:8px 10px;font-size:.85rem;max-width:300px}
.lang-box label{display:block;font-weight:600;margin-bottom:4px}
.lang-box select{width:100%;font:inherit;padding:4px 6px;border-radius:6px;border:none}
.lang-box .lang-note{font-size:.72rem;opacity:.85;margin-top:6px;line-height:1.35}
html.bi .lang-box [data-l]+[data-l]{color:#ffe3bf}
.layout{display:grid;grid-template-columns:230px minmax(0,1fr);gap:20px;max-width:1480px;margin:0 auto;padding:0 16px}
nav.toc{position:sticky;top:16px;align-self:start;max-height:calc(100vh - 32px);overflow:auto;margin-top:20px;background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 0}
nav.toc .toc-title{font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);padding:2px 16px 6px}
nav.toc a{display:block;padding:6px 16px;border-left:3px solid transparent;color:var(--muted);text-decoration:none;font-size:.88rem;line-height:1.35}
nav.toc a:hover{color:var(--accent);background:#f2f6fa}
nav.toc a.active{color:var(--accent);border-left-color:var(--accent);font-weight:600;background:#eef5f2}
main{min-width:0}
article{margin:20px 0 60px}
article .card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 28px 20px}
article h2{border-bottom:2px solid var(--line);padding-bottom:4px;margin-top:34px;scroll-margin-top:16px}
article h3{margin-top:24px;scroll-margin-top:16px;color:var(--accent)}
article h4{margin-top:18px;scroll-margin-top:16px}
article a{color:var(--accent);overflow-wrap:anywhere}
article li{overflow-wrap:anywhere}
a.sp{color:inherit;text-decoration:underline dotted;text-underline-offset:3px}
a.sp:hover{color:var(--accent);text-decoration-style:solid}
article li{margin:4px 0}
article blockquote{margin:12px 0;padding:6px 14px;border-left:4px solid var(--accent2);background:#fff8ef}
.table-wrap{overflow-x:auto;margin:14px 0}
table{border-collapse:collapse;font-size:.85rem;min-width:760px}
html.bi article table{min-width:1100px}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
thead th{background:#eef3f1}
tbody tr:nth-child(even) td{background:#fafbfc}
code{background:#eef1f5;padding:1px 4px;border-radius:3px;font-size:.88em;overflow-wrap:anywhere}
/* equations and code */
.math-block{overflow-x:auto;overflow-y:hidden;margin:14px 0;padding:10px 14px;background:#f7faf9;border:1px solid #e2ebe8;border-radius:6px;text-align:center}
.math-block .katex-display{margin:0}
.code-wrap{margin:14px 0;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#f6f8fa}
.code-bar{display:flex;justify-content:space-between;align-items:center;padding:4px 10px;background:#eaeef2;border-bottom:1px solid var(--line);font-size:.78rem;color:var(--muted)}
.code-lang{font-weight:600;letter-spacing:.03em}
button.copy{font:inherit;font-size:.75rem;border:1px solid var(--line);background:#fff;border-radius:4px;padding:2px 8px;cursor:pointer;color:var(--ink)}
button.copy.done{background:#2e9d5b;color:#fff;border-color:#2e9d5b}
button.copy.done [data-l]{color:#fff !important}
.code-wrap pre{margin:0;padding:12px 14px;overflow-x:auto;font-size:.82rem;line-height:1.5}
.code-wrap pre code{background:none;padding:0;font-size:inherit;overflow-wrap:normal;white-space:pre}
.code-wrap pre code.hljs{background:none;padding:0}
/* map section (inside the article card) */
section.map-section{margin:30px 0 10px;padding:4px 0 0}
section.map-section h2{scroll-margin-top:16px}
section.map-section h3{scroll-margin-top:16px}
section.map-section p.intro{font-size:.93rem}
.presets{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.preset{border:1px solid var(--accent);background:#fff;color:var(--accent);border-radius:999px;padding:5px 13px;font:inherit;font-size:.88rem;cursor:pointer}
.preset[aria-pressed="true"]{background:var(--accent);color:#fff}
.preset[aria-pressed="true"] [data-l]{color:#fff !important}
#preset-text{background:#fbfcfd;border-left:4px solid var(--accent2);padding:6px 14px;margin:0 0 12px;font-size:.92rem;border-radius:4px}
#preset-text p{margin:4px 0}
.map-shell{display:flex;gap:12px;height:72vh;min-height:460px}
.map-area{position:relative;flex:1;min-width:0;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#e7eef0}
#map{position:absolute;inset:0}
.map-fail{padding:20px;color:var(--muted)}
#panel{flex:none;width:320px;background:#fff;border:1px solid var(--line);border-radius:8px;overflow:auto;padding:10px 12px;font-size:.88rem}
html.bi #panel{width:350px}
#panel h3{margin:4px 0 8px;font-size:1rem;color:var(--ink)}
#panel fieldset{border:none;border-top:1px solid var(--line);margin:6px 0 0;padding:6px 0 2px}
#panel legend{font-weight:600;color:var(--accent);padding:0 4px 0 0;font-size:.8rem;text-transform:uppercase;letter-spacing:.03em}
#panel label.row{display:flex;gap:6px;align-items:flex-start;cursor:pointer;line-height:1.35}
.layer-row{margin:3px 0 6px}
.layer-row>label{cursor:pointer;display:flex;gap:6px;align-items:flex-start;line-height:1.35}
.layer-row input[type=checkbox]{margin-top:3px}
.layer-row .dot{margin-top:5px;flex:none}
.layer-extra{margin:4px 0 6px 22px}
.opacity{display:flex;align-items:center;gap:6px;font-size:.8rem;color:var(--muted)}
.opacity input{flex:1}
img.legend{max-width:100%;max-height:220px;display:block;margin-top:4px}
img.legend.wide{max-height:60px;background:#fff}
.pleg{display:flex;flex-wrap:wrap;gap:4px 12px;margin:6px 0 2px;font-size:.8rem}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px;vertical-align:-1px;border:1px solid #fff;box-shadow:0 0 0 1px #9aa}
.dot.ebv{background:#2e7d32}.dot.ecv{background:#c0392b}.dot.eov{background:#1565c0}.dot.cross{background:#7b1fa2}
.note{color:var(--muted);font-size:.8rem;margin:2px 0 4px;line-height:1.4}
.note a{color:var(--accent)}
.obis-controls label{display:block;font-size:.8rem;margin:4px 0}
.obis-controls select{width:100%;font:inherit;font-size:.82rem;padding:2px}
.ramp{display:flex;height:10px;margin-top:6px}.ramp span{flex:1}
.ramp-labels{display:flex;justify-content:space-between;gap:6px;font-size:.72rem;color:var(--muted)}
.status{display:inline-block;width:9px;height:9px;border-radius:50%;margin-top:5px;flex:none;background:#bbb}
.status.ok{background:#2e9d5b}.status.loading{background:#e0a42f;animation:pulse 1s infinite}.status.error{background:#c0392b}.status.idle{background:#c8ccd4}
@keyframes pulse{50%{opacity:.3}}
.basemap{display:flex;align-items:center;gap:6px;font-size:.82rem;margin-bottom:4px}
.basemap select{flex:1;font:inherit;font-size:.82rem}
#panel-toggle{display:none}
.ol-popup{position:absolute;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.25);padding:10px 12px;border-radius:8px;bottom:12px;left:-50px;min-width:220px;max-width:330px;max-height:300px;overflow:auto;font-size:.82rem}
.ol-popup table{border-collapse:collapse;width:100%;min-width:0;margin-top:4px;font-size:.8rem}.ol-popup th,.ol-popup td{border:none;padding:1px 4px;background:none !important}.ol-popup th{text-align:left;color:var(--muted);font-weight:500;padding-right:6px;vertical-align:top}
.ol-popup hr{border:none;border-top:1px solid var(--line)}
.ol-popup a{color:var(--accent);overflow-wrap:anywhere}
#popup-close{position:absolute;top:4px;right:8px;text-decoration:none;color:var(--muted);font-size:1.1rem}
.disclaimer{font-size:.8rem;color:var(--muted);margin-top:8px}
table.sources{font-size:.8rem;min-width:1100px}
html.bi table.sources{min-width:1400px}
table.portals{font-size:.82rem}
table.sources tr:target td, table.portals tr:target td{background:#fff6e0}
table.sources tr, table.portals tr{scroll-margin-top:60px}
code.url{overflow-wrap:anywhere;word-break:break-all;font-size:.76rem}
.muted{color:var(--muted);font-size:.78rem}
footer{text-align:center;color:var(--muted);font-size:.8rem;padding:20px}
@media (max-width:980px){
  .layout{display:block;padding:0}
  nav.toc{position:sticky;top:0;z-index:20;margin:0;max-height:none;border-radius:0;border-width:0 0 1px;padding:0;white-space:nowrap;overflow-x:auto}
  nav.toc .toc-title{display:none}
  nav.toc a{display:inline-block;border-left:none;border-bottom:3px solid transparent;padding:10px;vertical-align:top}
  nav.toc a.active{border-bottom-color:var(--accent);background:none}
  main{padding:0 12px}
  article h2,article h3,article h4,section.map-section h2,section.map-section h3{scroll-margin-top:56px}
}
@media (max-width:820px){
  .map-shell{flex-direction:column;height:auto;min-height:0}
  .map-area{height:60vh;min-height:340px;flex:none}
  #panel, html.bi #panel{width:auto;max-height:none}
  #panel:not(.open) .panel-body{display:none}
  #panel-toggle{display:block;width:100%;border:none;background:var(--accent);color:#fff;font:inherit;padding:8px;border-radius:8px;margin-bottom:8px;cursor:pointer}
  #panel-toggle [data-l]{color:#fff !important}
  article .card{padding:6px 14px 16px}
  .lang-box{max-width:none;width:100%}
  header.hero{padding:20px 14px 16px}
  .math-block{text-align:left;padding:8px}
}
"""


def expand_css(css):
    """Rules written for the second language as `[data-l]+[data-l]` are rewritten per mode, so they apply to the
    second shown language only (the first shown one may follow a hidden English span)."""
    def rule(m):
        sels, body = m.group(1), m.group(2)
        if "[data-l]+[data-l]" not in sels:
            return m.group(0)
        out = []
        for sel in sels.split(","):
            for l in ("nl", "zh"):
                out.append(sel.strip().replace("html.bi", f'html[data-second="{l}"]').replace("[data-l]+[data-l]", f'[data-l="{l}"]'))
        return ",".join(out) + "{" + body + "}"
    return re.sub(r"([^{}]+)\{([^{}]*)\}", rule, css)


# ---------------------------------------------------------------- page
TEMPLATE = """<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%%TITLE_TEXT%%</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/ol@%%OLV%%/ol.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@%%KTV%%/dist/katex.min.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@%%HLV%%/build/styles/github.min.css">
<style>%%CSS%%</style>
</head>
<body>
<header class="hero"><div class="wrap">
  <div class="titles">
    <h1>%%TITLE%%</h1>
    <p>%%LEAD%%</p>
    <div class="meta"><span class="bi-inline">%%META%%</span> <a href="%%BASE%%.md">%%BASE%%.md</a></div>
  </div>
  <div class="lang-box">
    <label for="lang-select"><span class="bi-inline">%%LANG_LABEL%%</span></label>
    <select id="lang-select">%%MODES%%</select>
    <div class="lang-note">%%LANG_NOTE%%</div>
  </div>
</div></header>
<div class="layout">
<nav class="toc" aria-label="Contents"><div class="toc-title">%%TOC_TITLE%%</div>%%TOC%%</nav>
<main>
<article><div class="card">
%%BODY%%
</div></article>
</main>
</div>
<footer>%%FOOTER%%</footer>
<script defer src="https://cdn.jsdelivr.net/npm/katex@%%KTV%%/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@%%KTV%%/dist/contrib/auto-render.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@%%HLV%%/build/highlight.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/ol@%%OLV%%/dist/ol.js"></script>
<script>
const I18N = %%I18N%%;
const PAGE_TITLE = %%PAGE_TITLE_JS%%;
const LAYERS = %%LAYERS%%;
const GROUP_ORDER = %%GROUPS%%;
const PRESETS = %%PRESETS%%;
const PORTALS = %%PORTALS%%;
const LS_KEY = %%LS_KEY%%;
%%I18N_JS%%
%%APP_JS%%</script>
</body>
</html>
"""


def check_ui_keys():
    need = ["code.copy", "src.heading", "src.intro", "portals.heading"]
    for d in LAYERS:
        need += [f"layer.{d['id']}.{p}" for p in ("title", "note", "dataset", "provider", "licence", "coverage")]
        need += [k for k, _ in d["links"]]
    need += [f"portal.{p[0]}.{x}" for p in PORTALS for x in ("name", "role")]
    need += [f"preset.{k}" for k in PRESETS] + [f"presettext.{k}" for k in PRESETS] + [f"group.{g}" for g in GROUP_ORDER]
    need += [f"gbif.{n}" for _, n in GBIF_TAXA] + [f"svc.{d['kind']}" for d in LAYERS]
    need += [f"spgroup.{g}" for g in SPECIES_GROUPS] + ["sp.show", "sp.shown"]
    missing = sorted({k for k in need if k not in UI["en"]})
    if missing:
        sys.exit(f"i18n/ui.en.json lacks {len(missing)} keys: {missing}")


def main():
    check_ui_keys()
    titles, body, toc = render_report(render_map())
    toc_html = "".join(f'<a href="#{sid}">{label}</a>' for sid, label in toc)
    modes = "".join(f'<option value="{v}">{html.escape(lbl)}</option>' for v, lbl in MODES)
    js_ui = {l: UI[l] for l in LANGS}
    js_layers = [{k: v for k, v in d.items() if k not in ("links", "endpoint")} for d in LAYERS]
    rep = {
        "TITLE_TEXT": html.escape(DST.name),  # tab title = file name
        "PAGE_TITLE_JS": json.dumps(DST.name),
        "OLV": OL_VERSION, "KTV": KATEX_VERSION, "HLV": HLJS_VERSION, "CSS": expand_css(CSS), "BASE": BASE,
        "TITLE": spans({l: html.escape(titles[l]) for l in LANGS}),
        "LEAD": T("hero.lead"), "META": T("hero.meta"),
        "LANG_LABEL": T("lang.label"), "MODES": modes, "LANG_NOTE": T("lang.note"),
        "TOC_TITLE": T("toc.title"), "TOC": toc_html,
        "BODY": link_species(body), "FOOTER": T("footer", olv=OL_VERSION),
        "I18N": json.dumps(js_ui, ensure_ascii=False).replace("</", "<\\/"),
        "LAYERS": json.dumps(js_layers), "GROUPS": json.dumps(GROUP_ORDER), "PRESETS": json.dumps(PRESETS),
        "PORTALS": json.dumps([list(p) for p in PORTALS]),
        "LS_KEY": json.dumps(LS_KEY),
        "I18N_JS": I18N_JS, "APP_JS": APP_JS,
    }
    page = re.sub(r"%%([A-Z0-9_]+)%%", lambda m: rep[m.group(1)], TEMPLATE)
    DST.write_text(page, encoding="utf-8")
    print(f"Wrote {DST} ({len(page):,} bytes); {len(toc)} ToC entries")


if __name__ == "__main__":
    main()
