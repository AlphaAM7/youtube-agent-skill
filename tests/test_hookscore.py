import json
import re
import unittest

from support import example, load_module, run_main

hs = load_module("skills/yt-script/hookscore.py")


class FormulaCatalog(unittest.TestCase):
    def test_catalog_is_21_formulas_with_unique_ids(self):
        with open(hs.os.path.join(hs.HERE, "hooks.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        hooks = data["hooks"]
        self.assertEqual(len(hooks), 21)
        ids = [h["id"] for h in hooks]
        self.assertEqual(len(ids), len(set(ids)))
        for h in hooks:
            self.assertTrue(h["name"] and h["shape"] and h["example"] and h["fails_when"])
            self.assertTrue(h["match"])
            for pattern in h["match"]:
                re.compile(pattern)  # must be a valid regex


class Properties(unittest.TestCase):
    def test_specificity_rewards_concrete_numbers(self):
        concrete = hs.specificity("97% of creators quit before video 30")
        vague = hs.specificity("amazing incredible insane results")
        self.assertGreater(concrete, vague)

    def test_address_rewards_early_you(self):
        early = hs.address("you are losing the first 15 seconds")
        late = hs.address("the first fifteen seconds of a video are where the loss happens, for you")
        self.assertGreater(early, late)

    def test_brevity_band_and_decay(self):
        self.assertEqual(hs.brevity(" ".join(["word"] * 12)), 100)
        self.assertLess(hs.brevity(" ".join(["word"] * 40)), 100)
        self.assertLess(hs.brevity("short"), 100)

    def test_curiosity_penalises_self_resolving_hooks(self):
        open_hook = "why do your videos die at 30 seconds"
        closed_hook = open_hook + " because the intro is too long"
        self.assertLess(hs.curiosity(closed_hook), hs.curiosity(open_hook))

    def test_verdict_is_bounded_and_weakest_link_weighted(self):
        parts, verdict, _, _ = hs.score("you keep losing 40% of viewers in the first 15 seconds")
        self.assertTrue(0 <= verdict <= 100)
        mean = sum(parts.values()) / len(parts)
        self.assertLessEqual(verdict, round(mean) + 1)  # weakest-link pull, never above the mean

    def test_classify_names_a_known_formula(self):
        name, hits = hs.classify("97% of the people who start a channel quit before video 30")
        self.assertEqual(name, "The Statistic")
        self.assertGreaterEqual(hits, 1)


class Cli(unittest.TestCase):
    def test_single_hook_runs(self):
        out = run_main(hs, ["--hook", "why do your videos die at 30 seconds?"])
        self.assertIn("VERDICT", out)
        self.assertIn("The Question", out)

    def test_file_ranking_prints_a_winner(self):
        out = run_main(hs, [example("hooks.txt")])
        self.assertIn("winner:", out)

    def test_json_output_is_parseable(self):
        out = run_main(hs, ["--json", example("hooks.txt")])
        rows = json.loads(out)
        self.assertEqual(len(rows), 4)
        self.assertIn("verdict", rows[0])

    def test_missing_value_exits(self):
        with self.assertRaises(SystemExit):
            hs.main(["--hook"])


if __name__ == "__main__":
    unittest.main()
