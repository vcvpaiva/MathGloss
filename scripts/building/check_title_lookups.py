#!/usr/bin/env python3
"""Set aside title lookups which led to an item with another name.

Wikipedia redirects many titles to an article about something related
("evaluation map" to "Initial topology"), and mapper.py then gives the item of
that article. This script compares each term with the label, the aliases and
the English Wikipedia title of its item. Matches with the same name stay in
the alignment, and the others go to a table which has to be read by a person.

Usage
  python3 scripts/building/check_title_lookups.py \\
    --alignment data/alignments/nlab_mappings.csv \\
    --out data/alignments/nlab_checked.csv \\
    --review data/alignments/nlab_review.csv

Needs the network, for the Wikidata API.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Sequence, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.building.best_match import _words
from scripts.building.text_norm import normalize_letters

Row = Sequence[str]  # Wikidata ID, term, link


def _bare(name: str) -> str:
    return re.sub(r"\s*\([^)]*\)\s*$", "", name)


def has_name(term: str, names: Iterable[str]) -> bool:
    """Is the term one of the names, up to case, accents, punctuation,
    a qualifier in parentheses and plurals?"""
    for t in {term, _bare(term)}:
        for name in names:
            for n in {name, _bare(name)}:
                if normalize_letters(t) and normalize_letters(t) == normalize_letters(n):
                    return True
                if t.isascii() and n.isascii() and _words(t) and _words(t) == _words(n):
                    return True
    return False


def split(rows: Iterable[Row], names: Dict[str, List[str]]) -> Tuple[List[Row], List[Row]]:
    same: List[Row] = []
    other: List[Row] = []
    for row in rows:
        (same if has_name(row[1], names.get(row[0], [])) else other).append(row)
    return same, other


def fetch_names(ids: Sequence[str]) -> Dict[str, List[str]]:
    import requests

    out: Dict[str, List[str]] = {}
    for i in range(0, len(ids), 50):
        reply = requests.get("https://www.wikidata.org/w/api.php", timeout=60, params={
            "action": "wbgetentities", "format": "json", "ids": "|".join(ids[i:i + 50]),
            "props": "labels|aliases|sitelinks", "languages": "en|mul", "sitefilter": "enwiki",
        }, headers={"User-Agent": "MathGloss (https://github.com/MathGloss/MathGloss)"})
        reply.raise_for_status()
        for qid, e in reply.json()["entities"].items():
            names = [v["value"] for v in e.get("labels", {}).values()]
            names += [a["value"] for v in e.get("aliases", {}).values() for a in v]
            names += [v["title"] for v in e.get("sitelinks", {}).values()]
            out[qid] = names
    return out


def main(argv: Sequence[str] | None = None, fetch: Callable = fetch_names) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--alignment", required=True, help="Output of mapper.py")
    ap.add_argument("--out", required=True, help="Matches whose item has the name of the term")
    ap.add_argument("--review", required=True, help="Matches to be read, with the names of the item")
    args = ap.parse_args(argv)

    with open(args.alignment, newline="", encoding="utf-8") as f:
        header, *rows = list(csv.reader(f))
    names = fetch(sorted({r[0] for r in rows}))
    same, other = split(rows, names)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([header, *same])
    with open(args.review, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([[*header, "Names of the item"], *([*r, "; ".join(names.get(r[0], [])[:5])] for r in other)])
    print(f"{len(same)} matches with the same name, {len(other)} to be read in {args.review}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
