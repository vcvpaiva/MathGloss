"""Choose one term when several terms of a source match the same Wikidata item.

The merged table has room for one term and one link per source and item. A term
with the same name as the item is preferred to any other. Names are compared
with the label of the item, ignoring case, accents and punctuation, then also a
qualifier in parentheses such as "(category theory)", and then also plurals.

If no term has the name of the item, the last one read is kept, as before,
because neither a shared word nor a score tells a synonym ("dg-module" for
"differential graded module") from a different concept. Old edit histories
(nLab titles ending in "> history") are used only if there is nothing else.
"""
from __future__ import annotations

import re
from typing import Sequence, Tuple

try:
    from scripts.building.text_norm import normalize_letters, normalize_simple
except ModuleNotFoundError:  # run as a standalone script
    from text_norm import normalize_letters, normalize_simple

Candidate = Tuple[str, str]  # (term, link)


def _singular(word: str) -> str:
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def _words(text: str) -> list[str]:
    return [_singular(w) for w in normalize_simple(text).split()]


def match_rank(term: str, label: str) -> int:
    """0 = same name, 1 = same without qualifier, 2 = same up to plurals,
    3 = different name, 4 = old edit history."""
    if re.search(r">\s*history\s*$", term or "", re.IGNORECASE):
        return 4
    letters = normalize_letters(term or "")
    if not letters or not label:
        return 3
    if letters == normalize_letters(label):
        return 0
    bare = re.sub(r"\s*\([^)]*\)\s*$", "", label)
    if letters == normalize_letters(bare):
        return 1
    words = _words(term)
    if words and words in (_words(label), _words(bare)):
        return 2
    return 3


def choose_best(candidates: Sequence[Candidate], label: str) -> Candidate:
    """Return the best candidate; among equals, the last one read."""
    usable = [c for c in candidates if c[0] and c[1]] or list(candidates)
    return min(reversed(usable), key=lambda c: match_rank(c[0], label))
