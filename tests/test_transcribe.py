import os
import sys
import unittest
from unittest import mock

from support import example, load_module

tx = load_module("skills/yt-edit/transcribe.py")


class Locating(unittest.TestCase):
    def test_explicit_path_wins(self):
        self.assertEqual(tx.find_exe(sys.executable), sys.executable)

    def test_env_var_is_used_when_no_flag(self):
        with mock.patch.dict(os.environ, {"WHISPERX": sys.executable}):
            self.assertEqual(tx.find_exe(None), sys.executable)

    def test_missing_everywhere_is_none(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
             mock.patch("shutil.which", return_value=None):
            self.assertIsNone(tx.find_exe(None))


class Command(unittest.TestCase):
    def test_defaults(self):
        cmd = tx.build_cmd("whisperx.exe", "video.mp4")
        self.assertEqual(cmd, ["whisperx.exe", "video.mp4", "--output_format", "json",
                               "--model", "large-v3"])

    def test_language_and_out_dir(self):
        cmd = tx.build_cmd("w", "v.mp4", model="small", language="en", out_dir="out")
        self.assertEqual(cmd[-4:], ["--language", "en", "--output_dir", "out"])
        self.assertIn("small", cmd)


class Main(unittest.TestCase):
    def test_no_whisperx_exits_with_instructions(self):
        with mock.patch.object(tx, "find_exe", return_value=None):
            with self.assertRaises(SystemExit) as cm:
                tx.main([example("transcript.srt")])
        self.assertIn("whisperx not found", str(cm.exception.code))

    def test_missing_media_prints_usage(self):
        with self.assertRaises(SystemExit):
            tx.main([])


if __name__ == "__main__":
    unittest.main()
