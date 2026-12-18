import unittest
from nb_screen_awards import joiner as j


def r(id, prog, amt, ccy="EUR", stage=j.ALLOCATED, title="X", text=""):
    return dict(source="t", id=id, programme=prog, title=title, company="", country="", stage=stage,
                amount=amt, currency=ccy, currency_inferred=False, date="", marker_text=title + " " + text)


class Count(unittest.TestCase):
    def test_single(self):
        res = j.count_programme([r("a", "P", 100)])
        self.assertEqual(res["floor"], {"EUR": 100}); self.assertEqual(res["ceiling"], {"EUR": 100})
    def test_allocated_vs_disbursed_counts_decision_only(self):
        res = j.count_programme([r("a", "P", 150000, "SEK"), r("b", "P", 10000, "SEK", j.DISBURSED)])
        self.assertEqual(res["floor"], {"SEK": 150000}); self.assertIn("ALLOCATED_VS_DISBURSED", res["flags"])
        self.assertEqual(res["disbursed_reported"], {"SEK": 10000}); self.assertEqual(res["aside_ids"], ["b"])
    def test_duplicate_record_once(self):
        res = j.count_programme([r("a", "P", 425000), r("b", "P", 425000)])
        self.assertEqual(res["ceiling"], {"EUR": 425000}); self.assertIn("DUPLICATE_RECORD", res["flags"])
    def test_instalments_summed(self):
        res = j.count_programme([r("a", "P", 115, "ISK", j.DISBURSED, "G (Greiðsla 1/2)"),
                                 r("b", "P", 518, "ISK", j.DISBURSED, "G (greiðsla 2/2)")])
        self.assertEqual(res["floor"], {"ISK": 633}); self.assertIn("INSTALMENTS_SUMMED", res["flags"])
    def test_snapshot_latest(self):
        res = j.count_programme([r("a", "P", 110000, text="SNAPSHOT 1 of 2"), r("b", "P", 160000, text="SNAPSHOT 2 of 2")])
        self.assertEqual(res["ceiling"], {"EUR": 160000}); self.assertEqual(res["counted_ids"], ["b"])
    def test_total_equals_parts(self):
        res = j.count_programme([r("a", "P", 300), r("b", "P", 100), r("c", "P", 200)])
        self.assertEqual(res["ceiling"], {"EUR": 300}); self.assertIn("TOTAL_EQUALS_PARTS", res["flags"])
    def test_unresolved_floor_ceiling(self):
        res = j.count_programme([r("a", "P", 52875000, "NOK"), r("b", "P", 8675000, "NOK")])
        self.assertEqual(res["floor"], {"NOK": 52875000}); self.assertEqual(res["ceiling"], {"NOK": 61550000})
        self.assertIn("MULTIPLE_UNRESOLVED", res["flags"])
    def test_currencies_not_added(self):
        res = j.count_programme([r("a", "P", 1, "EUR"), r("b", "P", 2, "NOK")])
        self.assertEqual(res["floor"], {"EUR": 1, "NOK": 2}); self.assertIn("MULTI_CURRENCY_NOT_ADDED", res["flags"])
    def test_aggregate_not_counted(self):
        res = j.count_programme([r("a", "P", 999, stage=j.NOT_COUNTED)])
        self.assertEqual(res["floor"], {}); self.assertIn("ROWS_NOT_COUNTED", res["flags"])
    def test_missing_amount_not_counted(self):
        self.assertEqual(j.count_programme([r("a", "P", None)])["floor"], {})


class Titles(unittest.TestCase):
    def test_norm_article_punct(self): self.assertEqual(j.norm("The Devil's Star"), "devil s star")
    def test_alias_bracket(self): self.assertIn("hulluna sinua rakastan", j.aliases("You Crazy Thing (Hulluna sinua rakastan)"))
    def test_generic_alias_dropped(self): self.assertNotIn("season 3", j.aliases("Something (season 3)"))
    def test_instalment_alias_dropped(self): self.assertNotIn("greiðsla 1 2", j.aliases("Greenland Migration (Greiðsla 1/2)"))
    def test_cluster_by_alias(self):
        recs = [r("a", "P1", 1, title="You Crazy Thing (Hulluna sinua rakastan)"), r("b", "P2", 2, title="Hulluna sinua rakastan")]
        self.assertEqual(len(j.cluster(recs)), 1)
    def test_no_fuzzy(self):
        self.assertEqual(len(j.cluster([r("a", "P1", 1, title="Fjord"), r("b", "P2", 1, title="Fjords")])), 2)
