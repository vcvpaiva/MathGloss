#!/usr/bin/env python3
"""Re-choose the term and link of each source in an existing database.csv.

Use this when only the choice among matches has changed. The set of concepts,
their labels and any entry corrected by hand (a link that is not in the
alignment tables) are left as they are, and no network access is needed.

    python -m scripts.building.refresh_links \\
        --database data/database.csv --alignments data/alignments/compiled
"""
import argparse
import csv
import os
from collections import defaultdict

from scripts.building.best_match import choose_best
from scripts.building.build_database import read_alignment


def refresh(database, alignments):
    found = defaultdict(list)
    for fname in sorted(os.listdir(alignments)):
        if fname.endswith('.csv'):
            source, rows, _ = read_alignment(os.path.join(alignments, fname))
            for key, name, link in rows:
                found[(source, key)].append((name, link))
    with open(database, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames, list(reader)
    changes = []
    for row in rows:
        for source in (h[:-5] for h in fields if h.endswith(' Name')):
            old = (row[f'{source} Name'], row[f'{source} Link'])
            cands = found.get((source, row['Wikidata ID']), [])
            if not old[1] or old[1] not in {c[1] for c in cands}:
                continue  # empty, or corrected by hand
            new = choose_best(cands, row['Wikidata Label'])
            if new[1] and new != old:
                row[f'{source} Name'], row[f'{source} Link'] = new
                changes.append((row['Wikidata ID'], row['Wikidata Label'], source, *old, *new))
    return fields, rows, changes


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--database', default='data/database.csv')
    ap.add_argument('--alignments', default='data/alignments/compiled')
    ap.add_argument('--changes', help='Optional CSV listing every change made')
    args = ap.parse_args()
    fields, rows, changes = refresh(args.database, args.alignments)
    with open(args.database, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    if args.changes:
        with open(args.changes, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Wikidata ID', 'Label', 'Source', 'Old term', 'Old link', 'New term', 'New link'])
            writer.writerows(changes)
    print(f'{len(rows)} concepts, {len(changes)} entries changed')


if __name__ == '__main__':
    main()
