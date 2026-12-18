"""Command line: python3 -m nb_screen_awards <command>."""
import argparse
import csv
import json
import sys
from collections import Counter

from . import __version__, data, ids, joiner, schema

AUTHOR = ("Sergei Bondarev · Kulturell Fredsstrategi Bondarev Nordic Lab (Helsinki, Finland · "
          "Business ID 3560780-6 · ORCID https://orcid.org/0009-0001-6912-7216)")


def _load(args):
    return data.pilot(args.data_dir), data.captures(args.data_dir), data.joins(args.data_dir)


def cmd_validate(args, out):
    p, c, j = _load(args)
    problems = schema.validate_pilot(p) + schema.validate_captures(c) + schema.validate_joins(j)
    clusters = [k for k in joiner.build_clusters(p, c) if k["n_programmes"] >= 2]
    if len(clusters) != len(j):
        problems.append("joins: bundled table has %d cross-programme joins, joiner finds %d" % (len(j), len(clusters)))
    out.write("pilot rows %d, captured rows %d, joins %d\n" % (len(p), len(c), len(j)))
    for x in problems:
        out.write("PROBLEM " + x + "\n")
    out.write("validate: %s\n" % ("PASS" if not problems else "FAIL (%d problems)" % len(problems)))
    return 0 if not problems else 1


def cmd_stats(args, out):
    p, c, j = _load(args)
    out.write("pilot rows by country: %s\n" % dict(sorted(Counter(x["country"] for x in p).items())))
    out.write("pilot rows by stage: %s\n" % dict(Counter(x["award_stage"] for x in p)))
    out.write("register status (r3): %s\n" % dict(Counter(x["r3_registry_status"] for x in p).most_common()))
    out.write("captured rows by programme: %s\n" % dict(Counter(x["program_id"] for x in c).most_common()))
    out.write("captured rows by stage: %s\n" % dict(Counter(x["stage"] for x in c).most_common()))
    out.write("cross-programme joins: %d (3+ programmes: %d)\n" % (len(j), sum(int(x["n_programmes"]) >= 3 for x in j)))
    out.write("register coverage (company rows; strict = register opened):\n")
    for r in data.coverage(args.data_dir):
        out.write("  %-3s %3s rows  strict %3s  +name variants %3s  +award-record IDs and held %3s  LT secondary %s\n" % (
            r["country"], r["company_rows"], r["register_strict"], r["register_incl_name_variants"],
            r["register_or_first_party_or_held"], r["lt_secondary"]))
    return 0


def _fmt(d):
    return "; ".join("%s %s" % (k, format(int(v), ",")) for k, v in sorted(d.items())) or "-"


def cmd_clusters(args, out):
    p, c, _ = _load(args)
    cl = [k for k in joiner.build_clusters(p, c) if k["n_programmes"] >= args.min_programmes]
    if args.title:
        key = joiner.norm(args.title)
        cl = [k for k in cl if key in k["key"] or any(key in joiner.norm(t) for t in k["titles"])]
    if args.json:
        out.write(json.dumps(cl, ensure_ascii=False, indent=1, default=str) + "\n")
        return 0
    for k in cl:
        out.write("%s | %d programmes | %s\n" % (" / ".join(k["titles"][:3]), k["n_programmes"], ", ".join(k["programmes"])))
        out.write("   floor %s | ceiling %s | flags %s\n" % (_fmt(k["floor"]), _fmt(k["ceiling"]), ",".join(k["flags"]) or "-"))
    out.write("%d projects\n" % len(cl))
    return 0


def cmd_company(args, out):
    p, c, _ = _load(args)
    q = args.query.strip().lower()
    qd = q.replace("-", "").replace(" ", "")
    n = 0
    for x in p:
        idv = x["r3_local_registry_id"].replace("-", "").replace(" ", "").lower()
        if q in x["local_company"].lower() or (qd and qd == idv):
            ok, why = ids.check(x["country"], x["r3_local_registry_id"])
            out.write("%s | %s | %s | %s | %s | %s\n" % (x["record_id"], x["country"], x["local_company"],
                      x["r3_local_registry_id"], x["r3_registry_status"], why))
            n += 1
    for x in c:
        if q in x["local_company"].lower():
            out.write("%s | capture | %s | %s | %s\n" % (x["capture_id"], x["local_company"], x["program_id"], x["project_title"]))
            n += 1
    out.write("%d matches\n" % n)
    return 0 if n else 2


def cmd_check_id(args, out):
    ok, why = ids.check(args.country, args.value)
    out.write("%s %s: %s\n" % (args.country.upper(), args.value, why))
    return 0 if ok else 1


def cmd_export(args, out):
    p, c, j = _load(args)
    if args.what == "clusters":
        rows = []
        for k in joiner.build_clusters(p, c):
            if k["n_programmes"] < args.min_programmes:
                continue
            rows.append(dict(project_key=k["key"], titles=" | ".join(k["titles"]), n_programmes=k["n_programmes"],
                             programmes=" | ".join(k["programmes"]), n_records=k["n_records"],
                             floor=_fmt(k["floor"]), ceiling=_fmt(k["ceiling"]), flags=",".join(k["flags"])))
    else:
        rows = {"pilot": p, "captures": c, "joins": j}[args.what]
    fh = open(args.out, "w", newline="", encoding="utf-8") if args.out != "-" else out
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
    if fh is not out:
        fh.close()
        out.write("wrote %d rows to %s\n" % (len(rows), args.out))
    return 0


def build_parser():
    ap = argparse.ArgumentParser(prog="python3 -m nb_screen_awards",
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 description="Nordic-Baltic and Eurimages public film award records, 2020-2026. "
                                             "\nAmounts are as published; 100% coverage is not claimed.",
                                 epilog="Author: " + AUTHOR + "\nLicense: MIT (code) and CC-BY-4.0 (compiled data tables); see LICENSE and LICENSE-DATA.")
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("--data-dir", default=None, help="folder with the four CSV tables (default: bundled data)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="check schema, IDs, Iceland source rule and joins")
    sub.add_parser("stats", help="counts and register coverage")
    s = sub.add_parser("clusters", help="projects joined across programmes, counted once per programme")
    s.add_argument("--min-programmes", type=int, default=2)
    s.add_argument("--title", default="")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("company-lookup", help="find a company by name part or exact register ID")
    s.add_argument("query")
    s = sub.add_parser("check-id", help="check one company ID (format, and checksum for FI/SE/NO/DK)")
    s.add_argument("country")
    s.add_argument("value")
    s = sub.add_parser("export-csv", help="write a table as CSV")
    s.add_argument("what", choices=["pilot", "captures", "joins", "clusters"])
    s.add_argument("--out", default="-")
    s.add_argument("--min-programmes", type=int, default=2, help="for clusters (default 2; 1 = 100%% of projects)")
    return ap


def main(argv=None, out=None):
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    fn = {"validate": cmd_validate, "stats": cmd_stats, "clusters": cmd_clusters,
          "company-lookup": cmd_company, "check-id": cmd_check_id, "export-csv": cmd_export}[args.cmd]
    return fn(args, out)
