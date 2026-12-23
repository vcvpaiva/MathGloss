#!/usr/bin/env python3
"""
Match a termlist CSV against layered Wikidata label sets.

The mapper loads the layered catalog (directly from layer CSV/JSON files or
from a pre-built catalog JSON) and runs a staged matching pipeline:

1. Exact letter-only normalization match.
2. Exact "simple" normalization match (alphanumeric words).
3. Token Jaccard similarity (with configurable threshold).

For each term the mapper emits a ranked list of candidates with scores. The
top candidate is accepted when it satisfies the configured score threshold and
is sufficiently separated from the runner-up. The matches/misses CSVs include
diagnostics and alternate candidates to simplify manual review.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Iterable, List, Sequence

try:  # allow execution as standalone script
    from scripts.building.layer_catalog import LayerCatalog, MatchCandidate
    from scripts.building.text_norm import normalize_letters, normalize_simple
except ModuleNotFoundError:  # pragma: no cover
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from scripts.building.layer_catalog import LayerCatalog, MatchCandidate
    from scripts.building.text_norm import normalize_letters, normalize_simple


def ensure_outdir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Match termlist titles to layered Wikidata labels")
    ap.add_argument("--csv", required=True, help="Input CSV with headers: title,link")
    ap.add_argument(
        "--layers",
        nargs="*",
        default=[
            "experiments/layer1.csv",
            "experiments/layer2.csv",
            "experiments/layer3.csv",
            "experiments/layer4.csv",
        ],
        help="Layer CSV/JSON files (ignored if --catalog is provided)",
    )
    ap.add_argument("--catalog", help="Path to pre-built catalog JSON (from build_layer_catalog.py)")
    ap.add_argument(
        "--outdir",
        default="data/alignments/new",
        help="Output directory (default: data/alignments/new)",
    )
    ap.add_argument("--accept-threshold", type=float, default=0.85, help="Score threshold to auto-accept a candidate")
    ap.add_argument(
        "--min-gap",
        type=float,
        default=0.1,
        help="Minimum score gap between best and second-best to auto-accept (ignored for exact matches)",
    )
    ap.add_argument(
        "--max-candidates",
        type=int,
        default=5,
        help="Maximum candidates to include per term for diagnostics",
    )
    ap.add_argument(
        "--token-threshold",
        type=float,
        default=0.6,
        help="Minimum Jaccard score to keep token-based candidates",
    )
    ap.add_argument(
        "--p31-cache",
        type=Path,
        default=Path("data/cache/prune_p31.json"),
        help="Cache of Wikidata classes, used to leave out films and television programmes",
    )
    return ap.parse_args(argv)


def format_candidate(cand: MatchCandidate) -> str:
    return f"{cand.item.qid} ({cand.score:.3f}; {cand.reason}) {cand.item.label} [{cand.item.layer}]"


# film, television program
EXCLUDED_CLASSES = {"Q11424", "Q15416"}


def format_candidates(cands: Iterable[MatchCandidate], skip: int = 0) -> str:
    items = list(cands)
    if skip:
        items = items[skip:]
    return "; ".join(format_candidate(c) for c in items)


def load_catalog(args: argparse.Namespace) -> LayerCatalog:
    if args.catalog:
        catalog_path = Path(args.catalog)
        if not catalog_path.exists():
            raise FileNotFoundError(f"Catalog not found: {catalog_path}")
        return LayerCatalog.from_catalog(catalog_path)
    layer_paths = [Path(p) for p in args.layers]
    for lp in layer_paths:
        if not lp.exists():
            raise FileNotFoundError(f"Layer file not found: {lp}")
    return LayerCatalog.from_layers(layer_paths)


def load_termlist(csv_path: Path) -> List[dict]:
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "title" not in reader.fieldnames or "link" not in reader.fieldnames:
            raise ValueError("Input CSV must have headers: title,link")
        return [row for row in reader]


# Words which add nothing to a name, and nouns for the kind of object which are
# often left out after a property ("sequentially compact" for "sequentially
# compact space").
SMALL_WORDS = {"a", "an", "the", "of", "in", "on", "for", "and", "to", "s", "several"}
KIND_NOUNS = {"space", "set", "category", "module", "sheaf", "ring", "subset"}


def same_words(title: str, label: str) -> bool:
    """Decide whether two names which share most of their words name one concept.

    An extra word usually makes a special case ("abelian Lie algebra" and "Lie
    algebra"), so the names must have the same words, apart from articles and
    possessives, or the term must lack only the noun at the end of the label.
    """
    def words(text: str) -> List[str]:
        return [w for w in normalize_simple(text).split() if w not in SMALL_WORDS]

    t, name = words(title), words(label)
    if sorted(t) == sorted(name):
        # Greek letters and symbols are not among the words: compare them too
        def symbols(text: str) -> List[str]:
            return sorted(c for c in text.lower() if not c.isascii() and not c.isspace() and c not in "’‘–—" and not normalize_simple(c))
        return symbols(title) == symbols(label)
    return len(name) > 1 and name[-1] in KIND_NOUNS and t == name[:-1]


def decide_accept(top: MatchCandidate | None, others: Sequence[MatchCandidate], args: argparse.Namespace, title: str) -> bool:
    if top is None:
        return False
    if top.reason.startswith("exact_"):
        # Several items can have the same name (monad, field, sequence). Their
        # order says nothing, so the term goes on to the lookup of titles, which
        # tries "Monad (category theory)" before "Monad".
        return not any(c.item.qid != top.item.qid and c.reason.startswith("exact_") for c in others)
    if top.reason.startswith("of_swap"):
        return True
    if top.score < args.accept_threshold:
        return False
    if not same_words(title, top.item.label):
        return False
    second = others[1] if len(others) > 1 else None
    if not second:
        return True
    return (top.score - second.score) >= args.min_gap


def load_excluded(cache_path: Path | None) -> set[str]:
    """Items that must never be matched: films and television programmes.

    Wikidata has at times placed these below "mathematical concept", so they can
    be in the layers, and many have the name of a concept ("Triangle", "Scheme").
    """
    if cache_path is None or not cache_path.exists():
        return set()
    with cache_path.open("r", encoding="utf-8") as f:
        p31 = json.load(f)
    return {qid for qid, classes in p31.items() if EXCLUDED_CLASSES & set(classes or [])}


def write_matches(path: Path, rows: List[List[str]]) -> None:
    headers = [
        "Wikidata ID",
        "Title",
        "Link",
        "Label",
        "Layer",
        "Score",
        "Reason",
        "Alternates",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def write_misses(path: Path, rows: List[List[str]]) -> None:
    headers = ["Title", "Link", "Normalized", "Candidates"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"Input CSV not found: {csv_path}")

    catalog = load_catalog(args)
    rows = load_termlist(csv_path)
    excluded = load_excluded(args.p31_cache)

    matches: List[List[str]] = []
    misses: List[List[str]] = []

    for row in rows:
        title = (row.get("title") or "").strip()
        link = (row.get("link") or "").strip()
        candidates = catalog.find_candidates(
            title,
            max_candidates=max(1, args.max_candidates) + len(excluded),
            token_threshold=max(0.0, min(1.0, args.token_threshold)),
        )
        candidates = [c for c in candidates if c.item.qid not in excluded][: args.max_candidates]
        top = candidates[0] if candidates else None
        normalized = normalize_letters(title)
        alternates = format_candidates(candidates, skip=1)
        if decide_accept(top, candidates, args, title):
            matches.append(
                [
                    top.item.qid,
                    title,
                    link,
                    top.item.label,
                    top.item.layer,
                    f"{top.score:.3f}",
                    top.reason,
                    alternates,
                ]
            )
        else:
            misses.append([
                title,
                link,
                normalized,
                format_candidates(candidates),
            ])

    outdir = Path(args.outdir)
    ensure_outdir(outdir)
    base = csv_path.stem
    matches_path = outdir / f"{base}_layer_matches.csv"
    misses_path = outdir / f"{base}_layer_misses.csv"
    write_matches(matches_path, matches)
    write_misses(misses_path, misses)
    print(
        f"Wrote {matches_path} ({len(matches)} matches), {misses_path} ({len(misses)} misses)."
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
