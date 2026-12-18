"""Load the bundled tables. Every loader takes an optional folder so tests and users
can point at their own copies."""
import csv
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PILOT = "pilot_r3.csv"
CAPTURES = "captures_r2.csv"
JOINS = "joins_r2_multi.csv"
COVERAGE = "register_coverage_r3.csv"


def _read(name, folder=None):
    with open(os.path.join(folder or DATA_DIR, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def pilot(folder=None):
    return _read(PILOT, folder)


def captures(folder=None):
    return _read(CAPTURES, folder)


def joins(folder=None):
    return _read(JOINS, folder)


def coverage(folder=None):
    return _read(COVERAGE, folder)
