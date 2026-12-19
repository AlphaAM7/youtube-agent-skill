import json
import unittest

from support import example, load_module, run_main

rt = load_module("skills/yt-retention/retention.py")


class Reading(unittest.TestCase):
    def setUp(self):
        self.rows = rt.load_csv(example("retention.csv"))
        self.out = rt.analyse(self.rows)

    def test_csv_loads_header_row_is_ignored(self):
        self.assertEqual(len(self.rows), 17)
        self.assertEqual(self.rows[0], (0.0, 100.0))

    def test_hook_leak(self):
        self.assertAlmostEqual(self.out["hook_leak"], 24.0, places=1)

    def test_cliffs_never_start_at_position_zero(self):
        # the opening drop is the HOOK LEAK, not a cliff - it must not be counted twice
        self.assertTrue(self.out["cliffs"])
        self.assertTrue(all(c["from"] > 0 for c in self.out["cliffs"]))
        self.assertEqual(self.out["cliffs"][0]["from"], 40.0)

    def test_slide_is_positive_bleed(self):
        self.assertGreater(self.out["slide_per_unit"], 0)

    def test_duration_converts_percent_to_seconds(self):
        out = rt.analyse(self.rows, duration=600)
        self.assertIsNotNone(out["cliffs"][0]["at_seconds"])
        self.assertAlmostEqual(out["cliffs"][0]["at_seconds"], 240.0, places=0)

    def test_flat_chart_has_no_cliffs(self):
        flat = [(i * 10, 100.0 - i) for i in range(11)]
        out = rt.analyse(flat)
        self.assertEqual(out["cliffs"], [])
        self.assertAlmostEqual(out["slide_per_unit"], 0.1, places=2)


class Cli(unittest.TestCase):
    def test_json_output_with_transcript_naming(self):
        r = json.loads(run_main(rt, ["--json", example("retention.csv"),
                                    "--transcript", example("transcript.srt"),
                                    "--duration", "600"]))
        self.assertIn("hook_leak", r)
        self.assertTrue(r["said"])  # at least one cliff is named by what was said

    def test_option_values_are_not_read_as_filenames(self):
        out = run_main(rt, ["--duration", "600", example("retention.csv")])
        self.assertIn("HOOK LEAK", out)


if __name__ == "__main__":
    unittest.main()
