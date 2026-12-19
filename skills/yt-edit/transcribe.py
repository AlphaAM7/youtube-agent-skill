#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""transcribe.py - run whisperx on a video or audio file, leaving a transcript our tools read.

    python3 transcribe.py video.mp4
    python3 transcribe.py video.mp4 --model large-v3 --language en
    python3 transcribe.py video.mp4 --exe "C:\\Users\\me\\venvs\\whisperx\\Scripts\\whisperx.exe"

whisperx is optional and NOT bundled: this wraps it, it does not reimplement it. The CLI is looked
for in --exe, then $WHISPERX, then PATH, in that order. It writes <name>.json next to the input (the
whisper segment format), which deadair.py, chapters.py, shorts.py and retention.py --transcript all
read. Model weights download on first use - that part is whisperx's, not this script's.
"""
import os, shutil, subprocess, sys


def find_exe(explicit=None):
    for cand in (explicit, os.environ.get("WHISPERX")):
        if cand and os.path.exists(cand): return cand
    return shutil.which("whisperx")


def build_cmd(exe, media, model="large-v3", language=None, out_dir=None):
    cmd = [exe, media, "--output_format", "json", "--model", model]
    if language: cmd += ["--language", language]
    if out_dir: cmd += ["--output_dir", out_dir]
    return cmd


def take(args, flag):
    if flag not in args:
        return None
    i = args.index(flag)
    if i + 1 >= len(args):
        sys.exit(f"transcribe: {flag} needs a value")
    val = args[i + 1]
    del args[i:i + 2]
    return val


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    exe_flag = take(a, "--exe")
    model = take(a, "--model") or "large-v3"
    language = take(a, "--language")
    out_dir = take(a, "--out")
    files = [x for x in a if not x.startswith("--")]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    media = files[0]
    exe = find_exe(exe_flag)
    if not exe:
        sys.exit("transcribe: whisperx not found.\n"
                 "  Install it in its own venv, then either put it on PATH, set WHISPERX to the exe,\n"
                 "  or pass --exe. Example:\n"
                 "    python -m venv venvs/whisperx\n"
                 "    venvs/whisperx/Scripts/pip install whisperx\n"
                 "    python transcribe.py video.mp4 --exe venvs/whisperx/Scripts/whisperx.exe")
    cmd = build_cmd(exe, media, model, language, out_dir)
    print("  " + " ".join(cmd))
    rc = subprocess.run(cmd).returncode
    if rc != 0: sys.exit(f"transcribe: whisperx exited {rc}")
    out = os.path.join(out_dir or os.path.dirname(os.path.abspath(media)),
                       os.path.splitext(os.path.basename(media))[0] + ".json")
    if os.path.exists(out):
        print(f"\n  transcript: {out}")
        print(f"  next: python ../yt-edit/deadair.py \"{out}\"")
    else:
        print("\n  whisperx finished but no json appeared where expected - check its output.")


if __name__ == "__main__":
    main()
