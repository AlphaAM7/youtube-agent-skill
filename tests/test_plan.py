import json
import unittest

from support import load_module, run_main

pl = load_module("skills/yt-plan/plan.py")


class BuildWeek(unittest.TestCase):
    def test_full_shape_when_hours_allow(self):
        w = pl.build_week(9, anchor="A", cheap="C")
        kinds = [i["kind"] for i in w["items"]]
        self.assertEqual(kinds, ["anchor", "cheap", "short", "short", "short"])
        self.assertTrue(w["fits"])
        self.assertEqual(w["cost"], 7.0)
        self.assertEqual(w["spare"], 2.0)

    def test_drops_the_cheap_one_first(self):
        w = pl.build_week(5)
        kinds = [i["kind"] for i in w["items"]]
        self.assertNotIn("cheap", kinds)
        self.assertEqual(kinds.count("short"), 2)
        self.assertIn(("cheap", 1.5), w["dropped"])

    def test_does_not_fit_below_the_anchor(self):
        w = pl.build_week(2)
        self.assertFalse(w["fits"])
        self.assertEqual(w["items"], [])
        self.assertIn("Split it", w["note"])

    def test_custom_effort_estimates(self):
        w = pl.build_week(3, anchor_h=2, cheap_h=0.5, short_h=0.25)
        self.assertTrue(w["fits"])
        self.assertEqual(w["cost"], 2.75)  # 2h anchor + 3 shorts at 0.25h; the cheap one is dropped

    def test_schedule_cycles_over_the_days(self):
        rows = pl.schedule(pl.build_week(9)["items"], ["Mon", "Wed"])
        self.assertEqual([r["day"] for r in rows], ["Mon", "Wed", "Mon", "Wed", "Mon"])


class Cli(unittest.TestCase):
    def test_json_cli(self):
        out = json.loads(run_main(pl, ["--json", "--hours", "9", "--anchor", "Retention teardown"]))
        self.assertTrue(out["fits"])
        self.assertEqual(out["week"][0]["kind"], "anchor")

    def test_flags_consume_their_values(self):
        out = run_main(pl, ["--hours", "9", "--anchor", "My anchor"])
        self.assertIn("My anchor", out)


if __name__ == "__main__":
    unittest.main()
