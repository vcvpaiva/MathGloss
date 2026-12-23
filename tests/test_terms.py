import csv
import tempfile
import unittest
from pathlib import Path

from scripts.building.build_entry_pages import generate_pages, load_more_terms
from scripts.building.build_terms import FIELDS, all_terms


class TermsTest(unittest.TestCase):
    def test_every_term_is_listed_and_on_the_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / 'a').mkdir()
            (tmp / 'a' / 'nlab_layer_compiled.csv').write_text(
                'Wikidata ID,Title,Link,Label\n'
                'Q1,circle,http://x/circle,circle\n'
                'Q1,1-sphere,http://x/1-sphere,circle\n'
                'Q1,1-sphere,http://x/1-sphere,circle\n'
                'Q1,circle > history,http://x/old,circle\n'
                'Q2,line,http://x/line,line\n')
            (tmp / 'db.csv').write_text(
                'Wikidata ID,Wikidata Label,nLab Name,nLab Link,Mathlib Name,Mathlib Link\n'
                'Q1,Circle,circle,http://x/circle,by hand,http://y/h\n')
            rows = all_terms(tmp / 'db.csv', tmp / 'a')
            self.assertEqual([r[2:] for r in rows], [
                ['nLab', 'circle', 'http://x/circle', 'yes'],
                ['nLab', '1-sphere', 'http://x/1-sphere', 'no'],
                ['Mathlib', 'by hand', 'http://y/h', 'yes']])
            with open(tmp / 'terms.csv', 'w', newline='') as f:
                csv.writer(f).writerows([FIELDS, *rows])
            generate_pages(tmp / 'db.csv', tmp / 'out', False, {}, load_more_terms(tmp / 'terms.csv'))
            page = (tmp / 'out' / 'Q1.html').read_text()
            self.assertIn('nLab</strong>, other terms: <a href="http://x/1-sphere"', page)
            self.assertNotIn('history', page)


if __name__ == '__main__':
    unittest.main()
