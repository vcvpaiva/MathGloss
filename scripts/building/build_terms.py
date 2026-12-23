#!/usr/bin/env python3
"""List every term matched to a concept of the database.

database.csv has room for one term and one link per source and concept. When
several terms of a source are matched to the same Wikidata item, the others are
not shown there. This script writes all of them to one table, with a row for
each term: Wikidata ID, Wikidata Label, Source, Term, Link and In database.csv
("yes" for the term which database.csv shows, which comes first).

A second term may be a synonym ("circumcircle" and "circumscribe") or a special
case, and the table does not say which.

    python -m scripts.building.build_terms \\
        --database data/database.csv --alignments data/alignments/compiled \\
        --out data/terms.csv
"""
import argparse
import csv
import os
import re
from collections import defaultdict

from scripts.building.build_database import read_alignment

FIELDS = ['Wikidata ID', 'Wikidata Label', 'Source', 'Term', 'Link', 'In database.csv']


def all_terms(database, alignments):
    found = defaultdict(list)
    for fname in sorted(os.listdir(alignments)):
        if fname.endswith('_layer_compiled.csv'):
            source, rows, _ = read_alignment(os.path.join(alignments, fname))
            for key, term, link in rows:
                found[(source, key)].append((term, link))
    out = []
    with open(database, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        sources = [h[:-5] for h in reader.fieldnames if h.endswith(' Name')]
        for row in reader:
            qid, label = row['Wikidata ID'], row['Wikidata Label']
            for source in sources:
                shown = (row[f'{source} Name'], row[f'{source} Link'])
                seen = set()
                if any(shown):
                    out.append([qid, label, source, *shown, 'yes'])
                    seen.add(shown)
                for term, link in found.get((source, qid), []):
                    # old edit histories of the nLab are not terms
                    if (term, link) in seen or re.search(r'>\s*history\s*$', term):
                        continue
                    seen.add((term, link))
                    out.append([qid, label, source, term, link, 'no'])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--database', default='data/database.csv')
    ap.add_argument('--alignments', default='data/alignments/compiled')
    ap.add_argument('--out', default='data/terms.csv')
    args = ap.parse_args()
    rows = all_terms(args.database, args.alignments)
    with open(args.out, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        writer.writerows(rows)
    more = sum(r[-1] == 'no' for r in rows)
    print(f'{len(rows)} terms, {more} of them not in database.csv')


if __name__ == '__main__':
    main()
