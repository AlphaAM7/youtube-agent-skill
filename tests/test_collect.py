import json
import tempfile
import unittest
from pathlib import Path

from support import example, load_module, run_main

co = load_module("skills/yt-viral/collect.py")


class Rows(unittest.TestCase):
    def setUp(self):
        with open(example("raw_ytdlp.json"), encoding="utf-8") as fh:
            self.data = json.load(fh)

    def test_playlist_channel_is_inherited_and_viewless_entries_skipped(self):
        rows, skipped = co.rows_from(self.data)
        self.assertEqual(len(rows), 4)
        self.assertEqual(skipped, 1)
        self.assertTrue(all(r["channel"] == "Small Channel" for r in rows))
        self.assertEqual(rows[0]["views"], 30000)

    def test_url_falls_back_to_the_id(self):
        rows, _ = co.rows_from({"title": "t", "view_count": 5, "id": "abc"})
        self.assertEqual(rows[0]["url"], "https://www.youtube.com/watch?v=abc")

    def test_single_video_dump(self):
        rows, skipped = co.rows_from({"channel": "C", "title": "t", "view_count": 1,
                                      "webpage_url": "https://x/y"})
        self.assertEqual((len(rows), skipped), (1, 0))
        self.assertEqual(rows[0]["url"], "https://x/y")

    def test_nested_playlists_flatten(self):
        data = {"entries": [{"entries": [{"title": "t", "view_count": 2}]}]}
        rows, _ = co.rows_from(data)
        self.assertEqual(len(rows), 1)

    def test_junk_entries_are_counted_not_fatal(self):
        rows, skipped = co.rows_from([None, "junk", {"title": "ok", "view_count": 3}])
        self.assertEqual((len(rows), skipped), (1, 2))


class Cli(unittest.TestCase):
    def test_out_file_is_valid_collected_json(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "collected.json"
            run_main(co, ["--out", str(out), example("raw_ytdlp.json")])
            rows = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 4)

    def test_stdout_is_parseable(self):
        rows = json.loads(run_main(co, [example("raw_ytdlp.json")]))
        self.assertEqual(len(rows), 4)


if __name__ == "__main__":
    unittest.main()
