import json
import tempfile
import unittest
from pathlib import Path

from support import load_module, run_main

ds = load_module("skills/yt-seo/desc.py")


class QueryTest(unittest.TestCase):
    def test_hit_and_miss(self):
        res = ds.query_check("How to edit faster in Premiere", ["Cut your edit time in half."],
                             ["edit faster", "how to color grade"])
        by = {r["query"]: r for r in res}
        self.assertTrue(by["edit faster"]["ok"])
        self.assertFalse(by["how to color grade"]["ok"])
        self.assertIn("color", by["how to color grade"]["missing"])

    def test_stemming_matches_editing_to_edit(self):
        res = ds.query_check("Editing tips", ["We edit everything here."], ["editing"])
        self.assertTrue(res[0]["ok"])


class Assembly(unittest.TestCase):
    def test_tags_are_deduped_and_capped(self):
        title = " ".join(f"word{i}" for i in range(30))
        tg = ds.tags(title, ["another long query with many words"], limit=15)
        self.assertEqual(len(tg), 15)
        self.assertEqual(len(tg), len(set(tg)))

    def test_chapters_from_json_or_plain_lines(self):
        with tempfile.TemporaryDirectory() as d:
            js = Path(d) / "c.json"
            js.write_text(json.dumps({"chapters": [{"label": "0:00", "draft_title": "Start"},
                                                  {"label": "1:00", "draft_title": "Middle"}]}))
            self.assertEqual(ds.chapters_block(str(js)), ["0:00 Start", "1:00 Middle"])
            txt = Path(d) / "c.txt"
            txt.write_text("0:00 Intro\n1:00 Body\n")
            self.assertEqual(ds.chapters_block(str(txt)), ["0:00 Intro", "1:00 Body"])

    def test_assemble_order(self):
        block = ds.assemble("T", ["line one", "line two"], link="L", chapters=["0:00 A"], notes="N")
        self.assertEqual(block, "line one\nline two\n\nL\n\n0:00 A\n\nN")

    def test_second_line_falls_back_to_title(self):
        block = ds.assemble("My title", ["only line"])
        self.assertEqual(block.splitlines(), ["only line", "My title"])


class Cli(unittest.TestCase):
    def test_json_cli(self):
        out = json.loads(run_main(ds, ["--json", "--title", "I made 30 Shorts",
                                      "--query", "youtube shorts", "--first", "30 Shorts from one video"]))
        self.assertIn("description", out)
        self.assertIn("tags", out)

    def test_title_is_required(self):
        with self.assertRaises(SystemExit):
            ds.main([])


if __name__ == "__main__":
    unittest.main()
