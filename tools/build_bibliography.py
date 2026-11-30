#!/usr/bin/env python3
"""Render sst1m.bib into BIBLIOGRAPHY.md, grouped by theme (stdlib only).

The theme of an entry is taken from an optional `keywords` field
(first value matching a theme id below); otherwise it is guessed from the title.
"""
import re
import sys
from pathlib import Path

THEMES = [  # (id, heading, title regex used when no keywords field)
    ("thesis", "Theses", None),
    ("prospects", "Prospects and array design",
     r"prospect|layout|hybrid|future|ground array"),
    ("performance", "Performance, simulations and data analysis",
     r"performance|Monte Carlo|commissioning data|likelihood|analysis|calibration and performance"),
    ("observations", "Astrophysical observations",
     r"observ|Crab|Markarian|Mrk|CTA 1|VER J?2019|Galactic Center"),
    ("telescope", "Telescope structure, optics, calibration and control",
     r"structure|optic|mirror|software|control|muon"),
    ("camera", "Camera, DigiCam and photosensors",
     r"camera|DigiCam|SiPM|silicon photomultiplier|photodetector|front-end|ASIC|light concentrator|photosensitive|calibrat"),
    ("overview", "Project overviews and status", r"."),
]

import unicodedata
MARKS = {"'": "\u0301", "`": "\u0300", '"': "\u0308", "^": "\u0302", "v": "\u030c", "~": "\u0303"}


def clean(s):
    s = re.sub(r"\{?\\([`'\"^~]|v\s*)\{?([A-Za-z])\}?\}?",
               lambda m: unicodedata.normalize("NFC", m.group(2) + MARKS[m.group(1).strip()]), s)
    return re.sub(r"\s+", " ", s.replace("{", "").replace("}", "")).strip()


def parse(text):
    entries = []
    for chunk in re.split(r"\n(?=@)", "\n" + text):
        m = re.match(r"\s*@(\w+)\s*\{\s*([^,]+),", chunk)
        if not m:
            continue
        e = {"type": m.group(1).lower(), "key": m.group(2).strip()}
        for fm in re.finditer(r'(\w+)\s*=\s*("(?:[^"\\]|\\.)*"|\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}|\d+)', chunk):
            v = fm.group(2)
            if v[0] in '"{':
                v = v[1:-1]
            e[fm.group(1).lower()] = v
        entries.append(e)
    return entries


def theme_of(e):
    for kw in re.split(r"[,;]\s*", e.get("keywords", "")):
        if kw.strip().lower() in {t[0] for t in THEMES}:
            return kw.strip().lower()
    if e["type"] in ("phdthesis", "mastersthesis"):
        return "thesis"
    title = clean(e.get("title", ""))
    for tid, _, rx in THEMES[1:]:
        if re.search(rx, title, re.I):
            return tid
    return "overview"


def authors(e):
    names = [clean(a) for a in e.get("author", "").split(" and ") if a.strip()]
    others = any(n.lower() == "others" for n in names)
    names = [n for n in names if n.lower() != "others"]
    names = [(n.split(",")[0] if "," in n else n.split()[-1]) for n in names]
    names = [n for n in names if n.lower() != "collaboration"]
    coll = e.get("collaboration")
    if not names:
        return f"{coll} Collaboration" if coll else "Unknown authors"
    s = names[0] + (" et al." if len(names) > 3 or others else
                    "".join(", " + n for n in names[1:-1]) + (" and " + names[-1] if len(names) > 1 else ""))
    return s + (f" ({coll} Collaboration)" if coll else "")


def venue(e):
    if e["type"] in ("phdthesis", "mastersthesis"):
        return "PhD thesis" + (", " + clean(e["school"]) if e.get("school") else "")
    j = clean(e.get("journal", "") or e.get("booktitle", ""))
    vol = e.get("volume", "")
    pages = e.get("pages", "")
    return " ".join(x for x in (j, vol) if x) + (f", {pages}" if pages else "")


def links(e):
    out = []
    if e.get("doi"):
        out.append(f"[doi:{e['doi']}](https://doi.org/{e['doi']})")
    if e.get("eprint"):
        out.append(f"[arXiv:{e['eprint']}](https://arxiv.org/abs/{e['eprint']})")
    if e.get("url") and not out:
        out.append(f"[link]({e['url']})")
    return " · ".join(out)


def main(bib="sst1m.bib", out="BIBLIOGRAPHY.md"):
    entries = parse(Path(bib).read_text(encoding="utf-8"))
    groups = {t[0]: [] for t in THEMES}
    for e in entries:
        groups[theme_of(e)].append(e)
    lines = ["# SST-1M bibliography", "",
             f"_Generated automatically from `{bib}` — do not edit by hand. "
             f"{len(entries)} entries._", ""]
    order = ["overview", "telescope", "camera", "performance", "observations", "prospects", "thesis"]
    heads = {t[0]: t[1] for t in THEMES}
    lines += [f"- [{heads[t]}](#{re.sub(r'[^a-z0-9 -]', '', heads[t].lower()).replace(' ', '-')}) ({len(groups[t])})"
              for t in order if groups[t]] + [""]
    for t in order:
        if not groups[t]:
            continue
        lines += [f"## {heads[t]}", ""]
        for e in sorted(groups[t], key=lambda e: (-int(e.get("year", 0) or 0), clean(e.get("title", "")))):
            flag = " ⚠️ _metadata to verify_" if "VERIFIER" in e.get("note", "") else ""
            parts = [authors(e), f"**{clean(e.get('title', ''))}**", venue(e), e.get("year", "")]
            l = links(e)
            lines.append("- " + ", ".join(p for p in parts if p) + "." + (f" {l}" if l else "") + flag)
        lines.append("")
    Path(out).write_text("\n".join(lines), encoding="utf-8")
    print(f"{out}: {len(entries)} entries", {t: len(v) for t, v in groups.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
