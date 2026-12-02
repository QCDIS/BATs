import { chromium } from 'playwright';
// Usage (needs `npm i playwright` and Google Chrome): node DOCS-marine_natura2000_extents_summary-verify.mjs [outDir]
// Requires internet access (Leaflet CDN, OSM tiles, ArcGIS Natura 2000 service).
import { mkdirSync } from 'node:fs';
import path from 'node:path';
const base = new URL('./DOCS-marine_natura2000_extents_summary.html', import.meta.url).href;
const outDir = process.argv[2] || '.';
mkdirSync(outDir, { recursive: true });
const shot = name => path.join(outDir, name);
const browser = await chromium.launch({ channel: 'chrome' });
const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  — ' + detail : ''}`); };

async function open(query = '', viewport = { width: 1280, height: 900 }, initScript) {
  const page = await browser.newPage({ viewport });
  page.errs = [];
  page.on('pageerror', e => page.errs.push(e.message));
  page.on('console', m => { if (m.type() === 'error') page.errs.push(m.text()); });
  if (initScript) await page.addInitScript(initScript);
  await page.goto(base + query);
  await settle(page);
  return page;
}
// Wait until neither layer is loading. Use the page's layerStates when present, since a hidden layer's pill reads "Hidden" while it loads.
const settle = page => page.waitForFunction(() => typeof layerStates === 'object'
  ? Object.values(layerStates).every(s => s.state !== 'loading')
  : !document.querySelector('.layer-status.loading'), null, { timeout: 480000 });
async function setView(page, lat, lon, z) {
  await page.evaluate(([a, b, c]) => { map.setView([a, b], c, { animate: false }); }, [lat, lon, z]);
  await page.waitForTimeout(150);
  await settle(page);
}
const state = page => page.evaluate(() => {
  const b = map.getBounds();
  const pts = sitePoints.getLayers().map(l => l.getLatLng());
  return {
    zoom: map.getZoom(), label: document.querySelector('#map-zoom-status').textContent,
    points: document.querySelector('#points-status').textContent, pointsCls: document.querySelector('#points-status').className,
    polys: document.querySelector('#polygons-status').textContent, polysCls: document.querySelector('#polygons-status').className,
    nPts: pts.length, nPtsInView: pts.filter(p => b.pad(0.05).contains(p)).length,
    nPoly: sitePolygons.getLayers().length, nHab: habitatClusters.getLayers().length,
    polyOnMap: habitatLayer.hasLayer(sitePolygons), clusterOnMap: habitatLayer.hasLayer(habitatClusters),
    clusterIcons: document.querySelectorAll('.marker-cluster').length,
    habClusterIcons: document.querySelectorAll('.habitat-cluster').length,
    svgPaths: document.querySelectorAll('.leaflet-overlay-pane path').length,
    tilesLoaded: document.querySelectorAll('.leaflet-tile-loaded').length,
  };
});

// ---------- 1. initial view ----------
let page = await open();
let s = await state(page);
check('initial view z10 Amsterdam, zoom label matches', s.zoom === 10 && s.label === 'Map zoom z10', s.label);
check('basemap tiles load', s.tilesLoaded > 0, `${s.tilesLoaded} tiles`);
check('site points ready', s.pointsCls.includes('ready') && s.nPts > 0, s.points);
check('detail zoom shows habitat polygons (not clusters)', s.polyOnMap && !s.clusterOnMap && s.nPoly > 0, `${s.nPoly} polygons`);
check('site points inside viewport (sites whose polygon intersects view may have centre outside)', s.nPtsInView/s.nPts > 0.7, `${s.nPtsInView}/${s.nPts}`);
check('no JS errors on load', page.errs.length === 0, page.errs.join(' | '));
await page.locator('.mapwrap').screenshot({ path: shot('map_z10.png') });

// ---------- 2. point vs polygon geometry (longitude sign) ----------
for (const [nm, lat, lon] of [['NL (east)', 52.37, 4.90], ['Brittany/Iroise (west)', 48.3, -4.8], ['Cap de Creus', 42.3, 3.25]]) {
  await setView(page, lat, lon, 9);
  const g = await page.evaluate(() => {
    const polyBySite = {};
    sitePolygons.eachLayer(l => { const c = l.feature.properties.N2KSiteCode; (polyBySite[c] ||= []).push(l.getBounds()); });
    let match = 0, miss = [];
    sitePoints.getLayers().forEach(l => {
      const c = l.feature.properties.N2KSiteCode; const bs = polyBySite[c]; if (!bs) return;
      const ll = l.getLatLng();
      if (bs.some(b => b.pad(0.2).contains(ll))) match++; else miss.push(`${c} pt=${ll.lat.toFixed(2)},${ll.lng.toFixed(2)} poly=${bs[0].getCenter().lat.toFixed(2)},${bs[0].getCenter().lng.toFixed(2)}`);
    });
    return { match, miss: miss.slice(0, 3), nMiss: miss.length, rawLon: sitePoints.getLayers()[0]?.feature.properties.longitude };
  });
  check(`site point lies on its polygon (>=95%) — ${nm}`, g.match > 0 && g.match/(g.match+g.nMiss) >= 0.95, `${g.match} match, ${g.nMiss} miss ${g.miss.join('; ')} (raw longitude field e.g. ${g.rawLon})`);
}

// ---------- 3. zoom transitions ----------
await setView(page, 54, 10, 4);
s = await state(page);
check('z4 Europe: points ready & clustered', s.pointsCls.includes('ready') && s.clusterIcons > 0, `${s.points}, ${s.clusterIcons} cluster icons`);
check('z4: habitats shown as clusters, polygons removed', s.clusterOnMap && !s.polyOnMap && s.nHab > 0 && s.habClusterIcons > 0, `${s.polys}, ${s.habClusterIcons} habitat clusters`);
check('z4 zoom label', s.label === 'Map zoom z4', s.label);
const capped = await page.evaluate(() => document.querySelector('#points-status').textContent);
await page.locator('.mapwrap').screenshot({ path: shot('map_z4.png') });

await setView(page, 52.4, 4.9, 7);
s = await state(page);
check('z7: still clusters below detailZoom 8', s.clusterOnMap && !s.polyOnMap, `${s.polys}`);
await setView(page, 52.4, 4.9, 8);
s = await state(page);
check('z8: switches to polygons, clustering disabled', s.polyOnMap && !s.clusterOnMap && s.clusterIcons === 0 && s.nPoly > 0, `${s.nPoly} polys, ${s.clusterIcons} cluster icons`);
await setView(page, 52.4, 4.9, 7);
s = await state(page);
check('z8→z7: back to clusters, polygons cleared', s.clusterOnMap && !s.polyOnMap && s.nPoly === 0, `${s.nPoly} polys`);
const radii = await page.evaluate(async () => { const r = {}; for (const z of [4, 10, 14]) { map.setZoom(z, { animate: false }); r[z] = sitePointRadius(); } return r; });
check('point radius scales with zoom (3→10 px)', radii[4] === 3 && radii[14] === 10, JSON.stringify(radii));
await setView(page, 52.4, 4.9, 10);

// ---------- 4. layer control toggles ----------
await page.hover('.leaflet-control-layers');
const labels = page.locator('.leaflet-control-layers-overlays label');
check('layer control lists 8 overlays (4 Natura/extent + 4 study areas)', (await labels.count()) === 8, `${await labels.count()}`);
for (let i = 0; i < 8; i++) {
  const lbl = labels.nth(i); const name = (await lbl.textContent()).trim();
  const before = await page.locator('.leaflet-interactive').count();
  await lbl.locator('input').uncheck();
  const off = await page.locator('.leaflet-interactive').count();
  await lbl.locator('input').check();
  const on = await page.locator('.leaflet-interactive').count();
  check(`toggle "${name}" removes and restores features`, off < before && on === before, `${before}→${off}→${on}`);
}
// status pill when layer hidden?
await labels.nth(1).locator('input').uncheck();
const hiddenPill = await page.locator('#polygons-status').getAttribute('class');
check('habitat status pill shows "hidden" when layer is off', hiddenPill.includes('hidden'), hiddenPill);
await setView(page, 52.5, 5.0, 10);
const habOffAfterPan = await page.evaluate(() => map.hasLayer(habitatLayer));
check('hidden habitat layer stays hidden after pan', !habOffAfterPan);
const pillAfterPan = await page.locator('#polygons-status').textContent();
check('hidden pill still says "Hidden" after the reload a pan triggers', pillAfterPan === 'Hidden', pillAfterPan);
await labels.nth(1).locator('input').check();
await settle(page);
const pillBack = await page.locator('#polygons-status').evaluate(e => e.className + ' | ' + e.textContent);
check('re-enabling habitats restores the load status', /ready \| \d+ ready/.test(pillBack), pillBack);
await labels.nth(0).locator('input').uncheck();
const ptsPill = await page.locator('#points-status').textContent();
await labels.nth(0).locator('input').check();
check('sites pill shows "Hidden" when sites layer is off', ptsPill === 'Hidden', ptsPill);
await page.mouse.move(10, 10);

// ---------- 5. popups & highlight ----------
const clicked = await page.evaluate(() => {
  const l = sitePoints.getLayers()[0]; l.fire('click'); l.openPopup();
  const p = document.querySelector('.leaflet-popup-content')?.innerHTML || '';
  return { p, highlighted: l.options.fillColor === '#ffd43b' };
});
check('site popup shows name, code, coords', /<b>.+<\/b>.*·.*\d+\.\d{5}, -?\d+\.\d{5}/.test(clicked.p), clicked.p.replace(/<[^>]+>/g, ' ').slice(0, 120));
check('clicked site is highlighted', clicked.highlighted);
await setView(page, 52.4, 4.9, 10);
const poly = await page.evaluate(() => {
  map.closePopup();
  const l = sitePolygons.getLayers()[0]; if (!l) return { p: 'NO POLYGONS', hl: false, prevRestored: false }; l.fire('click'); l.openPopup();
  const first = sitePoints.getLayers()[0];
  return { p: l.getPopup()?.getElement()?.querySelector('.leaflet-popup-content')?.innerHTML || '', hl: l.options.color === '#ffd43b', prevRestored: first.options.fillColor === '#c46a27' };
});
check('habitat polygon popup shows habitat code', /Habitat:<\/b> \w+/.test(poly.p), poly.p.replace(/<[^>]+>/g, ' ').slice(0, 120));
check('selecting polygon highlights it and restores previous point', poly.hl && poly.prevRestored);
// real mouse click on an extent rectangle edge corner marker
await setView(page, 50, 0, 3);
await page.evaluate(() => { map.closePopup(); });
let box = await page.locator('#map').boundingBox();
const sw = await page.evaluate(() => { const p = map.latLngToContainerPoint([25.6, -37]); return [p.x, p.y]; });
await page.mouse.click(box.x + sw[0], box.y + sw[1]);
const extPopup = await page.locator('.leaflet-popup-content').textContent().catch(() => '');
check('real click on Extent B SW corner opens its popup', /Extent B.*SW corner/.test(extPopup), extPopup);
const neNote = await page.evaluate(() => { let txt = ''; extentA.eachLayer(l => { if (l.getLatLng && l.getLatLng().lat === 89 && l.getLatLng().lng === 47) { l.openPopup(); txt = l.getPopup().getElement().textContent; } }); map.closePopup(); return txt; });
check('Extent A 89°N corner popup explains the Web Mercator 85.05° limit', /Latitude: 89°.*map limit of 85\.05°/.test(neNote), neNote);
const southNote = await page.evaluate(() => { let txt = ''; extentA.eachLayer(l => { if (l.getLatLng && l.getLatLng().lat === 20 && l.getLatLng().lng === -41) { l.openPopup(); txt = l.getPopup().getElement().textContent; } }); map.closePopup(); return txt; });
check('Extent A SW corner popup has no map-limit note', southNote.includes('SW corner') && !southNote.includes('map limit'), southNote);
await page.locator('.mapwrap').screenshot({ path: shot('map_z3_extents.png') });

// ---------- 5b. study areas ----------
await page.evaluate(() => { map.closePopup(); });
const study = await page.evaluate(() => {
  const names = [...document.querySelectorAll('.leaflet-control-layers-overlays label')].map(l => l.textContent.trim()).filter(n => n.startsWith('Study area'));
  const on = studyAreas.map(a => map.hasLayer(a.layer));
  const paths = [...document.querySelectorAll('.leaflet-studyAreas-pane path')];
  const b = Object.fromEntries(studyAreas.map(a => { const x = studyAreaBounds(a); return [a.key, [x.getWest(), x.getSouth(), x.getEast(), x.getNorth()].map(v => +v.toFixed(4))]; }));
  return { names, on, nPaths: paths.length, interactivePaths: paths.filter(p => p.classList.contains('leaflet-interactive')).length, b,
    paneZ: getComputedStyle(document.querySelector('.leaflet-studyAreas-pane')).zIndex };
});
check('4 study-area overlays in layer control', study.names.length === 4, study.names.join(', '));
check('study areas visible by default', study.on.every(Boolean), JSON.stringify(study.on));
check('study-area shapes drawn below Natura overlays and not clickable', study.paneZ === '350' && study.nPaths >= 1 && study.interactivePaths === 0, `z-index ${study.paneZ}, ${study.interactivePaths}/${study.nPaths} interactive`);
const near = (a, b) => a.every((v, i) => Math.abs(v - b[i]) < 0.01);
check('Iroise bounds = habitat diversity BAT AOI', near(study.b.iroise, [-5.25, 48.30, -4.95, 48.50]), JSON.stringify(study.b.iroise));
check('North Sea bounds = REF_NORTHSEA', near(study.b.northsea, [-4, 51, 9, 61]), JSON.stringify(study.b.northsea));
check('Dogger Bank bounds = NL2008001 ∪ DE1003301 envelopes from aois.csv', near(study.b.dogger, [2.7633, 54.3789, 4.6999, 55.8101]), JSON.stringify(study.b.dogger));
check('Cap de Creus bounds = ESZZ16001 envelope from aois.csv', near(study.b.capdecreus, [3.1746, 42.2340, 3.5998, 42.6215]), JSON.stringify(study.b.capdecreus));
// N2K features under the North Sea box (default Amsterdam view) still receive real clicks
await setView(page, 52.4, 4.9, 10);
const hit = await page.evaluate(() => {
  const l = sitePoints.getLayers().find(x => map.getBounds().pad(-0.1).contains(x.getLatLng()));
  if (!l) return null; const p = map.latLngToContainerPoint(l.getLatLng()); return { x: p.x, y: p.y, code: l.feature.properties.N2KSiteCode };
});
if (hit) {
  const box0 = await page.locator('#map').boundingBox();
  await page.mouse.click(box0.x + hit.x, box0.y + hit.y);
  const txt = await page.locator('.leaflet-popup-content').last().textContent().catch(() => '');
  check('site inside the North Sea study box still opens its popup on a real click', txt.includes(hit.code), txt.slice(0, 80));
} else check('site inside the North Sea study box still opens its popup on a real click', false, 'no site point in view');
await page.evaluate(() => { map.closePopup(); });
// "Show on map" buttons
for (const [key, expectName] of [['dogger', 'Dogger Bank'], ['capdecreus', 'Cap de Creus'], ['iroise', 'Iroise Sea'], ['northsea', 'North Sea']]) {
  if (key === 'dogger') await page.evaluate(() => { map.removeLayer(studyAreas.find(a => a.key === 'dogger').layer); });
  await page.locator(`.show-on-map[data-area="${key}"]`).first().click();
  await page.waitForTimeout(800);
  const r = await page.evaluate(k => { const a = studyAreas.find(x => x.key === k); return { on: map.hasLayer(a.layer), inView: map.getBounds().contains(studyAreaBounds(a)), z: map.getZoom(),
    mapVisible: (() => { const rc = document.getElementById('map').getBoundingClientRect(); return rc.top < innerHeight && rc.bottom > 0; })() }; }, key);
  check(`"Show on map" for ${expectName} fits its area and scrolls to the map`, r.on && r.inView && r.mapVisible, `z${r.z}, in view ${r.inView}, layer on ${r.on}`);
  if (key === 'capdecreus') {
    await settle(page);
    const lb = page.locator('.study-label', { hasText: 'Cap de Creus' });
    await lb.click();
    const pop = await page.locator('.leaflet-popup-content').last().textContent().catch(() => '');
    check('real click on Cap de Creus label opens its source popup', /Study area · Cap de Creus.*ESZZ16001/.test(pop), pop.slice(0, 90));
    await page.locator(`.show-on-map[data-area="${key}"]`).first().screenshot({ path: shot('show_on_map_button.png') }).catch(() => {});
    await page.locator('.mapwrap').screenshot({ path: shot('map_capdecreus.png') });
    await page.evaluate(() => { map.closePopup(); });
  }
  if (key === 'dogger') await page.locator('.mapwrap').screenshot({ path: shot('map_dogger.png') });
}
await settle(page);
await page.locator('.show-on-map[data-area="extentA"]').click();
await page.waitForTimeout(800);
const zA = await page.evaluate(() => map.getZoom());
check('"Show Extent A on map" zooms out to the Europe extent', zA <= 3, `z${zA}`);
await settle(page);
await page.locator('.mapwrap').screenshot({ path: shot('map_study_areas_europe.png') });

// ---------- 6. wheel zoom (real interaction) ----------
await setView(page, 52.4, 4.9, 6);
await page.locator('#map').scrollIntoViewIfNeeded();
box = await page.locator('#map').boundingBox();
await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
for (let i = 0; i < 2; i++) { await page.mouse.wheel(0, -300); await page.waitForTimeout(400); }
await page.waitForTimeout(400); await settle(page);
s = await state(page);
check('mouse-wheel zoom updates zoom label and reloads data', s.label === `Map zoom z${s.zoom}` && s.zoom > 6 && s.pointsCls.includes('ready'), `${s.label}, ${s.points}`);
check('no JS errors during interaction', page.errs.length === 0, page.errs.join(' | '));
await page.close();

// ---------- 7. URL view params ----------
page = await open('?lat=48.3&lon=-4.8&zoom=9');
s = await state(page);
const c = await page.evaluate(() => map.getCenter());
check('?lat&lon&zoom sets initial view', s.zoom === 9 && Math.abs(c.lat - 48.3) < 0.01 && Math.abs(c.lng + 4.8) < 0.01, `${c.lat.toFixed(2)},${c.lng.toFixed(2)} z${s.zoom}`);
await page.locator('.mapwrap').screenshot({ path: shot('map_iroise.png') });
const reqCount = await page.evaluate(() => performance.getEntriesByType('resource').filter(r => r.name.includes('arcgis') && r.name.includes('geometry=4.1')).length);
check('URL params do not trigger a wasted Amsterdam query first', reqCount === 0, `${reqCount} Amsterdam requests`);
await page.close();
page = await open('?lat=abc&lon=1&zoom=5');
s = await state(page);
check('invalid URL params fall back to default view', s.zoom === 10 && page.errs.length === 0);
await page.close();

// ---------- 8. request timeout leak (stale 60 s abort timer) ----------
page = await open('', undefined, () => {
  window.__timers = new Map(); const st = window.setTimeout, ct = window.clearTimeout;
  window.setTimeout = (fn, ms, ...a) => { const id = st(fn, ms, ...a); if (ms === 90000) window.__timers.set(id, 1); return id; };
  window.clearTimeout = id => { window.__timers.delete(id); return ct(id); };
});
await page.evaluate(() => window.__timers.clear());
await page.evaluate(async () => { map.setView([52.5, 5.2], 10, { animate: false }); await new Promise(r => setTimeout(r, 30)); map.setView([52.6, 5.5], 10, { animate: false }); });
await page.waitForTimeout(300); await settle(page); await page.waitForTimeout(500);
const leaked = await page.evaluate(() => window.__timers.size);
check('no request timeout timers left pending after rapid pans', leaked === 0, `${leaked} pending timer(s)`);
await page.close();

// ---------- 9. mobile breakpoint ----------
page = await open('', { width: 375, height: 812 });
const mob = await page.evaluate(() => ({ h: document.getElementById('map').offsetHeight, sw: document.documentElement.scrollWidth, legendW: document.querySelector('.legend').scrollWidth, legendCW: document.querySelector('.legend').clientWidth }));
check('mobile: map height 430px', mob.h === 430, `${mob.h}px`);
check('mobile: no horizontal page scroll', mob.sw <= 375, `scrollWidth ${mob.sw}`);
check('mobile: legend fits', mob.legendW <= mob.legendCW, `${mob.legendW}/${mob.legendCW}`);
await page.locator('.mapwrap').scrollIntoViewIfNeeded();
await page.locator('.mapwrap').screenshot({ path: shot('map_mobile.png') });
await page.close();

// ---------- 9b. links open in a new tab ----------
page = await open();
const attrLinks = page.locator('.leaflet-control-attribution a');
const nAttr = await attrLinks.count();
check('map credit links present (Leaflet, OpenStreetMap)', nAttr >= 2, `${nAttr} links`);
for (let i = 0; i < nAttr; i++) {
  const link = attrLinks.nth(i); const text = (await link.textContent()).trim();
  const [tab] = await Promise.all([page.context().waitForEvent('page', { timeout: 15000 }).catch(() => null), link.click()]);
  check(`credit link "${text}" opens in a new tab and keeps the map`, !!tab && page.url().startsWith(base), tab ? 'new tab' : 'no new tab');
  if (tab) await tab.close();
}
const cardLink = page.locator('main a[href^="http"]').first();
const [cardTab] = await Promise.all([page.context().waitForEvent('page', { timeout: 15000 }).catch(() => null), cardLink.click()]);
check('dataset reference link opens in a new tab', !!cardTab && page.url().startsWith(base), cardTab ? 'new tab' : 'no new tab');
if (cardTab) await cardTab.close();
check('no JS errors (links)', page.errs.length === 0, page.errs.join(' | '));
await page.close();

// ---------- 10. offline/failure handling ----------
const ctx = await browser.newContext();
page = await ctx.newPage();
await page.route(/arcgis/, r => r.abort());
await page.goto(base);
await page.waitForFunction(() => !document.querySelector('.layer-status.loading'), null, { timeout: 30000 }).catch(() => {});
const fail = await page.evaluate(() => [document.querySelector('#points-status').textContent, document.querySelector('#polygons-status').textContent]);
check('ArcGIS failure shows "Failed" status on both pills', fail[0] === 'Failed' && fail[1] === 'Failed', fail.join(' / '));
await ctx.close();

await browser.close();
const nFail = results.filter(r => !r.ok).length;
console.log(`\n${results.length - nFail}/${results.length} passed`);
process.exitCode = nFail ? 1 : 0;
