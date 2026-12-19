"""Shared helpers for the test suite. No third-party dependencies - stdlib unittest only."""
import contextlib
import importlib.util
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def load_module(relpath):
    """Import a skill script by its repo-relative path, e.g. 'skills/yt-edit/deadair.py'."""
    path = ROOT / relpath
    name = "_".join(path.parts[-3:]).replace(".py", "").replace("-", "_").replace(" ", "_")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_main(mod, argv):
    """Call a script's main(argv) and return its stdout."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod.main(argv)
    return buf.getvalue()


def example(name):
    return str(EXAMPLES / name)
