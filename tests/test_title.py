import json
import unittest

from support import example, load_module, run_main

ti = load_module("skills/yt-package/title.py")


class Lint(unittest.TestCase):
    def test_short_good_title_scores_high(self):
        r = ti.check("I turned one video into 30 Shorts")
        self.assertEqual(r["issues"], [])
        self.assertGreaterEqual(r["score"], 90)

    def test_desktop_truncation_is_an_issue_not_a_failure(self):
        r = ti.check("A" * 70)
        kinds = [k for k, _ in r["issues"]]
        self.assertIn("length", kinds)
        self.assertIn("mobile", kinds)

    def test_hard_limit_reported_differently(self):
        r = ti.check("word " * 21)  # 104 chars
        msgs = [m for k, m in r["issues"] if k == "length"]
        self.assertTrue(any("hard limit" in m for m in msgs))

    def test_no_number_is_flagged(self):
        r = ti.check("My new setup")
        self.assertIn("no-number", [k for k, _ in r["issues"]])

    def test_thumbnail_repeating_title_is_flagged(self):
        r = ti.check("AI edits my videos", thumb="AI EDITS")
        self.assertIn("duplicate", [k for k, _ in r["issues"]])

    def test_thumbnail_with_different_words_is_praised(self):
        r = ti.check("I edited this in 3 hours", thumb="BEFORE")
        self.assertIn("thumbnail and title carry different words", r["good"])

    def test_all_caps_counts_two_letter_acronyms(self):
        self.assertTrue(ti.all_caps("AI"))
        self.assertTrue(ti.all_caps("NASA2026"))
        self.assertFalse(ti.all_caps("iPad"))
        self.assertFalse(ti.all_caps("I"))

    def test_three_caps_words_is_shouting(self):
        r = ti.check("AI CEO NASA interview")
        self.assertIn("shouting", [k for k, _ in r["issues"]])

    def test_score_is_bounded_and_bonus_is_capped(self):
        r = ti.check("7 tips for you on your best day ever")
        self.assertTrue(0 <= r["score"] <= 100)
        # many good tags cannot buy back a real issue
        padded = ti.check("word " * 21 + "7 you")
        self.assertLess(padded["score"], 100)


class Cli(unittest.TestCase):
    def test_title_and_thumb(self):
        out = run_main(ti, ["--title", "I made 30 Shorts from one video", "--thumb", "ONE TAKE"])
        self.assertIn("score", out)

    def test_ranked_file_output(self):
        out = run_main(ti, [example("titles.txt")])
        self.assertIn("I turned one video into 30 Shorts", out)

    def test_json_output(self):
        rows = json.loads(run_main(ti, ["--json", example("titles.txt")]))
        self.assertEqual(len(rows), 5)
        scores = [r["score"] for r in rows]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_missing_value_exits(self):
        with self.assertRaises(SystemExit):
            ti.main(["--title"])


if __name__ == "__main__":
    unittest.main()
