import unittest
from nb_screen_awards import ids


class FI(unittest.TestCase):
    def test_author_business_id(self): self.assertTrue(ids.fi_ytunnus("3560780-6")[0])
    def test_yellow_film(self): self.assertTrue(ids.fi_ytunnus("2167608-5")[0])
    def test_wrong_check_digit(self): self.assertFalse(ids.fi_ytunnus("3560780-5")[0])
    def test_no_hyphen(self): self.assertFalse(ids.fi_ytunnus("35607806")[0])
    def test_six_digit_body_padded(self): self.assertTrue(ids.fi_ytunnus("0737546-2")[0])
    def test_remainder_one_rejected(self):
        # body whose weighted sum mod 11 == 1 is never issued
        for n in range(1000000, 1000200):
            b = str(n)
            s = sum(int(d) * w for d, w in zip(b, (7, 9, 10, 5, 8, 4, 2)))
            if s % 11 == 1:
                for c in range(10):
                    self.assertFalse(ids.fi_ytunnus(b + "-" + str(c))[0])
                return
        self.fail("no remainder-1 body found")


class SE(unittest.TestCase):
    MAC = ["556808-3256", "556559-3703", "556757-2390", "556847-6922", "556956-2670",
           "556880-0691", "559240-2431", "556371-7585", "559213-6500", "556744-3931"]
    def test_all_mac_numbers_pass_luhn(self):
        for n in self.MAC:
            self.assertTrue(ids.se_orgnr(n)[0], n)
    def test_without_hyphen(self): self.assertTrue(ids.se_orgnr("5568083256")[0])
    def test_bad_luhn(self): self.assertFalse(ids.se_orgnr("556808-3257")[0])
    def test_bad_length(self): self.assertFalse(ids.se_orgnr("55680-3256")[0])
    def test_sf_studios(self): self.assertTrue(ids.se_orgnr("556600-3397")[0])


class NO(unittest.TestCase):
    def test_brreg_known(self): self.assertTrue(ids.no_orgnr("916562128")[0])
    def test_bad_check(self): self.assertFalse(ids.no_orgnr("916562129")[0])
    def test_spaces(self): self.assertTrue(ids.no_orgnr("916 562 128")[0])
    def test_length(self): self.assertFalse(ids.no_orgnr("91656212")[0])
    def test_check_ten_never_issued(self):
        for n in range(10000000, 10000300):
            b = str(n)
            s = sum(int(a) * w for a, w in zip(b, (3, 2, 7, 6, 5, 4, 3, 2)))
            if 11 - s % 11 == 10:
                for c in range(10):
                    self.assertFalse(ids.no_orgnr(b + str(c))[0])
                return
        self.fail("no check-10 body found")


class DK(unittest.TestCase):
    def test_valid(self): self.assertTrue(ids.dk_cvr("10150817")[0])
    def test_invalid(self): self.assertFalse(ids.dk_cvr("10150818")[0])
    def test_leading_zero(self): self.assertFalse(ids.dk_cvr("01234567")[0])
    def test_length(self): self.assertFalse(ids.dk_cvr("1015081")[0])


class Formats(unittest.TestCase):
    def test_ee_ok(self): self.assertTrue(ids.ee_registrikood("10461854")[0])
    def test_ee_bad_prefix(self): self.assertFalse(ids.ee_registrikood("30461854")[0])
    def test_lv_ok(self): self.assertTrue(ids.lv_regnr("40003343663")[0])
    def test_lv_locomotive(self): self.assertTrue(ids.lv_regnr("40003442349")[0])
    def test_lv_short(self): self.assertFalse(ids.lv_regnr("4000334366")[0])
    def test_lt_ok(self): self.assertTrue(ids.lt_kodas("302654724")[0])
    def test_lt_bad(self): self.assertFalse(ids.lt_kodas("30265472")[0])
    def test_is_ok(self): self.assertTrue(ids.is_kennitala("6610120800")[0])
    def test_is_person_range_rejected(self): self.assertFalse(ids.is_kennitala("0101302989")[0])


class Dispatch(unittest.TestCase):
    def test_sentinel(self): self.assertIsNone(ids.check("SE", "NOT_IN_AWARD_RECORD")[0])
    def test_withheld(self): self.assertIsNone(ids.check("IS", "WITHHELD_IS_SKATTURINN_TERMS")[0])
    def test_empty(self): self.assertIsNone(ids.check("FI", "")[0])
    def test_unknown_country(self): self.assertIsNone(ids.check("XX", "123")[0])
    def test_lowercase_country(self): self.assertTrue(ids.check("se", "556808-3256")[0])
