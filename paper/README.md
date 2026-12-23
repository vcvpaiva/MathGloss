# Data behind the MathGloss paper

These tables support the paper *MathGloss: Linking Mathematical Concepts Through Wikidata* by Lucy Horowitz and Valeria de Paiva. They were made from the data on this branch and from Wikidata as it was on 22 December 2026.

## Round trips

Wikidata records the nLab page of an item in property P4215, and the PlanetMath entry in P7726. MathGloss did not use these links in its matching, so they give a test of it: does MathGloss match a page to the item that Wikidata links to the page?

These are the figures from before the pages which fail the test were reviewed.

| Source | Pages compared | Same item | Same item, single match |
|---|---|---|---|
| nLab | 2,774 | 2,694 (97%) | 2,549 of 2,616 (97%) |
| PlanetMath | 775 | 745 (96%) | 708 of 735 (96%) |

`roundtrip/nlab_roundtrip.csv` and `roundtrip/planetmath_roundtrip.csv` have one row for each page with a link in Wikidata:

- `page`, `url`: the page as listed in MathGloss
- `wikidata_items`: the item or items which Wikidata links to the page
- `mathgloss_item`: the item given by MathGloss before merging, empty if there is none
- `same_item`: whether the two agree
- `pages_sharing_item`: how many pages of the same source have this MathGloss item
- `match_rule`: how MathGloss made the match; `corrected` means one of the corrections below
- `item_in_database`: whether the item is still in `data/database.csv` after pruning

`roundtrip/after_review/` has the same tables after the review of the failures described at the end. That review used the links of Wikidata, so these tables are not a test. They agree with 2,752 of 2,768 pages for the nLab and 772 of 774 for PlanetMath.

The MathGloss items come from `data/alignments/compiled/`, the matches from which the present database was made, and not from the older files `data/alignments/*_mappings.csv`.

Pages of the nLab about people are left out, using their `category: people` tag in the version of 31 August 2025. Links in Wikidata are joined to pages by title, or by the last part of the address for PlanetMath, ignoring capitals. Of the 4,352 links to the nLab, 54 lead to no page title in the list, some of them because they use a redirect.

`python paper/check_roundtrip.py .`, run from the top folder of MathGloss, recomputes the figures and compares the tables made after the review with the repository.

## Graph

`graph/` holds the graph made by the two Neo4j loading programs of MathGloss, as tables that can be read without Neo4j. The programs were run unchanged, with a small in-memory store in place of the Neo4j server.

- `concepts.csv`: 7,318 concepts, 6,578 of them in the present database
- `mentions.csv`: 9,098 mentions of a concept in a source
- `assertions.csv`: 11,893 relations, with their origin (11,274 from Wikidata, 48 from Mathlib, 571 from the language model)
- `build_graph.py`: the program which does this; run it with the path to a copy of MathGloss

## Items from the developers of Mathlib

The developers of Mathlib give Wikidata items for its declarations in two places: the `@[wikidata]` tags in the library and the list of theorems `docs/1000.yaml`. Both were read at Mathlib commit `c4c5745` of 23 December 2026. Together they give 377 items, all listed in `data/mathlib_developers.csv`, with the declaration, its address, where the item was found, and how it was used:

- `already linked` (115 items): the concept already had a link to Mathlib
- `added` (243 items): 105 concepts of the database now have a link to Mathlib, and 138 concepts are new
- `object of the theorem` (17 items), not used: the item is for the object which a theorem is about, as *friendship graph* for the friendship theorem
- `another theorem` (2 items), not used: Fatou's lemma has the item for the Fatou–Lebesgue theorem (on purpose, as a comment in the list says), and the third isomorphism theorem the item for the correspondence theorem

Two of the items added have since been merged with others in Wikidata, and the database has the new identifiers. The added matches have the provenance `mathlib_developers` in `data/alignments/compiled/mathlib_layer_compiled.csv`. The statements of Wikidata about the new concepts were collected on 23 December 2026, and the relations from the class hierarchy of Mathlib were extended with the version of the same day.

### Items which could be given in Mathlib

`data/mathlib_tags_proposed.csv` has 218 pairs of a declaration of Mathlib and a Wikidata item, for 216 items which the developers do not give yet with a declaration. The names were checked against Mathlib commit `123bb3a` of 23 December 2026, and no pair has been checked by a person. The source is MathGloss for 180 of them. Another 36 come from the `@[pibase]` tags of Mathlib, followed to the items which we matched to the properties of the π-Base (branch `pi-base`), and 2 come from both. The groups are:

- `to check` (173): the declaration and the item have the same meaning, as far as the names show
- `declaration to choose` (34): the declaration is only close to the concept, and the note says why
- `item to change` (3): our item does not fit the declaration
- `declared outside Mathlib` (8): the declaration belongs to Lean or Batteries

`data/mathlib_items_compared.csv` has the eight declarations for which MathGloss and the developers have different items, with our view of which one is closer.

## Sample for checking by hand

`evaluation/sample200.csv` has 200 of the 5,767 links of the database which cannot be compared with a link in Wikidata. They were drawn on 23 December 2026 (commit `39d0d412`) at equal steps from the list ordered by source and rule, so each source and rule has its share, and then put in random order. The verdicts have still to be given. The links reviewed later because they fail the round trip are not among the 200, since these have no link to compare. The item of *adherent point* has been merged with another in Wikidata, and has the new identifier here.

## Corrections of December 2026

Wikidata used to place films below *mathematical concept*, so 409 terms were matched to a film or a television programme and then removed by the pruning. *Closure*, *trace*, *triangle*, *circle* and *scheme* were missing for this reason. The file `data/film_corrections_dec2026.csv` lists all of them with the new match, if there is one:

- 188 have a new match, chosen from the other candidates for the term; the ambiguous terms were compared with the text of the source, and the list has not yet had a full check by hand
- 221 are left without a match, because no candidate was clearly right

One more match was corrected on 23 December: the measures of Mathlib (`MeasureTheory.Measure`) now have the item for *measure*, Q192276, and not the one for *strictly positive measure*, Q4025690. No other source used that item, so it is no longer in the database.

Wikidata's own links to the nLab and PlanetMath were not used for this, so the round trips are still a test. `scripts/building/mapper_new.py` now leaves out films and television programmes. The relations of the 84 new concepts were collected from Wikidata on 22 December 2026.

### Equal names

Several items of Wikidata can have the same name, and the matching program took the first in the order of their identifiers. This decided 564 matches. They were compared with the labels and descriptions of all the items concerned and, where these left a doubt, with the text of the source. For 319 the item was wrong: *field* was a part of a database record and *monad* a pattern in programming. 274 of them have another item now and 45 have none.

Another 39 matches were corrected at the same time, 36 of them from Mathlib. For Mathlib the items were compared with the ones given by its developers, in `@[wikidata]` tags and in `docs/1000.yaml` (Mathlib commit `c4c5745`, 23 December 2026). Before the corrections MathGloss agreed with the developers on 93 of 115 terms, and then on 107. After the reviews described below it agrees on 103, has another item for eight and none for four.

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

### Lookup of titles

Terms which are not in the layers were looked up as titles of Wikipedia articles. Many titles are redirected to an article about something related, and the match is then wrong: *evaluation map* had the item for *initial topology*. The lookups whose item is in the database were reviewed. The names of the item were compared with the term by a program first, and 2,121 matches, those with another name and a few with the same name but another subject, are in `data/title_lookup_review_dec2026.csv` with the decision:

- 1,010 were kept, since the two names mean the same (*oblong number* and *pronic number*)
- 171 now have another item, usually the one which has the term among its names
- 940 were removed

Wikidata's links to the nLab and PlanetMath were not used. Before the review 865 of the 957 matches with such a link agreed with it, and now 910 of 929. `scripts/building/check_title_lookups.py` sets aside the lookups which lead to another name, so that they can be read before they are merged.

### Round trips which failed

The 110 pages for which MathGloss and Wikidata gave different items were compared with the text of the pages, or with the descriptions of the two items where these settle the question. `data/roundtrip_review_dec2026.csv` lists them with the decision:

- 85 now have the item which Wikidata links to the page. For 28 of them the item had been a disambiguation page: *Ext*, *Tor*, *quantization* and *stabilizer* were missing from the database for this reason
- 5 matches were removed, since the page is not about one concept
- 9 links are wrong in Wikidata. They are in `data/wikidata_links_to_correct.csv`, with the item to which each belongs, and have not been changed in Wikidata
- 8 are left as they are, since both items are acceptable
- 3 are the same item, since Wikidata has merged the two

The same mistake was found for 15 terms of other sources, of which 13 were corrected and two removed. Fourteen items of the alignments had been merged with others in Wikidata, and now have the new identifier. *Linear algebra* left the database in this way, because the item it was merged into is classified as an area of mathematics, and the pruning removes those.

### Disambiguation pages

After this 652 terms were still matched to a disambiguation page of Wikidata, and so were missing from the database. `data/disambiguation_review_dec2026.csv` lists them with the decision:

- 347 are pages of the nLab about people, which now have no match
- 130 have the item of the concept, chosen after reading the page or its data, among them *PID*, *UFD*, *noetherian* and *Hausdorff*
- 175 are left without a match, because the page covers several notions, is not about a mathematical concept, or because no item was found for it

### Items in the Chicago notes

420 of the 611 pages in `chicago/` have a line with their Wikidata item, from 2023. `data/chicago_notes_items_dec2026.csv` compares them with the matches as they were before this review. Of the 316 pages with both, 289 have the same item. Of the 27 others 15 were corrected, nine of them among the disambiguation pages above. For 42 more pages, which had no match, one was added. These matches have the provenance `chicago_notes`.

### All the terms of a concept

`data/database.csv` has one term for each source and concept. `data/terms.csv` has all of them, 9,587 terms, of which 489 are not in `data/database.csv`. The pages in `entries/` also show them. The table is made by `scripts/building/build_terms.py`.

The reviews were made with the help of a language model, and have not yet been checked by hand.
