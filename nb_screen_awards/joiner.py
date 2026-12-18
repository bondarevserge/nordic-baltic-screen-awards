"""Cross-programme cluster joiner.

Rows from the pilot table and the captured award rows are merged into projects by exact
normalised title (with bracketed alternate titles as aliases; no fuzzy matching). Within a
project, each programme is counted once:

* aggregate, cancelled, status-only and amount-less rows are never counted;
* if a programme has both a decision/commitment and a disbursement, only the decision is
  counted and the disbursement is reported beside it (allocated-vs-disbursed);
* the same amount and currency seen in several records (one award printed per co-producer,
  or in both the pilot and a capture) is one award;
* explicit instalments (1/2, 2/2, greiðsla, tranche) are summed once each;
* explicit snapshots of one decision count only the latest snapshot;
* any other set of different amounts gives a floor (largest single award) and a ceiling
  (sum), flagged MULTIPLE_UNRESOLVED;
* currencies are never added together.
"""
import re
import unicodedata
from collections import defaultdict

from . import amounts

ALLOCATED = "allocated"
DISBURSED = "disbursed"
NOT_COUNTED = "not_counted"
_STAGE = {"decision_or_commitment": ALLOCATED, "disbursed_or_paid": DISBURSED}
_INSTAL = re.compile(r"(\b\d\s*/\s*\d\b|greiðsla|instal+ment|tranche)", re.I)
_GENERIC = re.compile(r"(greiðsla|single episode|(season|series|sæson|sesong|säsong|kausi|hooaeg)\s*\d+|\d+\s*\d+)( \d+ \d+)?", re.I)
_SNAP = re.compile(r"\bsnapshot\s+(\d+)", re.I)


def norm(t):
    t = unicodedata.normalize("NFKC", t or "").lower().strip()
    t = re.sub(r"^(the|a|an)\s+", "", t)
    t = re.sub(r"[\"'’‘“”„«»:;,.!?()\[\]/\-–—*]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def aliases(t):
    out = {norm(t)}
    for m in re.findall(r"\(([^)]+)\)", t or ""):
        out.add(norm(m))
        out.add(norm(re.sub(r"\([^)]*\)", "", t)))
    return {a for a in out if a and len(a) > 2 and not a.startswith("not published")
            and not _GENERIC.fullmatch(a)}


def records(pilot_rows, capture_rows):
    out = []
    for x in pilot_rows:
        v = x["amount_value_parsed"].strip()
        ccy, inf = amounts.currency(x["currency"])
        out.append(dict(source="pilot", id=x["record_id"], programme=x["program_id"],
                        title=x["project_title"], company=x["local_company"], country=x["country"],
                        stage=_STAGE.get(x["award_stage"], NOT_COUNTED),
                        amount=float(v) if v else None, currency=ccy, currency_inferred=inf,
                        date=x["decision_or_publication_date"],
                        marker_text=x["project_title"] + " " + x.get("notes", "")))
    for x in capture_rows:
        if not x["project_title"] or x["project_title"].startswith("NOT_PUBLISHED"):
            continue
        val, _rule = amounts.parse(x["amount_as_published"])
        ccy, inf = amounts.currency(x["currency"])
        st = ALLOCATED if x["stage"] == "decision_or_commitment" else NOT_COUNTED
        out.append(dict(source="capture", id=x["capture_id"], programme=x["program_id"],
                        title=x["project_title"], company=x["local_company"], country="",
                        stage=st, amount=float(val) if val is not None else None,
                        currency=ccy, currency_inferred=inf, date=x["date_as_published"],
                        marker_text=x["project_title"] + " " + x.get("note", "")))
    return out


def cluster(recs):
    """Union-find over aliases; returns {cluster_key: [records]}."""
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    rec_alias = []
    for r in recs:
        al = sorted(aliases(r["title"]))
        rec_alias.append(al)
        for b in al[1:]:
            parent[find(b)] = find(al[0])
        if al:
            find(al[0])
    groups = defaultdict(list)
    for r, al in zip(recs, rec_alias):
        if al:
            groups[find(al[0])].append(r)
    return dict(groups)


def count_programme(rows):
    """Count one programme's rows inside one project. Returns a dict with per-currency
    floor and ceiling, the flags applied, and the ids counted / set aside."""
    flags = []
    usable = [r for r in rows if r["stage"] in (ALLOCATED, DISBURSED) and r["amount"] is not None and r["currency"]]
    if len(usable) < len(rows):
        flags.append("ROWS_NOT_COUNTED")
    alloc = [r for r in usable if r["stage"] == ALLOCATED]
    disb = [r for r in usable if r["stage"] == DISBURSED]
    if alloc and disb:
        flags.append("ALLOCATED_VS_DISBURSED")
        chosen, aside = alloc, disb
    else:
        chosen, aside = (alloc or disb), []
    result = {"floor": {}, "ceiling": {}, "flags": flags, "counted_ids": [], "aside_ids": [r["id"] for r in aside],
              "disbursed_reported": {}, "stage_counted": chosen[0]["stage"] if chosen else ""}
    for r in aside:
        result["disbursed_reported"][r["currency"]] = result["disbursed_reported"].get(r["currency"], 0) + r["amount"]
    by_ccy = defaultdict(list)
    for r in chosen:
        by_ccy[r["currency"]].append(r)
    if len(by_ccy) > 1:
        flags.append("MULTI_CURRENCY_NOT_ADDED")
    for ccy, rs in by_ccy.items():
        distinct = {}
        for r in rs:
            distinct.setdefault(r["amount"], []).append(r)
        if any(len(v) > 1 for v in distinct.values()):
            flags.append("DUPLICATE_RECORD")
        reps = [v[0] for v in distinct.values()]
        if len(reps) == 1:
            result["floor"][ccy] = result["ceiling"][ccy] = reps[0]["amount"]
            result["counted_ids"].append(reps[0]["id"])
            continue
        snaps = [(int(_SNAP.search(r["marker_text"]).group(1)), r) for r in reps if _SNAP.search(r["marker_text"])]
        if len(snaps) == len(reps):
            latest = max(snaps, key=lambda s: s[0])[1]
            flags.append("SNAPSHOT_LATEST_ONLY")
            result["floor"][ccy] = result["ceiling"][ccy] = latest["amount"]
            result["counted_ids"].append(latest["id"])
            continue
        if all(_INSTAL.search(r["marker_text"]) for r in reps):
            flags.append("INSTALMENTS_SUMMED")
            tot = sum(r["amount"] for r in reps)
            result["floor"][ccy] = result["ceiling"][ccy] = tot
            result["counted_ids"].extend(r["id"] for r in reps)
            continue
        vals = sorted((r["amount"] for r in reps), reverse=True)
        if len(vals) > 2 and abs(vals[0] - sum(vals[1:])) < 0.5:
            flags.append("TOTAL_EQUALS_PARTS")
            result["floor"][ccy] = result["ceiling"][ccy] = vals[0]
            result["counted_ids"].append(max(reps, key=lambda r: r["amount"])["id"])
            continue
        flags.append("MULTIPLE_UNRESOLVED")
        result["floor"][ccy] = vals[0]
        result["ceiling"][ccy] = sum(vals)
        result["counted_ids"].extend(r["id"] for r in reps)
    result["flags"] = sorted(set(flags))
    return result


def build_clusters(pilot_rows, capture_rows):
    out = []
    for key, rs in cluster(records(pilot_rows, capture_rows)).items():
        progs = defaultdict(list)
        for r in rs:
            progs[r["programme"]].append(r)
        per = {p: count_programme(v) for p, v in sorted(progs.items())}
        floor, ceil = defaultdict(float), defaultdict(float)
        for res in per.values():
            for c, v in res["floor"].items():
                floor[c] += v
            for c, v in res["ceiling"].items():
                ceil[c] += v
        out.append(dict(key=key, titles=sorted({r["title"] for r in rs}), n_programmes=len(progs),
                        programmes=sorted(progs), n_records=len(rs), per_programme=per,
                        floor=dict(floor), ceiling=dict(ceil),
                        flags=sorted({f for res in per.values() for f in res["flags"]})))
    out.sort(key=lambda c: (-c["n_programmes"], c["key"]))
    return out
