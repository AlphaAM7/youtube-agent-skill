import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from support import EXAMPLES, load_module, run_main

au = load_module("skills/yt-audit/audit.py")


class Rhythm(unittest.TestCase):
    def test_regular_uploads_score_well(self):
        dates = [date(2026, 11, 1), date(2026, 11, 8), date(2026, 11, 15), date(2026, 11, 22)]
        score, _ = au.rhythm_score(dates)
        self.assertGreater(score, 90)

    def test_a_huge_gap_against_the_median_is_penalised(self):
        dates = [date(2026, 11, 1), date(2026, 11, 8), date(2026, 12, 18)]
        score, detail = au.rhythm_score(dates)
        self.assertLess(score, 50)
        self.assertIn("biggest gap", detail)

    def test_needs_three_dates(self):
        self.assertEqual(au.rhythm_score([date(2026, 11, 1)])[0], None)

    def test_dates_parse_and_sort(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "uploads.txt"
            p.write_text("2026-11-09\nnot a date\n2026-11-02\n")
            self.assertEqual(au.upload_dates(str(p)), [date(2026, 11, 2), date(2026, 11, 9)])


class Audit(unittest.TestCase):
    def test_example_channel_scores_all_areas_worst_first(self):
        areas = au.audit(str(EXAMPLES / "channel"))
        self.assertEqual([a["area"] for a in areas], ["rhythm", "hooks", "retention", "packaging"])
        scores = [a["score"] for a in areas]
        self.assertEqual(scores, sorted(scores))

    def test_one_fix_is_the_weakest_area(self):
        fix = au.one_fix(au.audit(str(EXAMPLES / "channel")))
        self.assertEqual(fix["area"], "rhythm")
        self.assertIn("fixed days", fix["fix"])

    def test_empty_folder_asks_for_data_instead_of_pretending(self):
        with tempfile.TemporaryDirectory() as d:
            fix = au.one_fix(au.audit(d))
        self.assertIsNone(fix["area"])
        self.assertIn("Not enough data", fix["fix"])

    def test_cli_json(self):
        out = json.loads(run_main(au, ["--json", str(EXAMPLES / "channel")]))
        self.assertEqual(out["one_fix"]["area"], "rhythm")


if __name__ == "__main__":
    unittest.main()
