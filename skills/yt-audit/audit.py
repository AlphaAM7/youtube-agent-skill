#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""audit.py - run every checker over one folder of channel data and end in ONE fix.

    python3 audit.py channel_folder/
    python3 audit.py channel_folder/ --json

The folder can contain any of these, and the audit uses whatever is there:

    titles.txt       one title per line              -> packaging score
    hooks.txt        one hook per line               -> hook score
    retention.csv    a Studio retention export      -> hook-leak score
    uploads.txt      one upload date per line (YYYY-MM-DD) -> rhythm score

An audit that lists twenty problems is a way of avoiding the one that matters. This scores each
area, prints them worst first, and picks the single weakest one as the fix. That is the whole
output: one thing, this week.

It reuses the sibling skills' tools, so all yt-* folders must be installed together.
"""
import json, os, sys
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for folder in ("yt-package", "yt-script", "yt-retention"):
    sys.path.insert(0, os.path.join(BASE, folder))
try:
    from title import check as title_check          # noqa: E402
    from hookscore import score as hook_score       # noqa: E402
    from retention import analyse, load_csv         # noqa: E402
except ImportError as exc:
    sys.exit(f"audit.py needs its sibling skills installed - {exc}")

ACTIONS = {
    "packaging": "Rewrite your worst title first: {detail}. Add a number, a name or a date, and "
                 "make the thumbnail say something the title does not.",
    "hooks": "Rewrite the first 15 seconds of your next video. Weakest hook: \"{detail}\". Fix its "
             "weakest property before you record.",
    "retention": "Fix the hook leak before touching the edit: {detail} of the opening is gone. "
                 "Rewrite the first line of the script.",
    "rhythm": "Put uploads on fixed days: {detail}. Consistency beats frequency.",
}


def lines(path):
    if not os.path.exists(path): return []
    with open(path, encoding="utf-8", errors="replace") as fh:
        return [l.strip() for l in fh if l.strip() and not l.startswith("#")]


def upload_dates(path):
    out = []
    for l in lines(path):
        try: out.append(date.fromisoformat(l))
        except ValueError: continue
    return sorted(out)


def rhythm_score(dates):
    """Consistency, not frequency: a huge gap against the median is the problem."""
    if len(dates) < 3: return None, "fewer than three dated uploads"
    gaps = sorted((b - a).days for a, b in zip(dates, dates[1:]))
    median = gaps[len(gaps) // 2]
    worst = gaps[-1]
    if median <= 0: return 100.0, f"median gap 0 days"
    score = 100 * min(1.0, median / worst) * min(1.0, 14 / max(median, 1))
    return round(score, 1), f"median {median} days, biggest gap {worst} days"


def audit(folder):
    """The scored areas, worst first. Pure given the folder's files."""
    areas = []
    titles = lines(os.path.join(folder, "titles.txt"))
    if titles:
        rows = [title_check(t) for t in titles]
        avg = sum(r["score"] for r in rows) / len(rows)
        worst = min(rows, key=lambda r: r["score"])
        areas.append({"area": "packaging", "score": round(avg, 1),
                      "detail": worst["title"],
                      "extra": [m for _, m in worst["issues"]][:2]})
    hooks = lines(os.path.join(folder, "hooks.txt"))
    if hooks:
        rows = [hook_score(h) for h in hooks]
        avg = sum(r[1] for r in rows) / len(rows)
        worst = min(rows, key=lambda r: r[1])
        low = min(worst[0], key=worst[0].get)
        areas.append({"area": "hooks", "score": round(avg, 1),
                      "detail": hooks[[r[1] for r in rows].index(worst[1])],
                      "extra": [f"{low} is the weakest property"]})
    csv_path = os.path.join(folder, "retention.csv")
    if os.path.exists(csv_path):
        rows = load_csv(csv_path)
        if len(rows) >= 8:
            r = analyse(rows)
            score = max(0.0, 100 - r["hook_leak"] * 1.5)
            areas.append({"area": "retention", "score": round(score, 1),
                          "detail": f"{r['hook_leak']:.0f}%",
                          "extra": [f"{len(r['cliffs'])} cliffs, slide {r['slide_per_unit']}"]})
    dates = upload_dates(os.path.join(folder, "uploads.txt"))
    score, detail = rhythm_score(dates)
    if score is not None:
        areas.append({"area": "rhythm", "score": score, "detail": detail, "extra": []})
    areas.sort(key=lambda a: a["score"])
    return areas


def one_fix(areas):
    if not areas:
        return {"area": None, "fix": "Not enough data. Add titles.txt, hooks.txt, retention.csv or "
                                     "uploads.txt to the folder and run it again."}
    worst = areas[0]
    return {"area": worst["area"], "score": worst["score"],
            "fix": ACTIONS[worst["area"]].format(detail=worst["detail"])}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if not a or not os.path.isdir(a[0]): print(__doc__); sys.exit(1)
    areas = audit(a[0])
    fix = one_fix(areas)
    if as_json:
        print(json.dumps({"folder": a[0], "areas": areas, "one_fix": fix}, indent=1)); return
    print(f"\n  {a[0]}\n")
    for x in areas:
        bar = "#" * int(x["score"] // 5)
        print(f"    {x['area']:<10} {x['score']:5.1f}  {bar:<20} {x['detail'][:60]}")
        for e in x["extra"]: print(f"    {'':<10}        {e}")
    if not areas: print("    no input files found")
    print("\n  THE ONE FIX")
    print(f"    {fix['fix']}\n")


if __name__ == "__main__":
    main()
