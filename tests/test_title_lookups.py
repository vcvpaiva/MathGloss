import csv

from scripts.building import check_title_lookups as c


def test_redirected_titles_are_set_aside(tmp_path):
    src = tmp_path / "a.csv"
    src.write_text("Wikidata ID,nlab,nlab link\nQ1,evaluation map,x\nQ2,oblong number,y\nQ3,Bernoulli numbers,z\n",
                   encoding="utf-8")
    names = {"Q1": ["initial topology"], "Q2": ["pronic number", "oblong number"], "Q3": ["Bernoulli number"]}
    out, review = tmp_path / "out.csv", tmp_path / "review.csv"
    c.main(["--alignment", str(src), "--out", str(out), "--review", str(review)], fetch=lambda ids: names)
    rows = lambda p: [r[1] for r in csv.reader(p.open(encoding="utf-8"))][1:]
    assert rows(out) == ["oblong number", "Bernoulli numbers"]
    assert rows(review) == ["evaluation map"]
