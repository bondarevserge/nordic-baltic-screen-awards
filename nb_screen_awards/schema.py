"""Schema checks for the bundled tables. validate_* return a list of problem strings."""
import re
from . import ids

COUNTRIES = {"FI", "SE", "NO", "DK", "IS", "EE", "LV", "LT"}
PILOT_REQUIRED = ["record_id", "country", "program_id", "project_title", "project_cluster",
                  "local_company", "local_registry_id", "award_stage", "amount_as_published",
                  "amount_value_parsed", "currency", "source_url", "evidence_level",
                  "r3_local_registry_id", "r3_registry_status", "r3_registry_provenance", "r3_checksum"]
PILOT_STAGES = {"decision_or_commitment", "disbursed_or_paid"}
R3_STATUSES = {"PRIMARY_REGISTER_R2", "PRIMARY_REGISTER_MAC_2026_12_18",
               "PRIMARY_REGISTER_MAC_NAME_VARIANT", "FIRST_PARTY_AWARD_RECORD",
               "HELD_NAME_MISMATCH", "HELD_CHECKSUM_FAIL",
               "secondary_index_unconfirmed_jar_http500", "NONE", "NO_COMPANY_ROW"}
CAPTURE_REQUIRED = ["capture_id", "target", "program_id", "project_title", "local_company",
                    "stage", "amount_as_published", "currency", "source_url", "evidence_level"]
CAPTURE_STAGES = {"decision_or_commitment", "aggregate_decision", "aggregate_paid", "status_only",
                  "not_published", "listing_no_amount", "blocked", "cancelled"}
JOIN_REQUIRED = ["project_key", "n_programmes", "programmes", "titles_as_printed", "in_round1_pilot"]
ICELAND_FORBIDDEN_HOSTS = ("skatturinn.is",)
ICELAND_ALLOWED_AWARD_HOSTS = ("kvikmyndamidstod.is", "stjornarradid.is", "government.is", "coe.int")


def _missing(rows, required, label):
    if not rows:
        return [label + ": table is empty"]
    miss = [c for c in required if c not in rows[0]]
    return [label + ": missing column " + c for c in miss]


def validate_pilot(rows):
    p = _missing(rows, PILOT_REQUIRED, "pilot")
    if p:
        return p
    seen = set()
    for x in rows:
        rid = x["record_id"]
        if rid in seen:
            p.append(rid + ": duplicate record_id")
        seen.add(rid)
        if x["country"] not in COUNTRIES:
            p.append(rid + ": unknown country " + x["country"])
        if x["award_stage"] not in PILOT_STAGES:
            p.append(rid + ": unknown award_stage " + x["award_stage"])
        if x["r3_registry_status"] not in R3_STATUSES:
            p.append(rid + ": unknown r3_registry_status " + x["r3_registry_status"])
        v = x["amount_value_parsed"].strip()
        if v and not re.fullmatch(r"\d+(\.\d+)?", v):
            p.append(rid + ": amount_value_parsed not numeric")
        if v and not x["currency"].strip():
            p.append(rid + ": amount without currency")
        if not x["source_url"].strip():
            p.append(rid + ": no source_url")
        st = x["r3_registry_status"]
        rid_val = x["r3_local_registry_id"]
        if st.startswith("PRIMARY_REGISTER") and x["country"] != "IS":
            ok, why = ids.check(x["country"], rid_val)
            if ok is False:
                p.append(rid + ": primary register ID fails check (" + why + ")")
        if x["country"] == "IS":
            if any(h in x["source_url"] for h in ICELAND_FORBIDDEN_HOSTS):
                p.append(rid + ": Iceland award row sourced from Skatturinn (not allowed)")
            if not any(h in x["source_url"] for h in ICELAND_ALLOWED_AWARD_HOSTS):
                p.append(rid + ": Iceland award row not from a published Ministry/Film Centre list")
            for col in ("local_registry_id", "r3_local_registry_id", "registry_id_source",
                        "r3_registry_provenance", "r2_change_note", "notes"):
                if re.search(r"(?<![\d.])[4-7]\d{5}-?\d{4}(?![\d.])", x.get(col, "")):
                    p.append(rid + ": Iceland register number present in " + col + " (bundle must withhold)")
    return p


def validate_captures(rows):
    p = _missing(rows, CAPTURE_REQUIRED, "captures")
    if p:
        return p
    seen = set()
    for x in rows:
        cid = x["capture_id"]
        if cid in seen:
            p.append(cid + ": duplicate capture_id")
        seen.add(cid)
        if x["stage"] not in CAPTURE_STAGES:
            p.append(cid + ": unknown stage " + x["stage"])
        if any(h in x["source_url"] for h in ICELAND_FORBIDDEN_HOSTS):
            p.append(cid + ": sourced from Skatturinn (not allowed)")
    return p


def validate_joins(rows):
    p = _missing(rows, JOIN_REQUIRED, "joins")
    if p:
        return p
    for x in rows:
        n = int(x["n_programmes"])
        if n < 2:
            p.append(x["project_key"] + ": join with fewer than 2 programmes")
        if len([s for s in x["programmes"].split(" | ") if s]) != n:
            p.append(x["project_key"] + ": n_programmes does not match programmes list")
    return p
