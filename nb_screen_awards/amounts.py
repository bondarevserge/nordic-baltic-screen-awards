"""Parse printed amounts and currencies without guessing."""
import re

_CCY = re.compile(r"\b(EUR|NOK|SEK|DKK|ISK)\b")


def currency(field):
    """Return (code or '', inferred: bool)."""
    f = field or ""
    m = _CCY.search(f.upper())
    inferred = ("inferred" in f.lower()) or ("prints no unit" in f.lower()) or ("practice" in f.lower())
    return (m.group(1) if m else ""), inferred


def parse(text):
    """Return (value or None, rule). Accepts '2 500 000', '1.554.312 kr.', '350.000',
    'EUR 425,000', 'DKK 12.802 million'. Anything else -> (None, 'not_parsed')."""
    t = (text or "").replace("\u00a0", " ").strip()
    if not t:
        return None, "empty"
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(million|mio|mill\.)", t, re.I)
    if m:
        return round(float(m.group(1).replace(",", ".")) * 1_000_000), "million"
    t2 = re.sub(r"^(EUR|NOK|SEK|DKK|ISK|€)\s*", "", t, flags=re.I)
    t2 = re.sub(r"\s*(kronor|kr\.?|EUR|NOK|SEK|DKK|ISK|€)\s*$", "", t2, flags=re.I).strip()
    if re.fullmatch(r"\d+", t2):
        return int(t2), "plain"
    if re.fullmatch(r"\d{1,3}(?:([ .,])\d{3})(?:\1\d{3})*", t2):
        return int(re.sub(r"[ .,]", "", t2)), "thousands_separator"
    return None, "not_parsed"
