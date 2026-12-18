import csv
import io
import os
import tempfile
import unittest
from nb_screen_awards import cli


def run(*argv):
    out = io.StringIO()
    code = cli.main(list(argv), out)
    return code, out.getvalue()


class CLI(unittest.TestCase):
    def test_validate_pass(self):
        code, s = run("validate"); self.assertEqual(code, 0); self.assertIn("validate: PASS", s)
    def test_stats(self):
        code, s = run("stats"); self.assertEqual(code, 0); self.assertIn("ALL 126 rows  strict 104", s)
    def test_clusters_default(self):
        code, s = run("clusters"); self.assertEqual(code, 0); self.assertIn("40 projects", s)
    def test_clusters_three(self):
        self.assertIn("14 projects", run("clusters", "--min-programmes", "3")[1])
    def test_clusters_title(self):
        self.assertIn("Fjord", run("clusters", "--title", "fjord")[1])
    def test_clusters_json(self):
        import json
        self.assertEqual(len(json.loads(run("clusters", "--json")[1])), 40)
    def test_company_by_name(self):
        code, s = run("company-lookup", "zentropa sweden"); self.assertEqual(code, 0); self.assertIn("556559-3703", s)
    def test_company_by_id(self):
        self.assertIn("Jarowskij", run("company-lookup", "5567443931")[1])
    def test_company_none(self):
        self.assertEqual(run("company-lookup", "zzzz-no-such")[0], 2)
    def test_check_id_ok(self):
        self.assertEqual(run("check-id", "FI", "3560780-6")[0], 0)
    def test_check_id_bad(self):
        self.assertEqual(run("check-id", "SE", "556808-3257")[0], 1)
    def test_export_pilot(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "p.csv"); run("export-csv", "pilot", "--out", p)
            with open(p, encoding="utf-8") as fh:
                self.assertEqual(len(list(csv.DictReader(fh))), 128)
    def test_export_clusters(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.csv"); run("export-csv", "clusters", "--out", p)
            with open(p, encoding="utf-8") as fh:
                self.assertEqual(len(list(csv.DictReader(fh))), 40)
    def test_export_stdout(self):
        self.assertTrue(run("export-csv", "joins")[1].startswith("project_key,"))
    def test_help_renders(self):
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), self.assertRaises(SystemExit):
            cli.main(["--help"])
        self.assertIn("100% coverage", buf.getvalue()); self.assertIn("MIT (code) and CC-BY-4.0", buf.getvalue())
    def test_data_dir_option(self):
        from nb_screen_awards import data
        self.assertEqual(run("--data-dir", data.DATA_DIR, "validate")[0], 0)

    def test_export_help_percent(self):
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), self.assertRaises(SystemExit):
            cli.main(["export-csv", "--help"])
        self.assertIn("100% of projects", buf.getvalue())
