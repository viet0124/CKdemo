from collections import Counter
import unittest
from src.core.interfaces import examples
from src.symbolic.tasks import partitions, last_letters, coin_answer, extract_letter, extract_coin


class Symbolic(unittest.TestCase):
    def test_oracles(self):
        self.assertEqual(last_letters(["Amy", "Brown", "Lee"]), "yne")
        self.assertEqual(coin_answer([1, 0, 1]), "yes")
        self.assertEqual(coin_answer([0, 0, 1]), "no")

    def test_domains_balance_uniqueness(self):
        for b in ("last_letter", "coin_flip"):
            sets = partitions(b, 150, 42, 4)
            self.assertEqual(sets, partitions(b, 150, 42, 4))
            all_items = sum(sets.values(), [])
            self.assertEqual(len({s.question for s in all_items}), 156)
            self.assertFalse({s.question for s in all_items} & {x["question"] for x in examples(b)})
            self.assertEqual(Counter(s.length for s in sets["main"]), {2: 50, 3: 50, 4: 50})
            if b == "coin_flip":
                for size in (2, 3, 4):
                    self.assertEqual(Counter(s.gold for s in sets["main"] if s.length == size), {
                                     "yes": 25, "no": 25})
                for s in all_items:
                    self.assertEqual(s.gold, coin_answer([int(c) for c in s.pattern]))
                    self.assertEqual(extract_coin("The answer is "+s.gold, s), s.gold)
            else:
                for s in all_items:
                    self.assertEqual(s.gold, last_letters(s.question.split('"')[1].split()))
                    self.assertEqual(extract_letter(s.gold.upper(), s), s.gold)
