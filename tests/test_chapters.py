import json
import unittest

from support import example, load_module, run_main

ch = load_module("skills/yt-chapters/chapters.py")
da = load_module("skills/yt-edit/deadair.py")


class Chapters(unittest.TestCase):
    def setUp(self):
        self.cues = da.load(example("transcript.srt"))
        self.chapters = ch.find_chapters(self.cues, target=7)

    def test_first_chapter_starts_at_zero(self):
        self.assertEqual(self.chapters[0]["start"], 0.0)

    def test_chapters_are_ordered_and_cover_the_video(self):
        starts = [c["start"] for c in self.chapters]
        self.assertEqual(starts, sorted(starts))
        total = sum(c["seconds"] for c in self.chapters)
        self.assertAlmostEqual(total, 41.0, places=1)

    def test_minimum_spacing_and_length(self):
        for c in self.chapters:
            self.assertGreaterEqual(c["seconds"], ch.MIN_CHAPTER)
        starts = [c["start"] for c in self.chapters]
        for a, b in zip(starts, starts[1:]):
            self.assertGreaterEqual(b - a, ch.MIN_CHAPTER)

    def test_target_caps_the_count(self):
        self.assertLessEqual(len(ch.find_chapters(self.cues, target=2)), 2)

    def test_fixture_is_valid_but_untruncated_list_is_not(self):
        self.assertTrue(ch.is_valid(self.chapters))
        self.assertFalse(ch.is_valid(self.chapters[:2]))
        shifted = [dict(c, start=c["start"] + 1) for c in self.chapters]
        self.assertFalse(ch.is_valid(shifted))

    def test_mmss(self):
        self.assertEqual(ch.mmss(0), "0:00")
        self.assertEqual(ch.mmss(61), "1:01")
        self.assertEqual(ch.mmss(3661), "1:01:01")

    def test_titles_are_a_draft_not_a_summary(self):
        for c in self.chapters:
            self.assertTrue(c["draft_title"])
            self.assertLessEqual(len(c["draft_title"].split()), 3)


class Cli(unittest.TestCase):
    def test_json_output(self):
        r = json.loads(run_main(ch, ["--json", example("transcript.srt")]))
        self.assertTrue(r["valid"])
        self.assertGreaterEqual(len(r["chapters"]), 3)

    def test_target_flag_consumes_its_value(self):
        r = json.loads(run_main(ch, ["--target", "3", "--json", example("transcript.srt")]))
        self.assertLessEqual(len(r["chapters"]), 3)


if __name__ == "__main__":
    unittest.main()
