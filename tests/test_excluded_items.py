import csv
import json

from scripts.building import mapper_new


def test_film_is_not_matched(tmp_path):
    layer = tmp_path / "layer1.csv"
    layer.write_text("qid,label\nQ111033323,Scheme\nQ1155772,scheme\n", encoding="utf-8")
    terms = tmp_path / "terms.csv"
    terms.write_text("title,link\nscheme,http://example.org/scheme\n", encoding="utf-8")
    cache = tmp_path / "p31.json"

    def match():
        mapper_new.main(["--csv", str(terms), "--layers", str(layer),
                         "--outdir", str(tmp_path), "--p31-cache", str(cache)])
        with open(tmp_path / "terms_layer_matches.csv", encoding="utf-8") as f:
            return [r["Wikidata ID"] for r in csv.DictReader(f)]

    cache.write_text(json.dumps({"Q111033323": ["Q11424"]}), encoding="utf-8")
    assert match() == ["Q1155772"]


def test_two_items_with_the_same_name_are_not_decided(tmp_path):
    layer = tmp_path / "layer1.csv"
    layer.write_text("qid,label\nQ1579914,monad\nQ1630568,monad\n", encoding="utf-8")
    terms = tmp_path / "terms.csv"
    terms.write_text("title,link\nmonad,http://example.org/monad\n", encoding="utf-8")
    mapper_new.main(["--csv", str(terms), "--layers", str(layer), "--outdir", str(tmp_path),
                     "--p31-cache", str(tmp_path / "none.json")])
    with open(tmp_path / "terms_layer_matches.csv", encoding="utf-8") as f:
        assert list(csv.DictReader(f)) == []


def test_an_extra_word_makes_another_concept():
    same = mapper_new.same_words
    assert not same("abelian Lie algebra", "Lie algebra")
    assert not same("strict 3-category", "3-category")
    assert not same("quantum field theory", "field theory")
    assert not same("Riemann \u0398 function", "Riemann function")
    assert not same("integration by parts", "Integration by parts operator")
    assert same("sequentially compact", "sequentially compact space")
    assert same("Hilbert theorem 90", "Hilbert's Theorem 90")
    assert same("degree of polynomial", "degree of a polynomial")
