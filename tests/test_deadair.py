import json
import tempfile
import unittest
from pathlib import Path

from support import example, load_module, run_main

da = load_module("skills/yt-edit/deadair.py")


class Parsing(unittest.TestCase):
    def test_parse_ts_formats(self):
        self.assertEqual(da.parse_ts("00:01:02.500"), 62.5)
        self.assertEqual(da.parse_ts("00:01:02,500"), 62.5)
        self.assertEqual(da.parse_ts("01:02.500"), 62.5)

    def test_srt_fixture_loads(self):
        cues = da.load(example("transcript.srt"))
        self.assertEqual(len(cues), 10)
        self.assertEqual(cues[0][0], 0.0)
        self.assertIn("welcome back", cues[0][2])

    def test_numeric_cue_text_is_kept(self):
        srt = "1\n00:00:00,000 --> 00:00:02,000\n2026 was the year\n"
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "n.srt"
            p.write_text(srt, encoding="utf-8")
            cues = da.load(str(p))
        self.assertEqual(cues[0][2], "2026 was the year")

    def test_text_after_blank_line_does_not_attach(self):
        srt = ("1\n00:00:00,000 --> 00:00:02,000\nhello there\n\n"
               "NOTE this is not speech\n")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "n.srt"
            p.write_text(srt, encoding="utf-8")
            cues = da.load(str(p))
        self.assertEqual(cues, [(0.0, 2.0, "hello there")])

    def test_whisper_json_loads(self):
        data = {"segments": [{"start": 0.0, "end": 1.5, "text": " hello "},
                             {"start": 1.5, "end": 3.0, "text": "world"}]}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "w.json"
            p.write_text(json.dumps(data), encoding="utf-8")
            cues = da.load(str(p))
        self.assertEqual(cues, [(0.0, 1.5, "hello"), (1.5, 3.0, "world")])


class Edl(unittest.TestCase):
    def setUp(self):
        self.cues = da.load(example("transcript.srt"))
        self.cuts = da.edl(self.cues)

    def test_finds_all_three_kinds(self):
        kinds = {c["kind"] for c in self.cuts}
        self.assertEqual(kinds, {"DEAD", "FILLER", "REPEAT"})

    def test_cuts_are_ordered_and_positive(self):
        starts = [c["start"] for c in self.cuts]
        self.assertEqual(starts, sorted(starts))
        for c in self.cuts:
            self.assertGreater(c["end"], c["start"])

    def test_dead_gap_keeps_a_breath_on_both_sides(self):
        dead = [c for c in self.cuts if c["kind"] == "DEAD"]
        self.assertTrue(dead)
        # gap from 4.0 to 5.4 leaves ~0.22s on each side with the default floor
        first = dead[0]
        self.assertAlmostEqual(first["start"], 4.0 + 0.225, places=2)
        self.assertAlmostEqual(first["end"], 5.4 - 0.225, places=2)

    def test_higher_floor_finds_fewer_dead_cuts(self):
        fewer = [c for c in da.edl(self.cues, floor=5.0) if c["kind"] == "DEAD"]
        more = [c for c in da.edl(self.cues, floor=0.1) if c["kind"] == "DEAD"]
        self.assertLess(len(fewer), len(more))

    def test_repeat_skips_intervening_filler(self):
        repeat = [c for c in self.cuts if c["kind"] == "REPEAT"]
        self.assertEqual(len(repeat), 1)
        self.assertIn("today i want to show", repeat[0]["why"])


class Cli(unittest.TestCase):
    def test_json_report(self):
        out = run_main(da, ["--json", example("transcript.srt")])
        r = json.loads(out)
        self.assertEqual(r["duration"], 41.0)
        self.assertGreater(r["removed"], 0)
        self.assertAlmostEqual(r["out"], r["duration"] - r["removed"], places=2)

    def test_floor_flag_is_not_read_as_a_filename(self):
        out = run_main(da, ["--floor", "0.35", example("transcript.srt")])
        self.assertIn("dead-air floor 0.35s", out)


if __name__ == "__main__":
    unittest.main()
