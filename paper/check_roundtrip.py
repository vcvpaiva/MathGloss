"""Recompute the round-trip figures of the paper, and check the tables against the repository.

The tables in roundtrip/ are the test: they were made before the pages which fail it
were reviewed. Those in roundtrip/after_review/ were made after the review, which used
the links of Wikidata, so they are not a test, but they agree with the present repository.

Usage: python check_roundtrip.py [PATH_TO_MATHGLOSS_REPOSITORY]
Without a path, only the figures are printed.
"""
import collections
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def ratio(rows):
    same = sum(r["same_item"] == "yes" for r in rows)
    return f"{same:,} of {len(rows):,} ({100 * same / len(rows):.0f}%)" if rows else "none"


for folder, source in ((f, s) for f in ("roundtrip", "roundtrip/after_review") for s in ("nlab", "planetmath")):
    rows = read(HERE / folder / f"{source}_roundtrip.csv")
    matched = [r for r in rows if r["mathgloss_item"]]
    print(f"\n{folder}, {source}: {len(rows):,} pages with a link in Wikidata, {len(matched):,} of them matched by MathGloss")
    print("  same item:               ", ratio(matched))
    print("  same item, single match: ", ratio([r for r in matched if r["pages_sharing_item"] == "1"]))
    print("  same item, shared match: ", ratio([r for r in matched if r["pages_sharing_item"] != "1"]))
    for rule in ("equal names", "turned around of", "shared words", "title lookup", "corrected"):
        print(f"  by rule, {rule + ':':<18}", ratio([r for r in matched if r["match_rule"] == rule]))
    if len(sys.argv) > 1 and folder.endswith("after_review"):
        table = read(Path(sys.argv[1]) / "data/alignments/compiled" / f"{source}_layer_compiled.csv")
        items = {r["Link"]: r["Wikidata ID"] for r in table}
        shared = collections.Counter(items.values())
        wrong = [r for r in rows if items.get(r["url"], "") != r["mathgloss_item"]
                 or (r["mathgloss_item"] and shared[r["mathgloss_item"]] != int(r["pages_sharing_item"]))]
        print("  rows that differ from the repository:", len(wrong))
