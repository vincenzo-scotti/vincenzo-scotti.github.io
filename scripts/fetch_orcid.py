#!/usr/bin/env python3
"""Pull the public ORCID record and write the works missing from publications.bib
into data/orcid.bib (auto-generated, overwritten on every run).

- data/publications.bib is hand-curated and always wins: a work already there
  (same DOI or same normalised title) is not added again.
- For works with a DOI the full BibTeX comes from doi.org content negotiation;
  otherwise it is built from the ORCID work record.
- Entries already in data/orcid.bib are reused (no refetch) while ORCID still lists them.

Stdlib only. Usage:  python3 scripts/fetch_orcid.py [ORCID-ID]
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_publications import clean, norm_title, parse_bib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MANUAL = ROOT / "data" / "publications.bib"
AUTO = ROOT / "data" / "orcid.bib"
IGNORE = ROOT / "data" / "orcid-ignore.txt"   # one ORCID put-code or exact title per line; "#" comments
ORCID_ID = "0000-0002-8765-604X"
API = "https://pub.orcid.org/v3.0"
UA = "personal-website-orcid-sync (static academic homepage)"

# ORCID work type -> BibTeX entry type (the build script derives its categories from these)
TYPES = {
    "journal-article": "article",
    "conference-paper": "inproceedings",
    "book-chapter": "incollection",
    "book": "book",
    "edited-book": "book",
    "preprint": "misc",
    "working-paper": "misc",
    "conference-abstract": "conference",
    "conference-poster": "conference",
    "dissertation-thesis": "phdthesis",
}


def get(url: str, accept: str, retries: int = 3) -> str:
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": UA})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (404, 406):
                raise
            time.sleep(2 * (attempt + 1))
        except urllib.error.URLError:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"giving up on {url}")


def norm_doi(d: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (d or "").strip()).lower()


def summary_info(group: dict) -> dict:
    s = group["work-summary"][0]
    ids = {e["external-id-type"]: e["external-id-value"]
           for e in (s.get("external-ids") or {}).get("external-id", [])}
    date = s.get("publication-date") or {}
    return {
        "put": s["put-code"],
        "type": s.get("type", "other"),
        "title": ((s.get("title") or {}).get("title") or {}).get("value", ""),
        "year": ((date.get("year") or {}) or {}).get("value", ""),
        "doi": norm_doi(ids.get("doi", "")),
        "arxiv": ids.get("arxiv", ""),
        "url": ((s.get("url") or {}) or {}).get("value", ""),
        "venue": ((s.get("journal-title") or {}) or {}).get("value", ""),
    }


def bib_escape(v: str) -> str:
    return v.replace("{", "").replace("}", "").strip()


def from_orcid_record(orcid: str, w: dict) -> str:
    """Minimal BibTeX from the full ORCID work record (used when there is no DOI)."""
    rec = json.loads(get(f"{API}/{orcid}/work/{w['put']}", "application/json"))
    cit = rec.get("citation") or {}
    if cit.get("citation-type") == "bibtex" and cit.get("citation-value", "").strip().startswith("@"):
        return cit["citation-value"]
    authors = [((c.get("credit-name") or {}) or {}).get("value", "")
               for c in (rec.get("contributors") or {}).get("contributor", [])]
    fields = {"title": w["title"], "author": " and ".join(a for a in authors if a), "year": w["year"]}
    venue_field = "journal" if w["type"] == "journal-article" else "booktitle"
    if w["venue"]:
        fields[venue_field] = w["venue"]
    if w["arxiv"]:
        fields["url"] = f"https://arxiv.org/abs/{w['arxiv']}"
        fields["archiveprefix"] = "arXiv"
    elif w["url"]:
        fields["url"] = w["url"]
    body = ",\n".join(f"  {k} = {{{bib_escape(v)}}}" for k, v in fields.items() if v)
    return f"@misc{{x,\n{body}\n}}"


def retype(bibtex: str, w: dict) -> str:
    """Force our key and the ORCID-declared type onto a BibTeX record."""
    kind = TYPES.get(w["type"], "misc")
    bibtex = re.sub(r"^\s*@\w+\s*\{\s*[^,]*,", f"@{kind}{{orcid-{w['put']},", bibtex.strip(), count=1)
    extra = f",\n  orcid_put_code = {{{w['put']}}}"
    if w["year"] and not re.search(r"\byear\s*=", bibtex, re.I):
        extra += f",\n  year = {{{w['year']}}}"
    return re.sub(r"\}\s*$", extra + "\n}", bibtex)


def main() -> None:
    orcid = sys.argv[1] if len(sys.argv) > 1 else ORCID_ID
    manual = parse_bib(MANUAL.read_text(encoding="utf-8"))
    known_titles = {norm_title(e.get("title", "")) for e in manual}
    known_dois = {norm_doi(clean(e.get("doi", ""))) for e in manual if e.get("doi")}

    ignore = set()
    if IGNORE.exists():
        for line in IGNORE.read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                ignore.add(line if not line.isdigit() else int(line))
                ignore.add(norm_title(line))

    cache = {}
    if AUTO.exists():
        text = AUTO.read_text(encoding="utf-8")
        for m in re.finditer(r"@\w+\{orcid-(\d+),.*?\n\}", text, re.S):
            cache[int(m.group(1))] = m.group(0)

    works = json.loads(get(f"{API}/{orcid}/works", "application/json")).get("group", [])
    out, added, reused = [], 0, 0
    for g in works:
        w = summary_info(g)
        if not w["title"] or w["put"] in ignore or norm_title(w["title"]) in ignore:
            continue
        t = norm_title(w["title"])
        if (w["doi"] and w["doi"] in known_dois) or t in known_titles:
            continue
        # same paper with a suffix such as "(Discussion Paper)" on one side
        if len(t) > 25 and any(k.startswith(t) or t.startswith(k) for k in known_titles if len(k) > 25):
            continue
        if w["put"] in cache:
            out.append(cache[w["put"]]); reused += 1
            continue
        try:
            raw = get(f"https://doi.org/{w['doi']}", "application/x-bibtex; charset=utf-8") if w["doi"] else None
        except Exception:  # DOI not resolvable to BibTeX: fall back to ORCID data
            raw = None
        if not raw or not raw.strip().startswith("@"):
            raw = from_orcid_record(orcid, w)
        # doi.org returns everything on one line; put one field per line for readable diffs
        raw = re.sub(r",\s*(\w+)\s*=\s*", r",\n  \1 = ", raw.strip())
        out.append(retype(raw, w)); added += 1
        time.sleep(0.3)

    header = ("% AUTO-GENERATED by scripts/fetch_orcid.py from https://orcid.org/" + orcid + "\n"
              "% Do not edit: to fix an entry, copy it into publications.bib (that file always wins).\n\n")
    AUTO.write_text(header + "\n\n".join(out) + "\n", encoding="utf-8")
    print(f"ORCID: {len(works)} works; {len(out)} not in publications.bib ({added} fetched, {reused} reused) -> {AUTO.name}")


if __name__ == "__main__":
    main()
