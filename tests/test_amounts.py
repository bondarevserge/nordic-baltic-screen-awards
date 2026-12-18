import unittest
from nb_screen_awards import amounts as a


class Parse(unittest.TestCase):
    def test_space_thousands(self): self.assertEqual(a.parse("2 500 000")[0], 2500000)
    def test_dot_thousands_kr(self): self.assertEqual(a.parse("1.554.312 kr.")[0], 1554312)
    def test_dot_thousands(self): self.assertEqual(a.parse("350.000")[0], 350000)
    def test_code_comma(self): self.assertEqual(a.parse("EUR 425,000")[0], 425000)
    def test_euro_sign(self): self.assertEqual(a.parse("€127 000")[0], 127000)
    def test_kronor(self): self.assertEqual(a.parse("17 731 250 kronor")[0], 17731250)
    def test_million(self): self.assertEqual(a.parse("DKK 12.802 million / approx. EUR 1.71 million")[0], 12802000)
    def test_malformed_not_parsed(self): self.assertEqual(a.parse("1.400.00"), (None, "not_parsed"))
    def test_mixed_separators_not_parsed(self): self.assertIsNone(a.parse("1.400 000")[0])
    def test_text_not_parsed(self): self.assertIsNone(a.parse("not captured")[0])
    def test_empty(self): self.assertEqual(a.parse(""), (None, "empty"))
    def test_plain(self): self.assertEqual(a.parse("150000"), (150000, "plain"))


class Currency(unittest.TestCase):
    def test_inferred_nok(self): self.assertEqual(a.currency("NOK (column prints no unit; fund practice)"), ("NOK", True))
    def test_explicit(self): self.assertEqual(a.currency("SEK"), ("SEK", False))
    def test_inferred_dkk(self): self.assertEqual(a.currency("DKK (inferred; table prints no unit)"), ("DKK", True))
    def test_none(self): self.assertEqual(a.currency(""), ("", False))
