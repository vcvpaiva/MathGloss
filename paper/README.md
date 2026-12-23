# Data behind the MathGloss paper

These tables support the paper *MathGloss: Linking Mathematical Concepts Through Wikidata* by Lucy Horowitz and Valeria de Paiva. They were made from the data on this branch and from Wikidata as it was on 22 December 2026.

## Round trips

Wikidata records the nLab page of an item in property P4215, and the PlanetMath entry in P7726. MathGloss did not use these links in its matching, so they give a test of it: does MathGloss match a page to the item that Wikidata links to the page?

| Source | Pages compared | Same item | Same item, single match |
|---|---|---|---|
| nLab | 2,796 | 2,655 (95%) | 2,316 of 2,402 (96%) |
| PlanetMath | 781 | 739 (95%) | 667 of 698 (96%) |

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

- `concepts.csv`: 7,205 concepts, 6,617 of them in the present database
- `mentions.csv`: 9,158 mentions of a concept in a source
- `assertions.csv`: 11,259 relations, with their origin (10,640 from Wikidata, 48 from Mathlib, 571 from the language model)
- `build_graph.py`: the program which does this; run it with the path to a copy of MathGloss

## Items from the developers of Mathlib

The developers of Mathlib give Wikidata items for its declarations in two places: the `@[wikidata]` tags in the library and the list of theorems `docs/1000.yaml`. Both were read at Mathlib commit `c4c5745` of 23 December 2026. Together they give 377 items, all listed in `data/mathlib_developers.csv`, with the declaration, its address, where the item was found, and how it was used:

- `already linked` (115 items): the concept already had a link to Mathlib
- `added` (243 items): 105 concepts of the database now have a link to Mathlib, and 138 concepts are new
- `object of the theorem` (17 items), not used: the item is for the object which a theorem is about, as *friendship graph* for the friendship theorem
- `another theorem` (2 items), not used: Fatou's lemma has the item for the Fatou–Lebesgue theorem, and the third isomorphism theorem the item for the correspondence theorem

Two of the items added have since been merged with others in Wikidata, and the database has the new identifiers. The added matches have the provenance `mathlib_developers` in `data/alignments/compiled/mathlib_layer_compiled.csv`. The statements of Wikidata about the new concepts were collected on 23 December 2026, and the relations from the class hierarchy of Mathlib were extended with the version of the same day.

## Corrections of December 2026

Wikidata used to place films below *mathematical concept*, so 409 terms were matched to a film or a television programme and then removed by the pruning. *Closure*, *trace*, *triangle*, *circle* and *scheme* were missing for this reason. The file `data/film_corrections_dec2026.csv` lists all of them with the new match, if there is one:

- 188 have a new match, chosen from the other candidates for the term; the ambiguous terms were compared with the text of the source, and the list has not yet had a full check by hand
- 221 are left without a match, because no candidate was clearly right

One more match was corrected on 23 December: the measures of Mathlib (`MeasureTheory.Measure`) now have the item for *measure*, Q192276, and not the one for *strictly positive measure*, Q4025690. No other source used that item, so it is no longer in the database.

Wikidata's own links to the nLab and PlanetMath were not used for this, so the round trips are still a test. `scripts/building/mapper_new.py` now leaves out films and television programmes. The relations of the 84 new concepts were collected from Wikidata on 22 December 2026.

### Equal names

Several items of Wikidata can have the same name, and the matching program took the first in the order of their identifiers. This decided 564 matches. They were compared with the labels and descriptions of all the items concerned and, where these left a doubt, with the text of the source. For 319 the item was wrong: *field* was a part of a database record and *monad* a pattern in programming. 274 of them have another item now and 45 have none.

Another 39 matches were corrected at the same time, 36 of them from Mathlib. For Mathlib the items were compared with the ones given by its developers, in `@[wikidata]` tags and in `docs/1000.yaml` (Mathlib commit `c4c5745`, 23 December 2026). Before the corrections MathGloss agreed with the developers on 93 of 115 terms, and then on 107. After the review of the shared words it agrees on 105, has another item for eight and none for two.

`data/name_corrections_dec2026.csv` lists all 358 changes. `scripts/building/mapper_new.py` no longer accepts a match when two items have the same name, and passes the term to the lookup of titles. The list has not yet had a full check by hand.

### Shared words

1,845 matches had been accepted because the two names share most of their words. All were read, and compared with the names and aliases of the items in Wikidata:

- 365 were kept
- 171 now have the item which has the term as its name or alias: *quantum field theory* had been matched to *field theory*
- 1,309 were removed, nearly all because the term is a special case of the item

`data/shared_words_review_dec2026.csv` lists them all with the decision. Wikidata's links to the nLab and PlanetMath were not used. Before the review 52 of the 160 matches with such a link agreed with it, and now 129 of the 136 which are left. `scripts/building/mapper_new.py` now asks for the same words apart from articles and possessives, or for a term which lacks only a final noun like *space*. On this list the new rule accepts 158 matches, of which 146 had been kept.

### Concepts found only in PlanetMath

These had been removed from the database in 2025. `data/planetmath_only_review_dec2026.csv` lists them with the decision:

- 1,677 concepts were added, among them *arithmetic mean*, *natural logarithm* and *injective function*
- 137 had a wrong match, which was removed
- 62 have a right match but are not mathematical concepts, and are not in the database

Names equal to the name of an item with an identifier in MathWorld, the nLab, the Encyclopedia of Mathematics or ProofWiki were accepted after a quick reading, and the others were read more closely. A few decisions were changed after a comparison with Wikidata's links to PlanetMath, so for these the round trip is not a test. The relations of the new concepts were collected from Wikidata on 23 December 2026.

The reviews were made with the help of a language model, and have not yet been checked by hand.
