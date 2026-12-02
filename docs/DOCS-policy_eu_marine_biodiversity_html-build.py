"""Render docs/DOCS-policy_eu_marine_biodiversity.md (English) and docs/DOCS-policy_eu_marine_biodiversity.zh.md (Simplified Chinese) into one
self-contained page docs/DOCS-policy_eu_marine_biodiversity.html with an English / Chinese / bilingual switch.

The two Markdown files must correspond line by line (same headings, list items, table rows and cells).
Usage (from the repository root; needs markdown and beautifulsoup4):
    python docs/DOCS-policy_eu_marine_biodiversity_html-build.py
    python docs/DOCS-policy_eu_marine_biodiversity_html-build.py docs/DOCS-policy_eu_marine_biodiversity.md docs/DOCS-policy_eu_marine_biodiversity.zh.md docs/DOCS-policy_eu_marine_biodiversity.html
After editing DOCS-policy_eu_marine_biodiversity.md, make the same line change in DOCS-policy_eu_marine_biodiversity.zh.md, then rebuild. The script stops with
an error naming the block if the two files no longer correspond.
"""
import copy
import html
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import markdown
from bs4 import BeautifulSoup, NavigableString, Tag

HERE = Path(__file__).resolve().parent
args = sys.argv[1:4] or [HERE / "DOCS-policy_eu_marine_biodiversity.md", HERE / "DOCS-policy_eu_marine_biodiversity.zh.md", HERE / "DOCS-policy_eu_marine_biodiversity.html"]
en_path, zh_path, dst = (Path(p) for p in args)

URL_RE = re.compile(r"(?<![(<`\"=])(https?://[^\s|<>`\u0080-￿]+)")


def clean_url(u):
    trail = ""
    while u and (u[-1] in ".,;:" or (u[-1] == ")" and u.count("(") < u.count(")"))):
        trail = u[-1] + trail
        u = u[:-1]
    return u, trail


def linkify(line):
    in_table = line.lstrip().startswith("|")

    def rep(m):
        if line[max(0, m.start() - 2):m.start()] == "](":
            return m.group(0)
        u, trail = clean_url(m.group(1))
        label = urlparse(u).netloc.replace("www.", "") if in_table else u
        return (f'<a href="{html.escape(u, quote=True)}" title="{html.escape(u, quote=True)}">'
                f'{html.escape(label)}</a>{trail}')

    return URL_RE.sub(rep, line)


def prepare(text):
    """Blank line before a list that follows a paragraph (Python-Markdown needs it); linkify bare URLs."""
    out, prev = [], ""
    item = re.compile(r"\s*([-*]|\d+\.)\s")
    for line in text.splitlines():
        if item.match(line) and prev.strip() and not item.match(prev) and not prev.lstrip().startswith("|"):
            out.append("")
        out.append(linkify(line))
        prev = line
    return "\n".join(out)


def flags(s, label):
    badge = f'<span class="flag">{label}</span>'
    s = re.sub(r"\(unverified\)", badge, s)
    s = re.sub(r"\(unverified[;,]", badge + " (", s)
    return re.sub(r"(?<![>\w])unverified\)", badge + ")", s)


def render(path, label):
    text = prepare(path.read_text(encoding="utf-8"))
    m = re.match(r"# (.+?)\n\n(.+?)\n\n", text, re.S)
    title, lead, body = m.group(1).strip(), m.group(2).strip(), text[m.end():]
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"], extension_configs={"toc": {"toc_depth": "2-3"}})
    body_html = flags(md.convert(body), label)
    lead_html = flags(markdown.markdown(lead), label)
    soup = BeautifulSoup(body_html, "html.parser")
    blocks = [c for c in soup.contents if isinstance(c, Tag)]
    return title, lead_html, blocks


en_title, en_lead, en_blocks = render(en_path, "unverified")
zh_title, zh_lead, zh_blocks = render(zh_path, "未核实")
if len(en_blocks) != len(zh_blocks):
    sys.exit(f"block count differs: en {len(en_blocks)} zh {len(zh_blocks)}")

out = BeautifulSoup("", "html.parser")


def inner(tag):
    return "".join(str(c) for c in tag.contents)


def pair_spans(en_tag, zh_tag, block=False):
    """Return HTML holding both languages; identical content is shown once."""
    e, z = inner(en_tag).strip(), inner(zh_tag).strip()
    if e == z:
        return e
    t = "div" if block else "span"
    return f'<{t} class="en" lang="en">{e}</{t}><{t} class="zh" lang="zh-Hans">{z}</{t}>'


html_parts, toc_items = [], []
for i, (e, z) in enumerate(zip(en_blocks, zh_blocks)):
    if e.name != z.name:
        sys.exit(f"block {i}: tag differs {e.name} vs {z.name}: {e.get_text()[:60]!r} / {z.get_text()[:60]!r}")
    if e.name in ("h2", "h3"):
        hid = e.get("id")
        html_parts.append(f'<{e.name} id="{hid}">{pair_spans(e, z)}</{e.name}>')
        toc_items.append((e.name, hid, pair_spans(e, z)))
    elif e.name == "table":
        er, zr = e.find_all("tr"), z.find_all("tr")
        if len(er) != len(zr):
            sys.exit(f"table {i}: rows en {len(er)} zh {len(zr)}")
        new = copy.copy(e)
        for r, (a, b) in enumerate(zip(er, zr)):
            ac, bc = a.find_all(["td", "th"]), b.find_all(["td", "th"])
            if len(ac) != len(bc):
                sys.exit(f"table {i} row {r}: cells en {len(ac)} zh {len(bc)}: {a.get_text()[:80]!r}")
        rows_html = []
        for a, b in zip(er, zr):
            cells = []
            for ca, cb in zip(a.find_all(["td", "th"]), b.find_all(["td", "th"])):
                attrs = "".join(f' {k}="{v}"' for k, v in ca.attrs.items())
                cells.append(f"<{ca.name}{attrs}>{pair_spans(ca, cb)}</{ca.name}>")
            rows_html.append("<tr>" + "".join(cells) + "</tr>")
        head = rows_html[:1] if e.find("thead") else []
        body = rows_html[1:] if head else rows_html
        html_parts.append('<div class="tw"><table>' + (f"<thead>{head[0]}</thead>" if head else "")
                          + "<tbody>" + "".join(body) + "</tbody></table></div>")
    elif e.name in ("ul", "ol"):
        el, zl = e.find_all("li", recursive=False), z.find_all("li", recursive=False)
        if len(el) != len(zl):
            sys.exit(f"list {i}: items en {len(el)} zh {len(zl)}: {e.get_text()[:60]!r}")
        start = f' start="{e["start"]}"' if e.has_attr("start") else ""
        items = "".join(f"<li>{pair_spans(a, b, block=True)}</li>" for a, b in zip(el, zl))
        html_parts.append(f"<{e.name}{start}>{items}</{e.name}>")
    else:
        if str(e) == str(z):
            html_parts.append(str(e))
        else:
            html_parts.append(f'<div class="en" lang="en">{e}</div><div class="zh" lang="zh-Hans">{z}</div>')

body_html = "\n".join(html_parts)

# Table of contents (h2 with nested h3).
toc, open_sub = ["<ul>"], False
for level, hid, label in toc_items:
    if level == "h2":
        if open_sub:
            toc.append("</ul></li>")
            open_sub = False
        else:
            toc.append("</li>") if len(toc) > 1 else None
        toc.append(f'<li><a href="#{hid}">{label}</a>')
    else:
        if not open_sub:
            toc.append("<ul>")
            open_sub = True
        toc.append(f'<li><a href="#{hid}">{label}</a></li>')
toc.append("</ul></li></ul>" if open_sub else "</li></ul>")
toc_html = "".join(t for t in toc if t)


def bi(en, zh, block=False):
    t = "div" if block else "span"
    return f'<{t} class="en" lang="en">{en}</{t}><{t} class="zh" lang="zh-Hans">{zh}</{t}>'


page = f"""<!doctype html>
<html lang="en" data-lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EU marine policy for BATs</title>
<meta name="description" content="EU legal and policy framework that the BMD marine Biodiversity Analysis Tools can support, with a sourced findings table (status December 2026). English and Simplified Chinese.">
<style>
:root {{
  --bg: #fbfbf9; --surface: #ffffff; --surface-2: #f2f3ef; --text: #1d2125; --muted: #5b636b;
  --border: #dde0da; --accent: #0b6e8a; --accent-soft: #e3f1f5; --flag-bg: #fff1d6; --flag-text: #8a5300;
  --mark: #ffe58a; --zh-rule: #b9d9e2; --shadow: 0 1px 2px rgba(0,0,0,.05);
  color-scheme: light;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --bg: #14171a; --surface: #1b1f23; --surface-2: #22272c; --text: #e6e8ea; --muted: #9aa3ab;
    --border: #30363c; --accent: #5cc2de; --accent-soft: #163640; --flag-bg: #3d2e10; --flag-text: #f3c467;
    --mark: #6b5a12; --zh-rule: #2b5562; --shadow: none; color-scheme: dark;
  }}
}}
:root[data-theme="dark"] {{
  --bg: #14171a; --surface: #1b1f23; --surface-2: #22272c; --text: #e6e8ea; --muted: #9aa3ab;
  --border: #30363c; --accent: #5cc2de; --accent-soft: #163640; --flag-bg: #3d2e10; --flag-text: #f3c467;
  --mark: #6b5a12; --zh-rule: #2b5562; --shadow: none; color-scheme: dark;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-padding-top: 16px; }}
body {{ margin: 0; background: var(--bg); color: var(--text);
  font: 16px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial,
    "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Noto Sans SC", sans-serif; }}
[lang="zh-Hans"] {{ line-height: 1.75; }}
a {{ color: var(--accent); text-underline-offset: 2px; overflow-wrap: anywhere; }}
code {{ font: .88em ui-monospace, SFMono-Regular, Consolas, monospace; background: var(--surface-2);
  padding: .1em .35em; border-radius: 4px; overflow-wrap: anywhere; }}

/* Language modes */
html[data-lang="en"] .zh, html[data-lang="zh"] .en {{ display: none !important; }}
html[data-lang="both"] span.zh {{ display: block; }}
html[data-lang="both"] span.en {{ display: block; }}
html[data-lang="both"] main div.zh, html[data-lang="both"] li > div.zh {{
  border-left: 3px solid var(--zh-rule); padding-left: 12px; margin: 6px 0 14px; }}
html[data-lang="both"] main > div.en > p, html[data-lang="both"] main > div.zh > p {{ margin: .5em 0; }}
html[data-lang="both"] h2 span.zh, html[data-lang="both"] h3 span.zh, html[data-lang="both"] h1 span.zh {{
  font-size: .8em; font-weight: 600; color: var(--muted); margin-top: 2px; }}
html[data-lang="both"] td span.zh, html[data-lang="both"] th span.zh {{ color: var(--muted); margin-top: 4px; }}
html[data-lang="both"] nav span.zh {{ font-size: .92em; }}

.layout {{ display: grid; grid-template-columns: 280px minmax(0, 1fr); gap: 40px; max-width: 1440px;
  margin: 0 auto; padding: 0 24px; }}
nav.toc {{ position: sticky; top: 0; align-self: start; max-height: 100vh; overflow-y: auto; padding: 28px 0 40px; font-size: 14px; }}
nav.toc .label {{ font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); margin: 0 0 8px; }}
nav ul {{ list-style: none; margin: 0; padding: 0; }}
nav.toc ul ul {{ padding-left: 12px; border-left: 1px solid var(--border); margin: 2px 0 6px 4px; }}
nav.toc a {{ display: block; padding: 3px 8px; border-radius: 6px; color: var(--muted); text-decoration: none; line-height: 1.35; }}
nav.toc a:hover {{ color: var(--text); background: var(--surface-2); }}
nav.toc a.active {{ color: var(--accent); background: var(--accent-soft); }}
main {{ min-width: 0; padding: 28px 0 80px; }}
header.top {{ border-bottom: 1px solid var(--border); padding-bottom: 20px; margin-bottom: 8px; }}
.eyebrow {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }}
.pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.pill {{ font-size: 12px; padding: 2px 10px; border-radius: 999px; background: var(--surface-2); color: var(--muted); border: 1px solid var(--border); }}
html[data-lang="both"] .pill span.zh {{ display: inline; }} html[data-lang="both"] .pill span.en {{ display: inline; }}
html[data-lang="both"] .pill span.zh::before {{ content: " · "; }}
.tools {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }}
.seg {{ display: inline-flex; border: 1px solid var(--border); border-radius: 8px; overflow: hidden; background: var(--surface); }}
.seg button {{ font: inherit; font-size: 13px; color: var(--muted); background: transparent; border: 0; padding: 5px 11px; cursor: pointer; }}
.seg button + button {{ border-left: 1px solid var(--border); }}
.seg button[aria-pressed="true"] {{ background: var(--accent-soft); color: var(--accent); font-weight: 600; }}
button.theme {{ font: inherit; font-size: 13px; color: var(--text); background: var(--surface); border: 1px solid var(--border);
  border-radius: 8px; padding: 5px 10px; cursor: pointer; }}
h1 {{ font-size: clamp(28px, 4vw, 38px); line-height: 1.2; margin: 14px 0 12px; letter-spacing: -.01em; }}
.lead {{ font-size: 17px; max-width: 80ch; }}
.lead p {{ margin: 0; }}
h2 {{ font-size: 25px; margin: 56px 0 14px; padding-top: 8px; border-top: 1px solid var(--border); letter-spacing: -.005em; line-height: 1.3; }}
h3 {{ font-size: 19px; margin: 36px 0 8px; line-height: 1.35; }}
main > p, main > ul, main > ol, main > div.en, main > div.zh {{ max-width: 82ch; }}
li {{ margin: 3px 0; }}
.flag {{ display: inline-block; font-size: 11.5px; font-weight: 600; line-height: 1.5; padding: 0 7px; border-radius: 999px;
  background: var(--flag-bg); color: var(--flag-text); white-space: nowrap; }}
.tw {{ overflow-x: auto; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); box-shadow: var(--shadow); margin: 16px 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: 14px; line-height: 1.45; }}
th, td {{ text-align: left; vertical-align: top; padding: 8px 10px; border-bottom: 1px solid var(--border); }}
th {{ background: var(--surface-2); font-weight: 600; white-space: nowrap; }}
tbody tr:last-child td {{ border-bottom: 0; }}
tbody tr:hover td {{ background: var(--surface-2); }}
#findings .tw {{ max-height: 78vh; }}
#findings th {{ position: sticky; top: 0; z-index: 1; }}
#findings td:first-child {{ color: var(--muted); font-variant-numeric: tabular-nums; }}
#findings td:nth-child(2) {{ font-weight: 600; min-width: 130px; }}
#findings td:nth-child(4) {{ min-width: 240px; }}
#findings td:nth-child(6) {{ min-width: 180px; }}
.controls {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 14px 0 4px; }}
.controls input[type=search], .controls select {{ font: inherit; font-size: 14px; color: var(--text); background: var(--surface);
  border: 1px solid var(--border); border-radius: 8px; padding: 7px 10px; }}
.controls input[type=search] {{ flex: 1 1 260px; min-width: 0; }}
.controls select {{ flex: 0 1 300px; min-width: 0; }}
.controls label {{ font-size: 14px; display: flex; gap: 6px; align-items: center; }}
.count {{ font-size: 13px; color: var(--muted); margin-left: auto; }}
mark {{ background: var(--mark); color: inherit; border-radius: 2px; }}
footer {{ margin-top: 64px; padding-top: 16px; border-top: 1px solid var(--border); font-size: 13px; color: var(--muted); }}
details.mtoc {{ display: none; }}
@media (max-width: 960px) {{
  .layout {{ grid-template-columns: minmax(0, 1fr); padding: 0 16px; gap: 0; }}
  nav.toc {{ display: none; }}
  details.mtoc {{ display: block; margin: 16px 0 0; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); }}
  details.mtoc summary {{ cursor: pointer; padding: 10px 14px; font-weight: 600; font-size: 14px; }}
  details.mtoc nav {{ padding: 0 8px 12px; font-size: 14px; }}
  details.mtoc ul ul {{ padding-left: 12px; }}
  details.mtoc a {{ display: block; padding: 3px 4px; text-decoration: none; }}
  .count {{ margin-left: 0; width: 100%; }}
}}
@media print {{
  nav.toc, details.mtoc, .controls, .tools {{ display: none !important; }}
  .layout {{ display: block; }}
  #findings .tw {{ max-height: none; overflow: visible; }}
  body {{ background: #fff; color: #000; }}
  a {{ color: #000; }}
}}
</style>
</head>
<body>
<div class="layout">
<nav class="toc" aria-label="Contents"><p class="label">{bi("Contents", "目录")}</p>{toc_html}</nav>
<main>
<header class="top">
  <div class="eyebrow">
    <div class="pills">
      <span class="pill">BAT-Policy</span>
      <span class="pill">{bi("Status: December 2026", "状态：2026年12月")}</span>
      <span class="pill">{bi("Sources accessed 2026-12-02", "资料访问日期 2026-12-02")}</span>
      <span class="pill">{bi("Supporting information, not legal advice", "辅助信息，非法律意见")}</span>
    </div>
    <div class="tools">
      <div class="seg" role="group" aria-label="Language / 语言">
        <button type="button" data-set-lang="en" aria-pressed="true">English</button>
        <button type="button" data-set-lang="zh" aria-pressed="false" lang="zh-Hans">中文</button>
        <button type="button" data-set-lang="both" aria-pressed="false">EN + 中文</button>
      </div>
      <button class="theme" type="button" id="themeBtn">{bi("Theme", "主题")}</button>
    </div>
  </div>
  <h1>{bi(html.escape(en_title), html.escape(zh_title))}</h1>
  <div class="lead">{bi(en_lead, zh_lead, block=True)}</div>
  <details class="mtoc"><summary>{bi("Contents", "目录")}</summary><nav>{toc_html}</nav></details>
</header>
{body_html}
<footer>{bi('Generated from <a href="DOCS-policy_eu_marine_biodiversity.md">docs/DOCS-policy_eu_marine_biodiversity.md</a> (English) and <a href="DOCS-policy_eu_marine_biodiversity.zh.md">docs/DOCS-policy_eu_marine_biodiversity.zh.md</a> (Simplified Chinese); the outputs it refers to are described in <a href="../src/BAT-Policy/README.md">src/BAT-Policy</a>. Everything the BATs produce is supporting information, not an official assessment. The English text is the reference version.',
  '由 <a href="DOCS-policy_eu_marine_biodiversity.md">docs/DOCS-policy_eu_marine_biodiversity.md</a>（英文）和 <a href="DOCS-policy_eu_marine_biodiversity.zh.md">docs/DOCS-policy_eu_marine_biodiversity.zh.md</a>（简体中文）生成；文中提到的输出见 <a href="../src/BAT-Policy/README.md">src/BAT-Policy</a>。BAT 的所有输出均为辅助信息，而非官方评估。中文为译文，以英文版本为准。', block=True)}</footer>
</main>
</div>
<script>
(function () {{
  var root = document.documentElement;
  function get(k) {{ try {{ return localStorage.getItem(k); }} catch (e) {{ return null; }} }}
  function put(k, v) {{ try {{ localStorage.setItem(k, v); }} catch (e) {{}} }}

  // Theme
  function applyTheme(t) {{ if (t) root.setAttribute('data-theme', t); else root.removeAttribute('data-theme'); }}
  applyTheme(get('policy-theme'));
  document.getElementById('themeBtn').addEventListener('click', function () {{
    var dark = root.getAttribute('data-theme') ? root.getAttribute('data-theme') === 'dark'
      : window.matchMedia('(prefers-color-scheme: dark)').matches;
    var next = dark ? 'light' : 'dark'; applyTheme(next); put('policy-theme', next);
  }});

  // Findings table: search, instrument filter, unverified toggle.
  var ui = {{
    en: {{ ph: 'Search findings, articles, outputs…', all: 'All instruments', unv: 'Unverified only', of: function (a, b) {{ return a + ' of ' + b + ' findings'; }} }},
    zh: {{ ph: '搜索发现、条款、输出…', all: '全部文书', unv: '仅显示未核实', of: function (a, b) {{ return '显示 ' + a + ' / ' + b + ' 条发现'; }} }}
  }};
  var lang = 'en', rows = [], insts = [], q, inst, unv, cnt, unvTxt;
  var h = document.getElementById('4-findings-table'), wrap = h && h.nextElementSibling;
  while (wrap && !(wrap.classList && wrap.classList.contains('tw'))) wrap = wrap.nextElementSibling;
  function cellText(cell, cls) {{ var s = cell.querySelector('.' + cls); return (s || cell).textContent.trim(); }}
  if (wrap) {{
    var sec = document.createElement('div'); sec.id = 'findings';
    wrap.parentNode.insertBefore(sec, wrap);
    rows = Array.prototype.slice.call(wrap.querySelectorAll('tbody tr'));
    rows.forEach(function (r) {{
      r.dataset.text = r.textContent.toLowerCase();
      r.dataset.inst = cellText(r.cells[1], 'en');
      r.cells[1].dataset.orig = r.cells[1].innerHTML; r.cells[3].dataset.orig = r.cells[3].innerHTML;
      if (!insts.some(function (x) {{ return x.en === r.dataset.inst; }})) insts.push({{ en: r.dataset.inst, zh: cellText(r.cells[1], 'zh') }});
    }});
    var c = document.createElement('div'); c.className = 'controls';
    c.innerHTML = '<input type="search" id="q" aria-label="Search / 搜索">' +
      '<select id="inst" aria-label="Instrument / 文书"><option value=""></option>' +
      insts.map(function (i) {{ return '<option value="' + i.en.replace(/"/g, '&quot;') + '"></option>'; }}).join('') + '</select>' +
      '<label><input type="checkbox" id="unv"> <span id="unvTxt"></span></label><span class="count" id="cnt"></span>';
    sec.appendChild(c); sec.appendChild(wrap);
    q = c.querySelector('#q'); inst = c.querySelector('#inst'); unv = c.querySelector('#unv');
    cnt = c.querySelector('#cnt'); unvTxt = c.querySelector('#unvTxt');
    q.addEventListener('input', run); inst.addEventListener('change', run); unv.addEventListener('change', run);
  }}
  function esc(s) {{ return s.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&'); }}
  function hl(cell, term) {{
    cell.innerHTML = cell.dataset.orig;
    if (!term) return;
    var re = new RegExp('(' + esc(term) + ')', 'gi');
    var walker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT), nodes = [], n;
    while ((n = walker.nextNode())) nodes.push(n);
    nodes.forEach(function (t) {{
      if (!re.test(t.nodeValue)) return; re.lastIndex = 0;
      var span = document.createElement('span');
      span.innerHTML = t.nodeValue.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(re, '<mark>$1</mark>');
      t.parentNode.replaceChild(span, t);
    }});
  }}
  function run() {{
    if (!wrap) return;
    var term = q.value.trim().toLowerCase(), iv = inst.value, shown = 0;
    rows.forEach(function (r) {{
      var ok = (!term || r.dataset.text.indexOf(term) >= 0) && (!iv || r.dataset.inst === iv) &&
        (!unv.checked || r.dataset.text.indexOf('unverified') >= 0);
      r.hidden = !ok; if (ok) shown++;
      hl(r.cells[1], term); hl(r.cells[3], term);
    }});
    var a = ui[lang === 'zh' ? 'zh' : 'en'];
    cnt.textContent = lang === 'both' ? ui.en.of(shown, rows.length) + ' · ' + ui.zh.of(shown, rows.length) : a.of(shown, rows.length);
  }}
  function labelControls() {{
    if (!wrap) return;
    function pick(en, zh) {{ return lang === 'en' ? en : lang === 'zh' ? zh : en + ' / ' + zh; }}
    q.placeholder = pick(ui.en.ph, ui.zh.ph);
    inst.options[0].textContent = pick(ui.en.all, ui.zh.all);
    insts.forEach(function (i, k) {{ inst.options[k + 1].textContent = i.en === i.zh ? i.en : pick(i.en, i.zh); }});
    unvTxt.textContent = pick(ui.en.unv, ui.zh.unv);
    run();
  }}

  // Language
  function setLang(l) {{
    if (['en', 'zh', 'both'].indexOf(l) < 0) l = 'en';
    lang = l; root.setAttribute('data-lang', l); root.setAttribute('lang', l === 'zh' ? 'zh-Hans' : 'en');
    document.querySelectorAll('[data-set-lang]').forEach(function (b) {{ b.setAttribute('aria-pressed', String(b.dataset.setLang === l)); }});
    labelControls(); put('policy-lang', l);
  }}
  document.querySelectorAll('[data-set-lang]').forEach(function (b) {{
    b.addEventListener('click', function () {{ setLang(b.dataset.setLang); }});
  }});
  var fromUrl = (location.search.match(/[?&]lang=(en|zh|both)/) || [])[1];
  setLang(fromUrl || get('policy-lang') || 'en');

  // Highlight the current section in the sidebar.
  var links = Array.prototype.slice.call(document.querySelectorAll('nav.toc a'));
  var map = {{}}; links.forEach(function (a) {{ map[decodeURIComponent(a.hash.slice(1))] = a; }});
  var heads = Array.prototype.slice.call(document.querySelectorAll('main h2[id], main h3[id]'));
  if ('IntersectionObserver' in window) {{
    var io = new IntersectionObserver(function (es) {{
      es.forEach(function (e) {{
        if (e.isIntersecting && map[e.target.id]) {{
          links.forEach(function (l) {{ l.classList.remove('active'); }}); map[e.target.id].classList.add('active');
        }}
      }});
    }}, {{ rootMargin: '0px 0px -75% 0px' }});
    heads.forEach(function (hd) {{ io.observe(hd); }});
  }}
}})();
</script>
</body>
</html>
"""
# Every link except in-page anchors (contents, section links) opens in a new tab.
page = re.sub(r'<a href="(?!#)', '<a target="_blank" rel="noopener noreferrer" href="', page)
dst.write_text(page, encoding="utf-8")
print("wrote", dst, len(page), "bytes;", len(en_blocks), "blocks paired")
