import io
import unittest
from nb_screen_awards import data, ids, joiner, schema


class Bundled(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p, cls.c, cls.j = data.pilot(), data.captures(), data.joins()
        cls.cl = joiner.build_clusters(cls.p, cls.c)
    def test_pilot_128(self): self.assertEqual(len(self.p), 128)
    def test_captures_408(self): self.assertEqual(len(self.c), 408)
    def test_joins_40(self): self.assertEqual(len(self.j), 40)
    def test_pilot_schema(self): self.assertEqual(schema.validate_pilot(self.p), [])
    def test_capture_schema(self): self.assertEqual(schema.validate_captures(self.c), [])
    def test_join_schema(self): self.assertEqual(schema.validate_joins(self.j), [])
    def test_joiner_reproduces_40(self): self.assertEqual(sum(k["n_programmes"] >= 2 for k in self.cl), 40)
    def test_joiner_14_in_three_plus(self): self.assertEqual(sum(k["n_programmes"] >= 3 for k in self.cl), 14)
    def test_joiner_same_programme_sets_as_r2(self):
        want = sorted(tuple(sorted(x["programmes"].split(" | "))) for x in self.j)
        got = sorted(tuple(k["programmes"]) for k in self.cl if k["n_programmes"] >= 2)
        self.assertEqual(got, want)
    def test_primary_ids_pass_checks(self):
        for x in self.p:
            if x["r3_registry_status"].startswith("PRIMARY_REGISTER"):
                self.assertNotEqual(ids.check(x["country"], x["r3_local_registry_id"])[0], False, x["record_id"])
    def test_strict_coverage_104(self):
        n = sum(x["r3_registry_status"] in ("PRIMARY_REGISTER_R2", "PRIMARY_REGISTER_MAC_2026_12_18") for x in self.p)
        self.assertEqual(n, 104)
    def test_lt_secondary_never_primary(self):
        for x in self.p:
            if x["country"] == "LT":
                self.assertFalse(x["r3_registry_status"].startswith("PRIMARY"), x["record_id"])
    def test_lt_secondary_count(self):
        self.assertEqual(sum(x["r3_registry_status"] == "secondary_index_unconfirmed_jar_http500" for x in self.p), 7)
    def test_locomotive_held(self):
        x = [y for y in self.p if y["record_id"] == "COMP-P08"][0]
        self.assertEqual(x["r3_registry_status"], "HELD_NAME_MISMATCH")
    def test_iceland_numbers_withheld(self):
        for x in self.p:
            if x["country"] == "IS":
                self.assertFalse(ids.check("IS", x["r3_local_registry_id"])[0], x["record_id"])
    def test_iceland_rows_from_film_centre(self):
        for x in self.p:
            if x["country"] == "IS":
                self.assertTrue("kvikmyndamidstod.is" in x["source_url"] or "coe.int" in x["source_url"])
    def test_no_skatturinn_award_rows(self):
        self.assertFalse(any("skatturinn" in x["source_url"] for x in self.p + self.c))
    def test_in_my_hand_counted_once(self):
        k = [k for k in self.cl if k["key"] == "in my hand"][0]
        self.assertEqual(k["floor"], {"SEK": 150000.0})
    def test_greenland_instalments(self):
        k = [k for k in self.cl if k["key"] == "greenland migration"][0]
        self.assertEqual(k["floor"], {"ISK": 633767188.0})
    def test_floor_never_above_ceiling(self):
        for k in self.cl:
            for c, v in k["floor"].items():
                self.assertLessEqual(v, k["ceiling"][c] + 0.5)
    def test_mac_provenance_recorded(self):
        for x in self.p:
            if x["r3_registry_status"].startswith("PRIMARY_REGISTER_MAC"):
                self.assertIn("18 Dec 2026", x["r3_registry_provenance"])
    def test_coverage_table_total(self):
        tot = [r for r in data.coverage() if r["country"] == "ALL"][0]
        self.assertEqual((tot["company_rows"], tot["register_strict"], tot["register_or_first_party_or_held"]), ("126", "104", "115"))


class Rules(unittest.TestCase):
    def _row(self, **kw):
        x = dict(data.pilot()[0]); x.update(kw); return x
    def test_rejects_skatturinn_source(self):
        x = self._row(country="IS", source_url="https://www.skatturinn.is/x", r3_local_registry_id="WITHHELD", local_registry_id="WITHHELD",
                      registry_id_source="", r3_registry_provenance="", r2_change_note="", notes="")
        self.assertTrue(any("Skatturinn" in p for p in schema.validate_pilot([x])))
    def test_rejects_unwithheld_kennitala(self):
        x = self._row(country="IS", source_url="https://www.kvikmyndamidstod.is/x", r3_local_registry_id="6610120800")
        self.assertTrue(any("withhold" in p for p in schema.validate_pilot([x])))
    def test_rejects_bad_primary_checksum(self):
        x = self._row(country="SE", r3_registry_status="PRIMARY_REGISTER_MAC_2026_12_18", r3_local_registry_id="556808-3257")
        self.assertTrue(any("fails check" in p for p in schema.validate_pilot([x])))
    def test_rejects_duplicate_ids(self):
        x = data.pilot()[0]
        self.assertTrue(any("duplicate" in p for p in schema.validate_pilot([x, dict(x)])))
    def test_rejects_unknown_stage(self):
        self.assertTrue(schema.validate_pilot([self._row(award_stage="maybe")]))
    def test_rejects_amount_without_currency(self):
        self.assertTrue(schema.validate_pilot([self._row(amount_value_parsed="5", currency="")]))
    def test_rejects_short_join(self):
        self.assertTrue(schema.validate_joins([dict(project_key="k", n_programmes="1", programmes="A", titles_as_printed="", in_round1_pilot="")]))
    def test_rejects_missing_column(self):
        self.assertTrue(schema.validate_captures([{"capture_id": "x"}]))
