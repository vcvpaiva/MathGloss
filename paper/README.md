# Data behind the MathGloss paper

These tables support the paper *MathGloss: Linking Mathematical Concepts Through Wikidata* by Lucy Horowitz and Valeria de Paiva. They were made from the data on this branch and from Wikidata as it was on 22 December 2026.

## Round trips

Wikidata records the nLab page of an item in property P4215, and the PlanetMath entry in P7726. MathGloss did not use these links in its matching, so they give a test of it: does MathGloss match a page to the item that Wikidata links to the page?

| Source | Pages compared | Same item | Same item, single match |
|---|---|---|---|
| nLab | 2,806 | 2,586 (92%) | 2,020 of 2,127 (95%) |
| PlanetMath | 805 | 732 (91%) | 638 of 690 (92%) |

`roundtrip/nlab_roundtrip.csv` and `roundtrip/planetmath_roundtrip.csv` have one row for each page with a link in Wikidata:

- `page`, `url`: the page as listed in MathGloss
- `wikidata_items`: the item or items which Wikidata links to the page
- `mathgloss_item`: the item given by MathGloss before merging, empty if there is none
- `same_item`: whether the two agree
- `pages_sharing_item`: how many pages of the same source have this MathGloss item
- `match_rule`: how MathGloss made the match; `corrected` means one of the corrections below
- `item_in_database`: whether the item is still in `data/database.csv` after pruning

The MathGloss items come from `data/alignments/compiled/`, the matches from which the present database was made, and not from the older files `data/alignments/*_mappings.csv`.

Pages of the nLab about people are left out, using their `category: people` tag in the version of 31 August 2025. Links in Wikidata are joined to pages by title, or by the last part of the address for PlanetMath, ignoring capitals. Of the 4,352 links to the nLab, 54 lead to no page title in the list, some of them because they use a redirect.

`python paper/check_roundtrip.py .`, run from the top folder of MathGloss, recomputes the figures and compares the tables with the repository.

## Graph

`graph/` holds the graph made by the two Neo4j loading programs of MathGloss, as tables that can be read without Neo4j. The programs were run unchanged, with a small in-memory store in place of the Neo4j server.

- `concepts.csv`: 6,566 concepts, 4,853 of them in the present database
- `mentions.csv`: 7,307 mentions of a concept in a source
- `assertions.csv`: 10,448 relations, with their origin (9,854 from Wikidata, 23 from Mathlib, 571 from the language model)
- `build_graph.py`: the program which does this; run it with the path to a copy of MathGloss

## Corrections of December 2026

Wikidata used to place films below *mathematical concept*, so 409 terms were matched to a film or a television programme and then removed by the pruning. *Closure*, *trace*, *triangle*, *circle* and *scheme* were missing for this reason. The file `data/film_corrections_dec2026.csv` lists all of them with the new match, if there is one:

- 188 have a new match, chosen from the other candidates for the term; the ambiguous terms were compared with the text of the source, and the list has not yet had a full check by hand
- 221 are left without a match, because no candidate was clearly right

One more match was corrected on 23 December: the measures of Mathlib (`MeasureTheory.Measure`) now have the item for *measure*, Q192276, and not the one for *strictly positive measure*, Q4025690. No other source used that item, so it is no longer in the database.

Wikidata's own links to the nLab and PlanetMath were not used for this, so the round trips are still a test. `scripts/building/mapper_new.py` now leaves out films and television programmes. The relations of the 84 new concepts were collected from Wikidata on 22 December 2026.

### Equal names

Several items of Wikidata can have the same name, and the matching program took the first in the order of their identifiers. This decided 564 matches. They were compared with the labels and descriptions of all the items concerned and, where these left a doubt, with the text of the source. For 319 the item was wrong: *field* was a part of a database record and *monad* a pattern in programming. 274 of them have another item now and 45 have none.

Another 39 matches were corrected at the same time, 36 of them from Mathlib. For Mathlib the items were compared with the ones given by its developers, in `@[wikidata]` tags and in `docs/1000.yaml` (Mathlib commit `c4c5745`, 23 December 2026). Before the corrections MathGloss agreed with the developers on 93 of 115 terms, and now it agrees on 107.

`data/name_corrections_dec2026.csv` lists all 358 changes. `scripts/building/mapper_new.py` no longer accepts a match when two items have the same name, and passes the term to the lookup of titles. The list has not yet had a full check by hand.
