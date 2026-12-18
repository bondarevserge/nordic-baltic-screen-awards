"""Company-ID format and checksum validators (stdlib only).

check(country, value) -> (ok: bool, reason: str). A sentinel such as
NOT_IN_AWARD_RECORD is reported separately by is_sentinel(); it is not an ID.
"""
import re

SENTINELS = ("NOT_", "UNVERIFIED", "N/A", "AMBIG", "WITHHELD")


def is_sentinel(value):
    v = (value or "").strip().upper()
    return (not v) or v.startswith(SENTINELS)


def _digits(value):
    return re.sub(r"[\s\-]", "", value or "")


def fi_ytunnus(value):
    """Finnish Business ID: 7 digits, hyphen, mod-11 check digit."""
    m = re.fullmatch(r"(\d{6,7})-(\d)", (value or "").strip())
    if not m:
        return False, "FI format: expected NNNNNNN-C"
    body = m.group(1).zfill(7)
    s = sum(int(d) * w for d, w in zip(body, (7, 9, 10, 5, 8, 4, 2)))
    r = s % 11
    if r == 1:
        return False, "FI mod-11: remainder 1 is never issued"
    c = 0 if r == 0 else 11 - r
    return (c == int(m.group(2))), "FI mod-11 " + ("PASS" if c == int(m.group(2)) else "FAIL")


def luhn(digits):
    total = 0
    for i, ch in enumerate(reversed(digits)):
        v = int(ch)
        if i % 2 == 1:
            v *= 2
            if v > 9:
                v -= 9
        total += v
    return total % 10 == 0


def se_orgnr(value):
    """Swedish organisationsnummer: 10 digits (NNNNNN-NNNN), Luhn."""
    d = _digits(value)
    if len(d) == 12 and d.startswith(("16",)):
        d = d[2:]
    if not re.fullmatch(r"\d{10}", d):
        return False, "SE format: expected NNNNNN-NNNN"
    ok = luhn(d)
    return ok, "SE Luhn " + ("PASS" if ok else "FAIL")


def no_orgnr(value):
    """Norwegian organisasjonsnummer: 9 digits, mod-11 weights 3,2,7,6,5,4,3,2."""
    d = _digits(value)
    if not re.fullmatch(r"\d{9}", d):
        return False, "NO format: expected 9 digits"
    s = sum(int(a) * w for a, w in zip(d[:8], (3, 2, 7, 6, 5, 4, 3, 2)))
    c = 11 - s % 11
    if c == 11:
        c = 0
    if c == 10:
        return False, "NO mod-11: check value 10 is never issued"
    return c == int(d[8]), "NO mod-11 " + ("PASS" if c == int(d[8]) else "FAIL")


def dk_cvr(value):
    """Danish CVR: 8 digits, weighted sum 2,7,6,5,4,3,2,1 divisible by 11."""
    d = _digits(value)
    if not re.fullmatch(r"\d{8}", d) or d[0] == "0":
        return False, "DK format: expected 8 digits, no leading zero"
    s = sum(int(a) * w for a, w in zip(d, (2, 7, 6, 5, 4, 3, 2, 1)))
    return s % 11 == 0, "DK mod-11 " + ("PASS" if s % 11 == 0 else "FAIL")


def ee_registrikood(value):
    d = _digits(value)
    ok = bool(re.fullmatch(r"[1789]\d{7}", d))
    return ok, "EE format " + ("PASS" if ok else "FAIL: expected 8 digits starting 1, 7, 8 or 9")


def lv_regnr(value):
    d = _digits(value)
    ok = bool(re.fullmatch(r"[4-9]\d{10}", d))
    return ok, "LV format " + ("PASS" if ok else "FAIL: expected 11 digits, legal-entity range")


def lt_kodas(value):
    d = _digits(value)
    ok = bool(re.fullmatch(r"\d{9}", d))
    return ok, "LT format " + ("PASS" if ok else "FAIL: expected 9 digits")


def is_kennitala(value):
    d = _digits(value)
    ok = bool(re.fullmatch(r"[4-7]\d{9}", d))
    return ok, "IS format " + ("PASS" if ok else "FAIL: expected 10 digits, company range 4-7")


VALIDATORS = {"FI": fi_ytunnus, "SE": se_orgnr, "NO": no_orgnr, "DK": dk_cvr,
              "EE": ee_registrikood, "LV": lv_regnr, "LT": lt_kodas, "IS": is_kennitala}

CHECKSUM_COUNTRIES = ("FI", "SE", "NO", "DK")


def check(country, value):
    country = (country or "").upper()
    if is_sentinel(value):
        return None, "sentinel or empty: not an ID"
    fn = VALIDATORS.get(country)
    if fn is None:
        return None, "no validator for " + country
    return fn(value.strip())
