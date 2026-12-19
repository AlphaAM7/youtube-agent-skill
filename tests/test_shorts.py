import json
import unittest

from support import example, load_module, run_main

sh = load_module("skills/yt-shorts/shorts.py")
da = load_module("skills/yt-edit/deadair.py")


class Finding(unittest.TestCase):
    def setUp(self):
        self.cues = da.load(example("transcript.srt"))
        self.cands = sh.candidates(self.cues, min_len=10, max_len=55)

    def test_candidates_fit_the_window_and_end_on_a_line(self):
        self.assertTrue(self.cands)
        for c in self.cands:
            self.assertGreaterEqual(c["seconds"], 10)
            self.assertLessEqual(c["seconds"], 55)
            self.assertRegex(c["text"].strip(), r"[.?!][\"')\]]?$")

    def test_greeting_opener_is_penalised(self):
        text = "Hey guys, welcome back to the channel. Today we build the whole thing."
        greeting, _ = sh.score_span(text, 35, True, True, 20, 55)
        plain, _ = sh.score_span("Today we build the whole thing. Here is the first part.",
                                 35, True, True, 20, 55)
        self.assertEqual(greeting["opener"], -20)
        self.assertEqual(plain["opener"], 10)

    def test_picks_do_not_overlap(self):
        cands = [
            {"start": 0, "end": 30, "score": 90},
            {"start": 10, "end": 40, "score": 80},   # overlaps the first
            {"start": 35, "end": 60, "score": 70},   # overlaps the second only
        ]
        picked = sh.pick(cands, top=2)
        self.assertEqual([c["start"] for c in picked], [0, 35])

    def test_best_pick_skips_the_channel_greeting(self):
        picked = sh.pick(sh.candidates(self.cues), top=1)
        self.assertNotRegex(picked[0]["first_line"].lower(), r"^(hey guys|welcome back)")


class Commands(unittest.TestCase):
    def test_horizontal_command(self):
        span = {"start": 2.0, "end": 6.0}
        cmd = sh.ffmpeg_cmd(span, "video.mp4")
        self.assertIn('-ss 2.0 -to 6.0 -i "video.mp4"', cmd)
        self.assertNotIn("-vf", cmd)
        self.assertIn("short_002_006.mp4", cmd)

    def test_vertical_command_adds_the_crop(self):
        cmd = sh.ffmpeg_cmd({"start": 2.0, "end": 6.0}, "video.mp4", vertical=True)
        self.assertIn('scale=-2:1920,crop=1080:1920', cmd)

    def test_json_cli(self):
        out = json.loads(run_main(sh, ["--json", example("transcript.srt")]))
        self.assertIn("shorts", out)


if __name__ == "__main__":
    unittest.main()
