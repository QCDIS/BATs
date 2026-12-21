"""Render the report into one self-contained page, RESEARCH-Marine_Mammel_EBV-Claude.html, with an OpenLayers map viewer
of the related open data layers and a language switch: English, Dutch, Simplified Chinese, or any two side by side.

Inputs (this folder):
    RESEARCH-Marine_Mammel_EBV-Claude.md      English report (authoritative)
    RESEARCH-Marine_Mammel_EBV-Claude.nl.md   Dutch translation
    RESEARCH-Marine_Mammel_EBV-Claude.zh.md   Simplified Chinese translation
    i18n/ui.{en,nl,zh}.json                   page, map viewer and layer-source strings

The translations must follow the English file line for line (same headings, paragraphs, list items and table cells):
the script pairs them block by block and stops with an error naming the first block that no longer corresponds.
A missing translation falls back to English with a warning.

Usage (needs markdown and beautifulsoup4):
    python "docs/Research/Marine Mammel/RESEARCH-Marine_Mammel_EBV-Claude/build_html.py"
"""
import html
import json
import re
import sys
from pathlib import Path

import markdown
from bs4 import BeautifulSoup, Tag

HERE = Path(__file__).resolve().parent
BASE = "RESEARCH-Marine_Mammel_EBV-Claude"
DST = HERE / f"{BASE}.html"
OL_VERSION = "10.6.1"
LANGS = ["en", "nl", "zh"]
HTML_LANG = {"en": "en", "nl": "nl", "zh": "zh-Hans"}
# Language modes offered in the switch: value -> (languages shown, label). Labels use each language's own name.
MODES = [
    ("en", "English"), ("nl", "Nederlands"), ("zh", "简体中文"),
    ("en nl", "English + Nederlands"), ("en zh", "English + 简体中文"), ("nl zh", "Nederlands + 简体中文"),
]
TOC_KEYS = ["species-abundance", "seals-are", "four-habitat", "what-the-bats", "gap-maps", "initial-thoughts",
            "conclusion", "abbreviations", "references"]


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
    text = path.read_text(encoding="utf-8")
    m = re.match(r"#\s+(.+)\n", text)
    title = m.group(1).strip()
    body = markdown.markdown(text[m.end():], extensions=["tables", "sane_lists"])
    body = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)
    soup = BeautifulSoup(body, "html.parser")
    return title, [c for c in soup.children if isinstance(c, Tag)]


def inner(tag):
    return "".join(str(c) for c in tag.children)


def spans(parts, tag="span"):
    return "".join(f'<{tag} data-l="{l}" lang="{HTML_LANG[l]}">{parts[l]}</{tag}>' for l in LANGS)


def describe(tag):
    return f"<{tag.name}> {tag.get_text(' ', strip=True)[:80]!r}"


def pair_blocks(blocks):
    """blocks: {lang: [Tag, ...]} -> merged HTML and table of contents."""
    out, toc = [], []
    n = len(blocks["en"])
    for l in LANGS:
        if len(blocks[l]) != n:
            sys.exit(f"{l}: {len(blocks[l])} top-level blocks, English has {n}. First blocks: "
                     + ", ".join(describe(b) for b in blocks[l][:3]))
    for i in range(n):
        b = {l: blocks[l][i] for l in LANGS}
        name = b["en"].name
        for l in LANGS:
            if b[l].name != name:
                sys.exit(f"block {i}: English {describe(b['en'])} but {l} {describe(b[l])}")
        if name in ("h2", "h3", "h4"):
            sid = slug(inner(b["en"]))
            if name == "h2":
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
        else:  # p and anything else
            out.append(f"<{name}>{spans({l: inner(b[l]) for l in LANGS})}</{name}>")
    return "\n".join(out), toc


def render_report():
    titles, blocks = {}, {}
    for l in LANGS:
        p = HERE / (f"{BASE}.md" if l == "en" else f"{BASE}.{l}.md")
        if not p.exists():
            print(f"warning: {p.name} not found; using English for {l}")
            p = HERE / f"{BASE}.md"
        titles[l], blocks[l] = md_blocks(p)
    body, toc = pair_blocks(blocks)
    return titles, body, toc


# ---------------------------------------------------------------- layer sources
EMOD = "https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms"
VLIZ = "https://geo.vliz.be/geoserver/wms"
EEA_N2K = "https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer"
EEA_CLC = "https://image.discomap.eea.europa.eu/arcgis/services/Corine/CLC2018_WM/MapServer/WMSServer"


def caps(url):
    return f"{url}?service=WMS&request=GetCapabilities&version=1.3.0"


# Every layer in the map viewer. Titles, notes, dataset, provider, licence and coverage texts are in i18n/ui.*.json
# under layer.<id>.*. Licences are as stated by the providers; check before reuse.
LAYER_META = [
    dict(id="grey_seal_ie", group="seals", service="src.svc.wms", endpoint=VLIZ, layer="Emodnetbio:grey_seal",
         links=[("link.getcaps", caps(VLIZ)), ("link.dataset_gov_ie", "https://data.gov.ie/dataset/seal-distribution")]),
    dict(id="seagrass_poly", group="seagrass", service="src.svc.wms", endpoint=EMOD, layer="seagrass_eov_poly_2025",
         links=[("link.getcaps", caps(EMOD)),
                ("link.metadata", "https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5"),
                ("link.databox", "https://emodnet.ec.europa.eu/en/seabed-habitats-databox")]),
    dict(id="seagrass_pts", group="seagrass", service="src.svc.wms", endpoint=EMOD, layer="seagrass_eov_points_2025",
         links=[("link.getcaps", caps(EMOD)),
                ("link.metadata", "https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5")]),
    dict(id="ospar_hab", group="seagrass", service="src.svc.wms", endpoint=EMOD, layer="ospar2020_poly",
         links=[("link.getcaps", caps(EMOD)),
                ("link.ospar_zostera", "https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds")]),
    dict(id="euseamap", group="benthos", service="src.svc.wms", endpoint=EMOD, layer="eusm2025_eunis2019_full",
         links=[("link.getcaps", caps(EMOD)), ("link.databox", "https://emodnet.ec.europa.eu/en/seabed-habitats-databox"),
                ("link.confidence", "https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf")]),
    dict(id="benthos", group="benthos", service="src.svc.wms", endpoint=VLIZ, layer="Emodnetbio:benthos_europe",
         links=[("link.getcaps", caps(VLIZ)), ("link.emodnet_bio", "https://emodnet.ec.europa.eu/biology"),
                ("link.erddap6648", "https://erddap.emodnet.eu/erddap/griddap/biology_6648_Benthos_NorthSea-BalticSea_7eb9_d3ea_6c8d.html")]),
    dict(id="gsw", group="freshwater", service="src.svc.xyz",
         endpoint="https://storage.googleapis.com/global-surface-water/tiles2021/occurrence/{z}/{x}/{y}.png", layer="occurrence",
         links=[("link.gsw_explorer", "https://global-surface-water.appspot.com/"), ("link.paper", "https://doi.org/10.1038/nature20584")]),
    dict(id="clc", group="connect", service="src.svc.arcgis", endpoint=EEA_CLC, layer="0", unverified=True,
         links=[("link.getcaps", caps(EEA_CLC)), ("link.clc_product", "https://land.copernicus.eu/en/products/corine-land-cover")]),
    dict(id="n2k", group="connect", service="src.svc.arcgis", endpoint=EEA_N2K, layer="0", unverified=True,
         links=[("link.getcaps", caps(EEA_N2K)), ("link.n2k_viewer", "https://natura2000.eea.europa.eu/")]),
    dict(id="obis", group="obis", service="src.svc.rest",
         endpoint="https://api.obis.org/v3/occurrence/grid/{precision}?scientificname=…&startdate=…&geometry=POLYGON(…)",
         layer_key="src.obis.params",
         links=[("link.obis_docs", "https://api.obis.org/"),
                ("link.obis_example", "https://api.obis.org/v3/occurrence/grid/3?scientificname=Phoca%20vitulina&geometry=POLYGON((-32%2025,45%2025,45%2082,-32%2082,-32%2025))")]),
    dict(id="ospar_regions", group="units", service="src.svc.wms", endpoint=VLIZ, layer="MarineRegions:ospar_regions",
         links=[("link.getcaps", caps(VLIZ)), ("link.marineregions", "https://www.marineregions.org/")]),
    dict(id="eez", group="units", service="src.svc.wms", endpoint=VLIZ, layer="MarineRegions:eez",
         links=[("link.getcaps", caps(VLIZ)), ("link.download", "https://www.marineregions.org/downloads.php")]),
]
BASEMAP_META = [
    ("basemap.ocean", "https://server.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Base/MapServer", "src.attr.ocean"),
    ("basemap.light", "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer", "src.attr.light"),
    ("basemap.osm", "https://tile.openstreetmap.org/{z}/{x}/{y}.png", "src.attr.osm"),
]


def link(url, text_html=None):
    u = html.escape(url, quote=True)
    return f'<a href="{u}" target="_blank" rel="noopener">{text_html or html.escape(url)}</a>'


def render_sources():
    rows = []
    for m in LAYER_META:
        i = m["id"]
        endpoint = html.escape(m["endpoint"]) if "{" in m["endpoint"] else link(m["endpoint"])
        links = "<br>".join(link(u, T(k)) for k, u in m["links"])
        if "layer_key" in m:
            lname = T(m["layer_key"])
        else:
            lname = f"<code>{html.escape(m['layer'])}</code>" + (f" <span class=\"muted\">({T('notverified')})</span>" if m.get("unverified") else "")
        rows.append(
            f'<tr id="src-{i}"><td><b>{T(f"layer.{i}.title")}</b><br><span class="muted">{T("group." + m["group"])}</span></td>'
            f'<td>{T(f"layer.{i}.dataset")}</td><td>{T(f"layer.{i}.provider")}</td><td>{T(m["service"])}</td>'
            f'<td><code class="url">{endpoint}</code></td><td>{lname}</td>'
            f'<td>{links}</td><td>{T(f"layer.{i}.licence")}</td><td>{T(f"layer.{i}.coverage")}</td></tr>')
    base = "".join(f"<tr><td>{T(n)}</td><td><code class=\"url\">{link(u) if '{' not in u else html.escape(u)}</code></td><td>{T(a)}</td></tr>"
                   for n, u, a in BASEMAP_META)
    heads = "".join(f"<th>{T('src.col.' + c)}</th>" for c in
                    ["layer", "dataset", "provider", "service", "endpoint", "layername", "links", "licence", "coverage"])
    return f"""<section class="sources" id="map-layer-sources">
  <h2>{T('src.heading')}</h2>
  <p class="note intro">{T('src.intro', olv=OL_VERSION)}</p>
  <div class="table-wrap"><table>
    <thead><tr>{heads}</tr></thead>
    <tbody>{''.join(rows)}</tbody></table></div>
  <h3>{T('src.basemaps')}</h3>
  <div class="table-wrap"><table class="narrow"><thead><tr><th>{T('src.col.basemap')}</th><th>{T('src.col.bservice')}</th><th>{T('src.col.attribution')}</th></tr></thead><tbody>{base}</tbody></table></div>
</section>"""


# ---------------------------------------------------------------- map viewer script
LAYERS_JS = r"""
const EMOD = 'https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms';
const VLIZ = 'https://geo.vliz.be/geoserver/wms';
const EEA_N2K = 'https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer';
const EEA_CLC = 'https://image.discomap.eea.europa.eu/arcgis/services/Corine/CLC2018_WM/MapServer/WMSServer';

// Titles and notes come from I18N: layer.<id>.title / layer.<id>.note
const WMS_LAYERS = [
  {id:'ospar_regions', group:'units', url:VLIZ, layer:'MarineRegions:ospar_regions', opacity:0.55},
  {id:'eez', group:'units', url:VLIZ, layer:'MarineRegions:eez', opacity:0.35},
  {id:'grey_seal_ie', group:'seals', url:VLIZ, layer:'Emodnetbio:grey_seal', opacity:0.8},
  {id:'seagrass_poly', group:'seagrass', url:EMOD, layer:'seagrass_eov_poly_2025', opacity:0.9},
  {id:'seagrass_pts', group:'seagrass', url:EMOD, layer:'seagrass_eov_points_2025', opacity:0.9},
  {id:'ospar_hab', group:'seagrass', url:EMOD, layer:'ospar2020_poly', opacity:0.8},
  {id:'euseamap', group:'benthos', url:EMOD, layer:'eusm2025_eunis2019_full', opacity:0.6},
  {id:'benthos', group:'benthos', url:VLIZ, layer:'Emodnetbio:benthos_europe', opacity:0.85},
  {id:'n2k', group:'connect', url:EEA_N2K, layer:'0', opacity:0.6},
  {id:'clc', group:'connect', url:EEA_CLC, layer:'0', opacity:0.55},
];
const XYZ_LAYERS = [
  {id:'gsw', group:'freshwater', opacity:0.85,
   url:'https://storage.googleapis.com/global-surface-water/tiles2021/occurrence/{z}/{x}/{y}.png',
   attributions:'JRC Global Surface Water (Pekel et al. 2016)'},
];
const OBIS_TAXA = ['Phoca vitulina','Halichoerus grypus','Pusa hispida','Monachus monachus','Phocoena phocoena','Tursiops truncatus',
                   'Zostera marina','Zostera noltei','Posidonia oceanica','Cymodocea nodosa','Mammalia'];
const PRESETS = {
  seals:     {on:['ospar_regions','grey_seal_ie','obis'], taxon:'Phoca vitulina', center:[2,56], zoom:4.3},
  seagrass:  {on:['seagrass_poly','seagrass_pts','ospar_hab','obis'], taxon:'Zostera marina', center:[5,48], zoom:3.8},
  benthos:   {on:['euseamap','benthos'], center:[5,55], zoom:4},
  freshwater:{on:['gsw'], center:[10,50], zoom:4},
  connect:   {on:['clc','n2k'], center:[10,50], zoom:4},
  gaps:      {on:['ospar_regions','obis'], taxon:'Mammalia', palette:'gap', precision:3, center:[8,52], zoom:3.5},
};
"""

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
// P: plain text in the first selected language (for <option>, title and alt attributes)
function P(key, p){ L = shown()[0]; return fill(I18N[L][key] ?? I18N.en[key], p); }
function num(x){ return l => x.toLocaleString(NUM_LOCALE[l]); }

function relabel(){
  document.querySelectorAll('option[data-i18n]').forEach(o=>{ o.textContent = P(o.dataset.i18n); });
  document.querySelectorAll('option[data-taxon]').forEach(o=>{
    const s = o.dataset.taxon; o.textContent = s==='Mammalia' ? P('taxon.Mammalia') : `${s} — ${P('taxon.'+s)}`;
  });
  document.querySelectorAll('[data-i18n-title]').forEach(e=>{ e.title = P(e.dataset.i18nTitle); });
  document.querySelectorAll('img.legend[data-layer-id]').forEach(e=>{ e.alt = P('layer.'+e.dataset.layerId+'.title'); });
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
  try{ localStorage.setItem('bmd-ebv-lang', ls.join(' ')); }catch(e){}
  const u = new URL(location.href); u.searchParams.set('lang', ls.join('-')); history.replaceState(null, '', u);
  relabel();
}
"""

APP_JS = r"""
const {Map, View, Overlay} = ol;
const fromLonLat = ol.proj.fromLonLat;
const layers = {};

const basemaps = {
  ocean: new ol.layer.Tile({source: new ol.source.XYZ({
    url:'https://server.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{z}/{y}/{x}',
    attributions:'Esri, GEBCO, NOAA, National Geographic, DeLorme, HERE, Geonames.org', maxZoom:13, crossOrigin:'anonymous'})}),
  osm: new ol.layer.Tile({source: new ol.source.OSM(), visible:false}),
  light: new ol.layer.Tile({visible:false, source: new ol.source.XYZ({
    url:'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    attributions:'Esri, HERE, Garmin, OpenStreetMap contributors', maxZoom:16})}),
};

const statusKey = {};
function setStatus(id, state, key, p){
  const el = document.querySelector(`[data-status="${id}"]`);
  if(!el) return;
  el.className = 'status ' + state;
  statusKey[id] = [key, p];
  el.dataset.i18nTitle = key;
  el.title = P(key, p);
}

function watchSource(id, source, kind){
  let pending = 0, errors = 0;
  source.on(kind+'loadstart', ()=>{pending++; setStatus(id,'loading','status.loading');});
  source.on(kind+'loadend', ()=>{pending--; if(pending<=0) setStatus(id, errors?'error':'ok', errors?'status.partial':'status.loaded');});
  source.on(kind+'loaderror', ()=>{pending--; errors++; setStatus(id,'error','status.error');});
}

WMS_LAYERS.forEach(d=>{
  const source = new ol.source.TileWMS({url:d.url, params:{LAYERS:d.layer, TILED:true, TRANSPARENT:true, FORMAT:'image/png'},
                                        transition:0, crossOrigin:null});
  watchSource(d.id, source, 'tile');
  layers[d.id] = new ol.layer.Tile({source, opacity:d.opacity, visible:false});
  d.kind = 'wms';
});
XYZ_LAYERS.forEach(d=>{
  const source = new ol.source.XYZ({url:d.url, attributions:d.attributions, maxZoom:10});
  watchSource(d.id, source, 'tile');
  layers[d.id] = new ol.layer.Tile({source, opacity:d.opacity, visible:false});
  d.kind = 'xyz';
});

// ---- OBIS occurrence grid (vector, fetched on demand) ----
const EUROPE_WKT = 'POLYGON((-32 25,45 25,45 82,-32 82,-32 25))';
const obisSource = new ol.source.Vector();
const obisState = {taxon:'Phoca vitulina', precision:4, since:'', palette:'rec', max:1};
const PAL = {
  rec:['#fde725','#7ad151','#22a884','#2a788e','#414487','#440154'],
  gap:['#b2182b','#ef8a62','#fddbc7','#d1e5f0','#67a9cf','#2166ac'],
};
function cellColor(n){
  const t = Math.log10(n+1)/Math.log10(obisState.max+1);
  const p = PAL[obisState.palette];
  return p[Math.min(p.length-1, Math.floor(t*p.length))];
}
const obisLayer = new ol.layer.Vector({source:obisSource, visible:false, opacity:0.75,
  style: f => new ol.style.Style({fill:new ol.style.Fill({color:cellColor(f.get('n'))}),
                                  stroke:new ol.style.Stroke({color:'rgba(255,255,255,0.35)', width:0.5})})});
layers.obis = obisLayer;

async function loadObis(){
  if(!obisLayer.getVisible()) return;
  setStatus('obis','loading','status.obis_loading');
  const q = new URLSearchParams({geometry:EUROPE_WKT});
  if(obisState.taxon === 'Mammalia') q.set('taxonid','1837'); else q.set('scientificname', obisState.taxon);
  if(obisState.since) q.set('startdate', obisState.since+'-01-01');
  const url = `https://api.obis.org/v3/occurrence/grid/${obisState.precision}?${q}`;
  const summary = document.getElementById('obis-summary');
  try{
    const r = await fetch(url);
    if(!r.ok) throw new Error(r.status);
    const gj = await r.json();
    const feats = new ol.format.GeoJSON().readFeatures(gj, {featureProjection:'EPSG:3857'});
    obisState.max = Math.max(1, ...feats.map(f=>f.get('n')));
    obisSource.clear(); obisSource.addFeatures(feats);
    const total = feats.reduce((a,f)=>a+f.get('n'),0);
    summary.innerHTML = T('obis.summary', {total:num(total), cells:num(feats.length), max:num(obisState.max)});
    drawObisLegend();
    setStatus('obis','ok','status.obis_ok', {cells:String(feats.length)});
  }catch(e){
    setStatus('obis','error','status.obis_error');
    summary.innerHTML = T('obis.failed');
  }
}
function drawObisLegend(){
  const p = PAL[obisState.palette];
  document.getElementById('obis-legend').innerHTML = `<div class="ramp">${p.map(c=>`<span style="background:${c}"></span>`).join('')}</div>
    <div class="ramp-labels"><span>1</span><span>${T(obisState.palette==='gap'?'obis.legend_gap':'obis.legend_rec')}</span><span>${obisState.max.toLocaleString()}</span></div>`;
}

// ---- Map ----
const map = new Map({
  target:'map',
  layers:[basemaps.ocean, basemaps.osm, basemaps.light,
          ...XYZ_LAYERS.map(d=>layers[d.id]), ...WMS_LAYERS.filter(d=>['clc','euseamap'].includes(d.id)).map(d=>layers[d.id]),
          ...WMS_LAYERS.filter(d=>!['clc','euseamap'].includes(d.id)).map(d=>layers[d.id]), obisLayer],
  view:new View({center:fromLonLat([8,54]), zoom:4, minZoom:2, maxZoom:14}),
  controls: ol.control.defaults.defaults().extend([new ol.control.ScaleLine(), new ol.control.FullScreen()]),
});

// ---- Layer panel ----
const ALL = [...WMS_LAYERS, ...XYZ_LAYERS, {id:'obis', group:'obis', kind:'obis', opacity:0.75}];
const GROUP_ORDER = ['seals','seagrass','benthos','freshwater','connect','obis','units'];

function legendUrl(d){
  if(d.kind!=='wms') return null;
  if(d.url.includes('arcgis')) return `${d.url}?request=GetLegendGraphic&version=1.3.0&format=image/png&layer=${d.layer}`;
  return `${d.url}?service=WMS&version=1.3.0&request=GetLegendGraphic&format=image/png&layer=${encodeURIComponent(d.layer)}&LEGEND_OPTIONS=fontAntiAliasing:true;fontSize:10`;
}

function buildPanel(){
  const box = document.getElementById('layer-list');
  GROUP_ORDER.forEach(g=>{
    const items = ALL.filter(d=>d.group===g);
    if(!items.length) return;
    const sec = document.createElement('fieldset');
    sec.innerHTML = `<legend>${T('group.'+g)}</legend>`;
    items.forEach(d=>{
      const row = document.createElement('div');
      row.className = 'layer-row';
      const lg = legendUrl(d);
      row.innerHTML = `
        <label><input type="checkbox" data-layer="${d.id}"> <span class="status idle" data-status="${d.id}"></span> <span class="lt">${T('layer.'+d.id+'.title')}</span></label>
        <div class="layer-extra" hidden>
          <p class="note">${T('layer.'+d.id+'.note')} <a href="#src-${d.id}" class="bi-inline">${T('panel.source_details')}</a></p>
          <label class="opacity"><span class="bi-inline">${T('panel.opacity')}</span> <input type="range" min="0" max="1" step="0.05" value="${d.opacity}" data-opacity="${d.id}"></label>
          ${d.id==='obis' ? `
            <div class="obis-controls">
              <label><span class="bi-inline">${T('obis.taxon')}</span> <select id="obis-taxon">${OBIS_TAXA.map(s=>`<option value="${s}" data-taxon="${s}"></option>`).join('')}</select></label>
              <label><span class="bi-inline">${T('obis.grid')}</span> <select id="obis-precision"><option value="3" data-i18n="obis.grid3"></option><option value="4" data-i18n="obis.grid4" selected></option><option value="5" data-i18n="obis.grid5"></option></select></label>
              <label><span class="bi-inline">${T('obis.since')}</span> <select id="obis-since"><option value="" data-i18n="obis.allyears"></option><option>1990</option><option>2000</option><option>2010</option><option>2018</option></select></label>
              <label><span class="bi-inline">${T('obis.colour')}</span> <select id="obis-palette"><option value="rec" data-i18n="obis.pal_rec"></option><option value="gap" data-i18n="obis.pal_gap"></option></select></label>
              <div id="obis-legend"></div><p id="obis-summary" class="note"></p>
            </div>` : (lg ? `<img class="legend" data-layer-id="${d.id}" alt="" loading="lazy" src="${lg}" onerror="this.remove()">` : '')}
        </div>`;
      sec.appendChild(row);
    });
    box.appendChild(sec);
  });
  box.addEventListener('change', e=>{
    const id = e.target.dataset.layer;
    if(id){ setVisible(id, e.target.checked); }
  });
  box.addEventListener('input', e=>{
    const id = e.target.dataset.opacity;
    if(id) layers[id].setOpacity(+e.target.value);
  });
  document.getElementById('obis-taxon').onchange = e=>{obisState.taxon=e.target.value; loadObis();};
  document.getElementById('obis-precision').onchange = e=>{obisState.precision=+e.target.value; loadObis();};
  document.getElementById('obis-since').onchange = e=>{obisState.since=e.target.value; loadObis();};
  document.getElementById('obis-palette').onchange = e=>{obisState.palette=e.target.value; obisLayer.changed(); drawObisLegend();};
}

function setVisible(id, on){
  layers[id].setVisible(on);
  const cb = document.querySelector(`[data-layer="${id}"]`);
  if(cb){ cb.checked = on; cb.closest('.layer-row').querySelector('.layer-extra').hidden = !on; }
  if(!on) setStatus(id,'idle','status.off');
  if(id==='obis' && on) loadObis();
}

function applyPreset(key){
  const p = PRESETS[key];
  document.querySelectorAll('.preset').forEach(b=>b.setAttribute('aria-pressed', b.dataset.preset===key));
  if(p.taxon){ obisState.taxon = p.taxon; document.getElementById('obis-taxon').value = p.taxon; }
  obisState.palette = p.palette || 'rec'; document.getElementById('obis-palette').value = obisState.palette;
  obisState.precision = p.precision || 4; document.getElementById('obis-precision').value = String(obisState.precision);
  Object.keys(layers).forEach(id=>setVisible(id, p.on.includes(id)));
  map.getView().animate({center:fromLonLat(p.center), zoom:p.zoom, duration:600});
  document.getElementById('preset-text').innerHTML = `<p>${T('presettext.'+key)}</p>`;
}

// ---- Basemap switch ----
document.getElementById('basemap').onchange = e=>{
  Object.entries(basemaps).forEach(([k,l])=>l.setVisible(k===e.target.value));
};

// ---- Popup: OBIS cell count + WMS GetFeatureInfo ----
const popupEl = document.getElementById('popup');
const popup = new Overlay({element:popupEl, autoPan:{animation:{duration:200}}});
map.addOverlay(popup);
document.getElementById('popup-close').onclick = ()=>{popup.setPosition(undefined); return false;};

map.on('singleclick', async evt=>{
  const parts = [];
  map.forEachFeatureAtPixel(evt.pixel, f=>{
    if(f.get('n')===undefined) return;
    const taxon = obisState.taxon==='Mammalia' ? (l=>I18N[l]['obis.allmammals']) : `<i>${obisState.taxon}</i>`;
    parts.push(`<b class="bi-inline">OBIS</b> ${T('obis.popup', {taxon, n:num(f.get('n'))})}`);
  }, {layerFilter:l=>l===obisLayer});
  const view = map.getView();
  const queries = WMS_LAYERS.filter(d=>layers[d.id].getVisible() && !d.url.includes('arcgis')).map(async d=>{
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
  popup.setPosition(evt.coordinate);
  const content = document.getElementById('popup-content');
  content.innerHTML = parts.length ? parts.join('<hr>') : `<i>${T('popup.querying')}</i>`;
  await Promise.all(queries);
  content.innerHTML = parts.length ? parts.join('<hr>') : `<i>${T('popup.none')}</i>`;
});

document.getElementById('panel-toggle').onclick = ()=>{
  const p = document.getElementById('panel'); const open = p.classList.toggle('open');
  document.getElementById('panel-toggle').setAttribute('aria-expanded', open);
};

// ---- Language ----
document.getElementById('lang-select').onchange = e=>setLang(e.target.value);
(function initLang(){
  let mode = new URL(location.href).searchParams.get('lang');
  if(mode) mode = mode.replace(/[-+_,]/g,' ');
  if(!mode){ try{ mode = localStorage.getItem('bmd-ebv-lang'); }catch(e){} }
  setLang(mode || 'en');
})();

buildPanel();
relabel();
document.querySelectorAll('.preset').forEach(b=>b.onclick=()=>applyPreset(b.dataset.preset));
applyPreset('seals');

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
"""

# ---------------------------------------------------------------- styles
CSS = r"""
:root{--ink:#14213d;--muted:#5b6478;--line:#d9dee8;--bg:#f6f8fb;--card:#fff;--accent:#0b6e8a;--accent2:#e07a2f;--second:#7a4b14;}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}
[lang="zh-Hans"]{font-family:system-ui,"Microsoft YaHei","PingFang SC","Noto Sans SC","Segoe UI",sans-serif;line-height:1.75}

/* language visibility: html[data-lang] lists the shown languages, html[data-second] the second one */
html:not([data-lang~="en"]) [data-l="en"], html:not([data-lang~="nl"]) [data-l="nl"], html:not([data-lang~="zh"]) [data-l="zh"]{display:none !important}
html.bi [data-l]{display:block}
html.bi .bi-inline [data-l], html.bi .preset [data-l], html.bi nav.toc [data-l], html.bi legend [data-l]{display:inline}
html.bi .bi-inline [data-l]+[data-l]::before, html.bi .preset [data-l]+[data-l]::before, html.bi legend [data-l]+[data-l]::before{content:" / ";color:inherit;opacity:.6}
html.bi nav.toc [data-l]+[data-l]{display:block;font-size:.85em}
html[data-second="nl"] [data-l="nl"], html[data-second="zh"] [data-l="zh"]{color:var(--second)}
html.bi article p>[data-l]+[data-l], html.bi article li>[data-l]+[data-l], html.bi #preset-text p>[data-l]+[data-l], html.bi section.sources p.intro>[data-l]+[data-l]{margin-top:.35em;padding-left:.8em;border-left:3px solid #ead7bf}
html.bi article h2>[data-l]+[data-l], html.bi article h3>[data-l]+[data-l], html.bi section.sources h2>[data-l]+[data-l], html.bi header.hero h1>[data-l]+[data-l]{font-size:.72em;font-weight:600;margin-top:2px}
html.bi header.hero [data-l]+[data-l]{color:#ffe3bf}
html.bi td>[data-l]+[data-l], html.bi th>[data-l]+[data-l], html.bi td [data-l]+[data-l]{margin-top:4px}
html.bi .layer-row .lt [data-l]+[data-l]{font-size:.92em}
html.bi .note [data-l]+[data-l]{margin-top:2px}
html.bi .ramp-labels [data-l]{display:block;text-align:center}
html.bi .preset{padding:5px 12px}

header.hero{background:linear-gradient(120deg,#0b3954,#0b6e8a);color:#fff;padding:28px 24px 22px}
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
.layout{display:grid;grid-template-columns:220px minmax(0,1fr);gap:20px;max-width:1480px;margin:0 auto;padding:0 16px}
nav.toc{position:sticky;top:16px;align-self:start;max-height:calc(100vh - 32px);overflow:auto;margin-top:20px;background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 0}
nav.toc .toc-title{font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);padding:2px 16px 6px}
nav.toc a{display:block;padding:6px 16px;border-left:3px solid transparent;color:var(--muted);text-decoration:none;font-size:.88rem;line-height:1.35}
nav.toc a:hover{color:var(--accent);background:#f2f6fa}
nav.toc a.active{color:var(--accent);border-left-color:var(--accent);font-weight:600;background:#eef5f8}
main{min-width:0}
section.map-section{margin:20px 0}
section.map-section h2{margin:0 0 6px}
.presets{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.preset{border:1px solid var(--accent);background:#fff;color:var(--accent);border-radius:999px;padding:6px 14px;font:inherit;font-size:.9rem;cursor:pointer}
.preset[aria-pressed="true"]{background:var(--accent);color:#fff}
.preset[aria-pressed="true"] [data-l]{color:#fff !important}
#preset-text{background:var(--card);border-left:4px solid var(--accent2);padding:8px 14px;margin:0 0 12px;font-size:.93rem;border-radius:4px}
#preset-text p{margin:4px 0}
.map-shell{display:flex;gap:12px;height:72vh;min-height:460px}
.map-area{position:relative;flex:1;min-width:0;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#cfe3ee}
#map{position:absolute;inset:0}
#panel{flex:none;width:330px;background:#fff;border:1px solid var(--line);border-radius:8px;overflow:auto;padding:10px 12px;font-size:.88rem}
html.bi #panel{width:360px}
#panel h3{margin:4px 0 8px;font-size:1rem}
#panel fieldset{border:none;border-top:1px solid var(--line);margin:6px 0 0;padding:6px 0 2px}
#panel legend{font-weight:600;color:var(--accent);padding:0 4px 0 0;font-size:.82rem;text-transform:uppercase;letter-spacing:.03em}
.layer-row{margin:3px 0 6px}
.layer-row>label{cursor:pointer;display:flex;gap:6px;align-items:flex-start;line-height:1.35}
.layer-row input[type=checkbox]{margin-top:3px}
.layer-extra{margin:4px 0 6px 22px}
.note{color:var(--muted);font-size:.8rem;margin:2px 0 4px;line-height:1.4}
.opacity{display:flex;align-items:center;gap:6px;font-size:.8rem;color:var(--muted)}
.opacity input{flex:1}
img.legend{max-width:100%;max-height:220px;display:block;margin-top:4px}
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
.ol-popup{position:absolute;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.25);padding:10px 12px;border-radius:8px;bottom:12px;left:-50px;min-width:240px;max-width:340px;max-height:300px;overflow:auto;font-size:.82rem}
.ol-popup table{border-collapse:collapse;width:100%;min-width:0;margin-top:4px;font-size:.8rem}.ol-popup th,.ol-popup td{border:none;padding:1px 4px}.ol-popup th{text-align:left;color:var(--muted);font-weight:500;padding-right:6px;vertical-align:top}
.ol-popup hr{border:none;border-top:1px solid var(--line)}
#popup-close{position:absolute;top:4px;right:8px;text-decoration:none;color:var(--muted);font-size:1.1rem}
.disclaimer{font-size:.8rem;color:var(--muted);margin-top:8px}
article{margin:10px 0 60px}
article .card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 28px 20px}
article h2{border-bottom:2px solid var(--line);padding-bottom:4px;margin-top:34px;scroll-margin-top:16px}
article h3{margin-top:24px;scroll-margin-top:16px;color:var(--accent)}
article a{color:var(--accent);overflow-wrap:anywhere}
article li{margin:4px 0}
.table-wrap{overflow-x:auto;margin:14px 0}
table{border-collapse:collapse;font-size:.85rem;min-width:900px}
html.bi article table{min-width:1200px}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
thead th{background:#eef3f8}
code{background:#eef1f5;padding:1px 4px;border-radius:3px;font-size:.88em}
section.sources{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 28px 18px;margin:20px 0}
section.sources h2{scroll-margin-top:16px;border-bottom:2px solid var(--line);padding-bottom:4px}
section.sources table{min-width:1100px;font-size:.8rem}
html.bi section.sources table{min-width:1400px}
section.sources table.narrow{min-width:600px}
section.sources tr:target{background:#fff6e0}
section.sources tr{scroll-margin-top:60px}
section.sources p.intro{font-size:.9rem}
code.url{overflow-wrap:anywhere;word-break:break-all;font-size:.78rem}
.muted{color:var(--muted);font-size:.78rem}
.note a{color:var(--accent)}
footer{text-align:center;color:var(--muted);font-size:.8rem;padding:20px}
@media (max-width:980px){
  .layout{display:block;padding:0}
  nav.toc{position:sticky;top:0;z-index:20;margin:0;max-height:none;border-radius:0;border-width:0 0 1px;padding:0;white-space:nowrap;overflow-x:auto}
  nav.toc .toc-title{display:none}
  nav.toc a{display:inline-block;border-left:none;border-bottom:3px solid transparent;padding:10px;vertical-align:top}
  nav.toc a.active{border-bottom-color:var(--accent);background:none}
  main{padding:0 16px}
  article h2,article h3,section.map-section{scroll-margin-top:50px}
}
@media (max-width:820px){
  .map-shell{flex-direction:column;height:auto;min-height:0}
  .map-area{height:65vh;min-height:360px;flex:none}
  #panel, html.bi #panel{width:auto;max-height:none}
  #panel:not(.open) .panel-body{display:none}
  #panel-toggle{display:block;width:100%;border:none;background:var(--accent);color:#fff;font:inherit;padding:8px;border-radius:8px;margin-bottom:8px;cursor:pointer}
  #panel-toggle [data-l]{color:#fff !important}
  article .card{padding:6px 14px 16px}
  .lang-box{max-width:none;width:100%}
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
<nav class="toc" aria-label="Contents"><div class="toc-title">%%TOC_TITLE%%</div><a href="#map-viewer">%%TOC_MAP%%</a><a href="#map-layer-sources">%%TOC_SOURCES%%</a>%%TOC%%</nav>
<main>
<section class="map-section" id="map-viewer">
  <h2>%%MAP_HEADING%%</h2>
  <p class="note" style="font-size:.9rem">%%MAP_INTRO%%</p>
  <div class="presets" role="group">%%PRESETS%%</div>
  <div id="preset-text"></div>
  <div class="map-shell">
    <div class="map-area"><div id="map"></div></div>
    <div id="panel">
      <button id="panel-toggle" aria-expanded="false" aria-controls="panel-body">%%PANEL_TOGGLE%%</button>
      <div class="panel-body" id="panel-body">
      <h3>%%PANEL_HEADING%%</h3>
      <div class="basemap"><label for="basemap" class="bi-inline">%%PANEL_BASEMAP%%</label>
        <select id="basemap"><option value="ocean" data-i18n="basemap.ocean"></option><option value="light" data-i18n="basemap.light"></option><option value="osm" data-i18n="basemap.osm"></option></select></div>
      <div id="layer-list"></div>
      <p class="note">%%PANEL_STATUS%%</p>
      </div>
    </div>
  </div>
  <div id="popup" class="ol-popup"><a href="#" id="popup-close" data-i18n-title="popup.close">×</a><div id="popup-content"></div></div>
  <p class="disclaimer">%%DISCLAIMER%%</p>
</section>
%%SOURCES%%
<article><div class="card">
%%BODY%%
</div></article>
</main>
</div>
<footer>%%FOOTER%%</footer>
<script src="https://cdn.jsdelivr.net/npm/ol@%%OLV%%/dist/ol.js"></script>
<script>
const I18N = %%I18N%%;
const TITLES = %%TITLES%%;
const PAGE_TITLE = %%PAGE_TITLE_JS%%;
%%LAYERS_JS%%
%%I18N_JS%%
%%APP_JS%%</script>
</body>
</html>
"""


def main():
    titles, body, toc = render_report()
    toc_html = "".join(f'<a href="#{sid}">{label}</a>' for sid, label in toc)
    presets = "".join(f'<button class="preset" data-preset="{k}">{T("preset." + k)}</button>'
                      for k in ["seals", "seagrass", "benthos", "freshwater", "connect", "gaps"])
    modes = "".join(f'<option value="{v}">{html.escape(lbl)}</option>' for v, lbl in MODES)
    js_ui = {l: UI[l] for l in LANGS}
    rep = {
        "TITLE_TEXT": html.escape(DST.name),  # tab title = file name
        "PAGE_TITLE_JS": json.dumps(DST.name),
        "OLV": OL_VERSION, "CSS": expand_css(CSS), "BASE": BASE,
        "TITLE": spans({l: html.escape(titles[l]) for l in LANGS}),
        "LEAD": T("hero.lead"), "META": T("hero.meta"),
        "LANG_LABEL": T("lang.label"), "MODES": modes, "LANG_NOTE": T("lang.note"),
        "TOC_TITLE": T("toc.title"), "TOC_MAP": T("toc.map"), "TOC_SOURCES": T("toc.sources"), "TOC": toc_html,
        "MAP_HEADING": T("map.heading"), "MAP_INTRO": T("map.intro"), "PRESETS": presets,
        "PANEL_TOGGLE": T("panel.toggle"), "PANEL_HEADING": T("panel.heading"), "PANEL_BASEMAP": T("panel.basemap"),
        "PANEL_STATUS": T("panel.status"), "DISCLAIMER": T("map.disclaimer"),
        "SOURCES": render_sources(), "BODY": body, "FOOTER": T("footer", olv=OL_VERSION),
        "I18N": json.dumps(js_ui, ensure_ascii=False).replace("</", "<\\/"),
        "TITLES": json.dumps(titles, ensure_ascii=False).replace("</", "<\\/"),
        "LAYERS_JS": LAYERS_JS, "I18N_JS": I18N_JS, "APP_JS": APP_JS,
    }
    page = re.sub(r"%%([A-Z0-9_]+)%%", lambda m: rep[m.group(1)], TEMPLATE)
    DST.write_text(page, encoding="utf-8")
    print(f"Wrote {DST} ({len(page):,} bytes)")


if __name__ == "__main__":
    main()
