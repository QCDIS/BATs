"""Check that the Dutch and Chinese translations follow the English report line for line.

For every line it compares the line kind (blank, heading level, list item, numbered item, table row with its cell
count, table separator, blockquote, display equation, code, paragraph) and the URLs it contains, which must be
identical and in the same order. Display equations ($$...$$) and everything inside fenced code blocks must be
identical to the English. Exits with status 1 and lists the first problems if anything differs.

Usage:
    python docs/Research/RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude/check_translations.py
    python .../check_translations.py ENGLISH.md TRANSLATION.md   # check any pair, e.g. one chunk
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "RESEARCH-Species_Abundance_EBV_ECV_EOV-Claude"
URL = re.compile(r"https?://[^\s)>\]|`]+")


def kind(line):
    s = line.strip()
    if not s:
        return "blank"
    if m := re.match(r"(#{1,6})\s", s):
        return f"h{len(m.group(1))}"
    if re.match(r"\|?\s*:?-{3,}", s) and set(s) <= set("|-: "):
        return f"tsep{s.strip('|').count('|') + 1}"
    if s.startswith("|"):
        cells = re.split(r"(?<!\\)\|", s.strip().strip("|"))
        return f"row{len(cells)}"
    if re.match(r"[-*+]\s", s):
        return "li"
    if m := re.match(r"(\d+)[.)]\s", s):
        return f"ol{m.group(1)}"
    if s.startswith(">"):
        return "quote"
    return "p"


def main():
    if len(sys.argv) == 3:
        en_path, pairs = Path(sys.argv[1]), [("translation", Path(sys.argv[2]))]
    else:
        en_path, pairs = HERE / f"{BASE}.md", [(l, HERE / f"{BASE}.{l}.md") for l in ("nl", "zh")]
    en = en_path.read_text(encoding="utf-8").splitlines()
    bad = False
    refs_start = next((i for i, l in enumerate(en, 1) if l.strip() == "## References"), len(en) + 1)
    for lang, p in pairs:
        if not p.exists():
            print(f"{lang}: {p.name} missing")
            bad = True
            continue
        tr = p.read_text(encoding="utf-8").splitlines()
        problems = []
        in_code = False
        if len(tr) != len(en):
            problems.append(f"line count {len(tr)} vs English {len(en)}")
        for i, (a, b) in enumerate(zip(en, tr), 1):
            fence = a.strip().startswith("```")
            if in_code or fence or a.strip().startswith("$$"):
                if a.rstrip() != b.rstrip():
                    problems.append(f"line {i}: {'code' if in_code or fence else 'equation'} differs from English: {b[:70]!r}")
                if fence:
                    in_code = not in_code
                continue
            ka, kb = kind(a), kind(b)
            if ka != kb:
                problems.append(f"line {i}: kind {kb} vs English {ka}: {b[:70]!r}")
            elif URL.findall(a) != URL.findall(b):
                problems.append(f"line {i}: URLs differ: {sorted(set(URL.findall(a)) ^ set(URL.findall(b)))[:3]}")
            elif (a.strip() and a.strip() == b.strip() and ka in ("p", "li") and len(a) > 80
                  and not a.strip().startswith(("[", "- [")) and i < refs_start):  # citations may stay in English
                problems.append(f"line {i}: identical to English (untranslated?): {b[:70]!r}")
        if problems:
            bad = True
            print(f"{lang}: {len(problems)} problem(s)")
            for x in problems[:25]:
                print("  " + x)
        else:
            print(f"{lang}: OK — {len(tr)} lines, kinds and URLs match English")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
