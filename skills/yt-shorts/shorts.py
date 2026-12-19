#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""shorts.py - find the Shorts already inside a long video, from its transcript.

    python3 shorts.py transcript.srt
    python3 shorts.py transcript.srt --min 20 --max 55 --top 5 --json
    python3 shorts.py transcript.srt --ffmpeg video.mp4            # cut commands too
    python3 shorts.py transcript.srt --ffmpeg video.mp4 --vertical # 9:16 crop

A Short cut out of a long video is not a clip of the best moment. It is a moment that SURVIVES
without the video around it, which is a much smaller set. This finds spans that:

  1. open on a complete thought - a sentence start after a real pause,
  2. contain a turn - a claim, then something that complicates or proves it,
  3. end on a line - terminal punctuation, not a trail-off.

It ranks them and prints the top few with their timecodes and first line. It does NOT cut anything:
with --ffmpeg it prints the exact ffmpeg command for each span, and you run it. ffmpeg is optional
and never called from here.
"""
import json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
try:
    from deadair import load  # noqa: E402  (same parser, one implementation)
except ImportError:
    sys.exit("shorts.py needs ../yt-edit/deadair.py - install all yt-* skills together")

TURN = re.compile(r"\b(but|actually|the thing is|most people|everyone|nobody|here'?s|the problem|"
                  r"turns out|wrong|mistake|instead|however|until)\b", re.I)
LEAD_REF = re.compile(r"^(it|that|this|they|he|she|those|these|there|then)\b", re.I)
TERMINAL = re.compile(r"[.?!][\"')\]]?\s*$")
GREETING = re.compile(r"^(hey guys|welcome back|what'?s up|hi everyone|hello everyone|in this video|"
                      r"today we'?re|before we get started)", re.I)


def sentence_start(cues, i):
    """A cue that begins a thought: capital after a pause or after terminal punctuation."""
    t = cues[i][2].strip()
    if not t or not re.match(r"[A-Z0-9\"']", t): return False
    if i == 0: return True
    prev = cues[i - 1][2].strip()
    gap = cues[i][0] - cues[i - 1][1]
    return gap >= 0.4 or bool(TERMINAL.search(prev))


def score_span(text, dur, start_ok, end_ok, min_len, max_len):
    turns = len(TURN.findall(text)) + text.count("?")
    ideal = (min_len + max_len) / 2
    parts = {
        "opens": 15 if start_ok else 0,
        "closes": 15 if end_ok else 0,
        "turn": min(25, turns * 9),
        "length": max(0, 20 - int(abs(dur - ideal))),
        "standalone": 0 if LEAD_REF.match(text) else 15,
        # the channel greeting is the one opener a Short can never survive
        "opener": -20 if GREETING.match(text) else 10,
    }
    return parts, sum(parts.values())


def candidates(cues, min_len=20.0, max_len=55.0):
    """Every span that opens on a thought, ends on a line, and fits the Shorts window."""
    out = []
    for i in range(len(cues)):
        if not sentence_start(cues, i): continue
        for j in range(i, len(cues)):
            dur = cues[j][1] - cues[i][0]
            if dur < min_len: continue
            if dur > max_len: break
            if not TERMINAL.search(cues[j][2].strip()): continue
            text = " ".join(c[2] for c in cues[i:j + 1])
            parts, score = score_span(text, dur, True, True, min_len, max_len)
            out.append({"start": round(cues[i][0], 2), "end": round(cues[j][1], 2),
                        "seconds": round(dur, 1), "score": score, "parts": parts,
                        "first_line": cues[i][2].strip()[:160], "text": text})
    return out


def pick(cands, top=5):
    """Best non-overlapping spans, highest score first."""
    chosen = []
    for c in sorted(cands, key=lambda c: -c["score"]):
        if all(c["end"] <= o["start"] or c["start"] >= o["end"] for o in chosen):
            chosen.append(c)
        if len(chosen) >= top: break
    return chosen


def mmss(t):
    t = int(t); h, m, s = t // 3600, (t % 3600) // 60, t % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def ffmpeg_cmd(span, video, vertical=False):
    vf = ' -vf "scale=-2:1920,crop=1080:1920"' if vertical else ""
    name = f"short_{mmss(span['start']).replace(':', '')}_{mmss(span['end']).replace(':', '')}.mp4"
    return (f'ffmpeg -ss {span["start"]} -to {span["end"]} -i "{video}"{vf} '
            f'-c:v libx264 -crf 18 -c:a aac -movflags +faststart "{name}"')


def take(args, flag):
    if flag not in args:
        return None
    i = args.index(flag)
    if i + 1 >= len(args):
        sys.exit(f"shorts: {flag} needs a value")
    val = args[i + 1]
    del args[i:i + 2]
    return val


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    vertical = "--vertical" in a
    a = [x for x in a if x != "--vertical"]
    min_len = float(take(a, "--min") or 20)
    max_len = float(take(a, "--max") or 55)
    top = int(take(a, "--top") or 5)
    video = take(a, "--ffmpeg")
    files = [x for x in a if not x.startswith("--")]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    cues = load(files[0])
    if len(cues) < 4: print("too few cues to find Shorts"); sys.exit(1)
    picked = pick(candidates(cues, min_len, max_len), top)
    if as_json:
        print(json.dumps({"source": files[0], "shorts": picked,
                          "commands": [ffmpeg_cmd(s, video, vertical) for s in picked] if video else []},
                         indent=1)); return
    print(f"\n  {files[0]}   {len(picked)} Shorts found in {mmss(max(c[1] for c in cues))}\n")
    for n, s in enumerate(picked, 1):
        print(f"  {n}. {mmss(s['start'])} - {mmss(s['end'])}  ({s['seconds']}s)  score {s['score']}")
        print(f"     \"{s['first_line']}\"")
        if video: print(f"     {ffmpeg_cmd(s, video, vertical)}")
        print()
    if not picked: print("  no self-contained span in the window - loosen --min/--max\n")


if __name__ == "__main__":
    main()
