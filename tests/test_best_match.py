import unittest

from scripts.building.best_match import choose_best


def best(terms, label):
    return choose_best([(t, "https://example.org/" + t) for t in terms], label)[0]


class BestMatch(unittest.TestCase):
    def test_exact_beats_special_case_in_any_order(self):
        terms = ["Lie algebra", "Lie algebra homomorphism", "abelian Lie algebra"]
        self.assertEqual(best(terms, "Lie algebra"), "Lie algebra")
        self.assertEqual(best(terms[::-1], "Lie algebra"), "Lie algebra")

    def test_qualifier_and_plural_are_ignored(self):
        self.assertEqual(best(["PRO", "PROP"], "PROP (category theory)"), "PROP")
        self.assertEqual(best(["Euler polynomial", "Bernoulli polynomial"], "Bernoulli polynomials"), "Bernoulli polynomial")

    def test_word_order_matters_for_exactness(self):
        self.assertEqual(best(["function complex", "complex function"], "complex function"), "complex function")

    def test_history_pages_come_last(self):
        self.assertEqual(best(["Pontryagin duality > history", "Pontrjagin dual"], "Pontryagin duality"), "Pontrjagin dual")

    def test_old_camel_case_label(self):
        self.assertEqual(best(["identification", "equivalence relation"], "EquivalenceRelation"), "equivalence relation")

    def test_without_an_exact_name_the_choice_is_unchanged(self):
        terms = ["non-uniformly continuous function", "uniformly continuous"]
        self.assertEqual(best(terms, "uniformly continuous function"), "uniformly continuous")

    def test_no_label_keeps_a_candidate(self):
        self.assertEqual(best(["group"], ""), "group")


if __name__ == "__main__":
    unittest.main()
