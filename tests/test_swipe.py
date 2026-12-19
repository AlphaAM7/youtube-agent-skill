import json
import unittest

from support import example, load_module, run_main

sw = load_module("skills/yt-viral/swipe.py")


class Ranking(unittest.TestCase):
    def setUp(self):
        with open(example("collected.json"), encoding="utf-8") as fh:
            self.rows = json.load(fh)

    def test_ranks_by_multiple_over_own_channel_median(self):
        out, thin = sw.rank(self.rows)
        self.assertEqual(out[0]["channel"], "Small Channel")
        self.assertAlmostEqual(out[0]["multiple"], 2.86, places=2)
        self.assertEqual(out[0]["median"], 10500)

    def test_thin_channels_are_skipped_and_reported(self):
        out, thin = sw.rank(self.rows)
        self.assertEqual(thin, [("Big Channel", 2)])
        self.assertTrue(all(r["channel"] != "Big Channel" for r in out))

    def test_threshold_filters(self):
        all_rows, _ = sw.rank(self.rows, lo=0)
        above, _ = sw.rank(self.rows, lo=2.0)
        self.assertLessEqual(len(above), len(all_rows))
        self.assertTrue(all(r["multiple"] >= 2.0 for r in above))

    def test_formula_comes_from_the_title(self):
        out, _ = sw.rank(self.rows)
        self.assertEqual(out[0]["formula"], "I Tried It")

    def test_bad_rows_do_not_crash(self):
        rows = self.rows + [None, "junk", {"channel": "Small Channel", "views": "not a number"}]
        out, _ = sw.rank(rows, lo=0)
        self.assertTrue(out)  # still ranks the good rows
        self.assertTrue(any(r["views"] == 0 for r in out))


class Cli(unittest.TestCase):
    def test_json_output(self):
        r = json.loads(run_main(sw, ["--json", "--min", "1.0", example("collected.json")]))
        self.assertEqual(len(r["skipped_thin_channels"]), 1)
        self.assertTrue(r["outliers"])

    def test_min_flag_consumes_its_value(self):
        out = run_main(sw, ["--min", "2.0", example("collected.json")])
        self.assertIn("outliers at 2.0x", out)


if __name__ == "__main__":
    unittest.main()
