import json
import tempfile
import unittest
from pathlib import Path

from support import example, load_module, run_main

tr = load_module("skills/yt-comment/triage.py")


class Classify(unittest.TestCase):
    def test_each_pile(self):
        self.assertEqual(tr.classify("How do you pick a title?"), "question")
        self.assertEqual(tr.classify("Actually your 60-character advice is wrong"), "correction")
        self.assertEqual(tr.classify("Love this, thanks for showing the export"), "praise")
        self.assertEqual(tr.classify("This is garbage, you never ran a channel"), "bait")
        self.assertEqual(tr.classify("hmm"), "other")

    def test_bait_beats_a_question(self):
        self.assertEqual(tr.classify("Are you stupid? This makes no sense"), "bait")

    def test_correction_beats_a_question(self):
        self.assertEqual(tr.classify("Is this right? You forgot the mobile limit"), "correction")


class Clustering(unittest.TestCase):
    def test_near_identical_questions_merge_across_plurals(self):
        qs = ["How do you pick a title for a tutorial?",
              "How do you pick titles when the topic is boring?",
              "Why do you cut the first 30 seconds?"]
        groups = tr.cluster(qs)
        self.assertEqual(groups[0]["count"], 2)
        self.assertEqual(groups[1]["count"], 1)

    def test_unrelated_questions_stay_apart(self):
        groups = tr.cluster(["How long is a Short?", "What microphone is that?"])
        self.assertEqual(len(groups), 2)


class Parsing(unittest.TestCase):
    def test_blank_line_blocks(self):
        comments = tr.parse(example("comments.txt"))
        self.assertEqual(len(comments), 7)

    def test_lines_mode(self):
        comments = tr.parse(example("comments.txt"), lines_mode=True)
        self.assertEqual(len(comments), 7)  # one comment per line here; blank lines are skipped

    def test_json_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.json"
            p.write_text(json.dumps([{"text": "first"}, {"text": "second"}]))
            self.assertEqual(tr.parse(str(p)), ["first", "second"])


class Cli(unittest.TestCase):
    def test_json_cli_pins_the_biggest_cluster(self):
        out = json.loads(run_main(tr, ["--json", example("comments.txt")]))
        self.assertEqual(out["counts"]["question"], 3)
        self.assertEqual(out["question_clusters"][0]["count"], 2)
        self.assertTrue(out["pin"])


if __name__ == "__main__":
    unittest.main()
