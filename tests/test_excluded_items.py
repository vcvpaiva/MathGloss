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
