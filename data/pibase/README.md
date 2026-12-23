# A trial with π-Base

[π-Base](https://topology.pi-base.org) is a database of topological spaces and their properties, by Steven Clontz and James Dabbs (data CC-BY). This branch adds it to MathGloss as an eighth source, to see how much work a new source takes. The paper and the branch `film-matches` do not include it. The data are those of [pi-base/data](https://github.com/pi-base/data) at commit `7ec1418` of 15 December 2026, and Wikidata as it was on 23 December 2026.

| | In π-Base | Matched to an item | Related item only | No item found |
|---|---|---|---|---|
| Properties | 251 | 97 (39%) | 33 | 121 |
| Spaces | 227 | 43 (19%) | not recorded | 184 |

- `review_dec2026.csv`: every property and space with its aliases, the decision, and the reason where only a related item exists. The usual reasons are that Wikidata has one item for two properties of π-Base (*regular* and *T3*), or that the item is for the object and not for the property (*cut point* and *has a cut point*)
- `../pibase.csv`, `../alignments/compiled/pibase_layer_compiled.csv`: the terms and the matches, in the usual form
- `implications.csv`: the implications between two matched properties which follow from the theorems of π-Base, 1,061 in all. *Stated in one theorem* means that π-Base has the implication as a theorem of its own. Only implications from a single property are included
- `wikidata_subclasses_refuted.csv`: the pairs of matched properties where Wikidata says, in one or more steps, that one is a subclass of the other, and π-Base has a space which is a counterexample

## Matching

The names in π-Base are adjectives, so *space* and *topological space* were added to them. The names and the aliases were looked up as labels and aliases in Wikidata, and as titles in Wikipedia. The candidates were then read together with the definitions in π-Base. For 89 properties the names led to one candidate with a mathematical description, and it was right for 75 of them (84%), so the reading cannot be left out. The spaces were chosen by reading their names, and only those which could have a name in Wikidata were looked up. This was done by a language model and has not been checked by a person.

## Implications

Wikidata has 350 pairs of matched properties where one is a subclass of the other. For 303 the implication follows from π-Base, and for the other 47 π-Base has a counterexample. The 47 come from five statements of Wikidata:

- *path-connected space* is a subclass of *locally path-connected space*
- *simply connected space* is a subclass of *locally simply connected space*
- *compact space* is a subclass of *locally compact space*
- *locally compact space* is a subclass of *Hausdorff space*
- *pseudonormal space* is a subclass of *regular space*, and *normal space* of *pseudonormal space*

The first two are wrong. The others hold for some authors, who ask that a compact, locally compact or normal space is Hausdorff, but not with the definitions of π-Base.

In the other direction, 758 of the 1,061 implications of π-Base are not in Wikidata.
