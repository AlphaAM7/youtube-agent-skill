#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""triage.py - sort a comment section into piles and cluster the repeated questions.

    python3 triage.py comments.txt
    python3 triage.py comments.json --json
    python3 triage.py comments.txt --lines      # one comment per line

The piles are the ones that change what you do next:

  question    answer it, and note the repeat - it is your next video's topic
  correction  if they are right, say so plainly; never argue a fact you cannot check
  praise      reply to a few, briefly, with something specific from their comment
  bait        do not reply. Never write a comeback, however deserved.
  other       no signal either way

Comments are separated by blank lines (or '---') in a text file, or read from JSON
([{"text": ...}, ...]) and CSV (first column). Nothing is sent anywhere; this reads a file you
already have.
"""
import csv, json, re, sys

QUESTION = re.compile(r"\?|^(how|why|what|when|where|can|could|do|does|is|are|should|would|will)\b", re.I)
CORRECTION = re.compile(r"\b(actually|wrong|incorrect|mistake|you forgot|misleading|not true|"
                        r"correction|at \d+:\d+|source\?|citation)\b", re.I)
BAIT = re.compile(r"\b(stupid|trash|garbage|idiot|dumb|scam|fraud|liar|shut up|clown)\b", re.I)
PRAISE = re.compile(r"\b(love|great|thanks|thank you|helpful|amazing|best|fire|goated|underrated|"
                    r"respect|perfect)\b", re.I)
STOP = set("the a an of for to in on and or is are was were be been with this that it as at by from "
           "you your i my we our they them he she but so if then than there here what which who how "
           "when where why not no yes do does did just really very like about into over out up down "
           "can could will would should have has had get got make made go going went".split())


def classify(text):
    """One pile per comment, in priority order: bait beats a question, a correction beats one too."""
    t = text.strip()
    if not t: return "other"
    if BAIT.search(t): return "bait"
    if CORRECTION.search(t): return "correction"
    if QUESTION.search(t): return "question"
    if PRAISE.search(t): return "praise"
    return "other"


def parse(path, lines_mode=False):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        raw = fh.read()
    if path.endswith(".json"):
        data = json.loads(raw)
        if isinstance(data, dict): data = data.get("comments", [])
        return [str(c.get("text", "")) if isinstance(c, dict) else str(c) for c in data]
    if path.endswith(".csv"):
        return [row[0] for row in csv.reader(raw.splitlines()) if row]
    if lines_mode:
        return [l for l in raw.splitlines() if l.strip()]
    blocks = re.split(r"\n\s*(?:---\s*)?\n", raw)
    return [b.strip() for b in blocks if b.strip()]


def stem(w):
    """Crude, for clustering only: titles/title, editing/edit and boxes/box all agree."""
    if len(w) > 4 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 5 and w.endswith("ing"): return w[:-3]
    if len(w) > 4 and w.endswith("ed"): return w[:-2]
    if len(w) > 5 and re.search(r"(s|x|ch|sh)es$", w): return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"): return w[:-1]
    return w


def tokens(text):
    return {stem(w) for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in STOP and len(w) > 2}


def cluster(comments, threshold=0.3):
    """Group questions that are about the same thing, biggest group first."""
    groups = []
    for c in comments:
        tk = tokens(c)
        for g in groups:
            if tk and len(tk & g["tokens"]) / len(tk | g["tokens"]) >= threshold:
                g["comments"].append(c); g["tokens"] |= tk
                break
        else:
            groups.append({"tokens": set(tk), "comments": [c]})
    for g in groups:
        g["count"] = len(g["comments"])
        g["representative"] = max(g["comments"], key=len)
        g["keywords"] = sorted(g["tokens"])[:6]
    groups.sort(key=lambda g: -g["count"])
    return groups


def triage(comments):
    piles = {"question": [], "correction": [], "praise": [], "bait": [], "other": []}
    for c in comments: piles[classify(c)].append(c)
    return piles


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    lines_mode = "--lines" in a
    a = [x for x in a if x != "--lines"]
    if not a: print(__doc__); sys.exit(1)
    try:
        comments = [c for c in parse(a[0], lines_mode) if c.strip()]
    except (OSError, ValueError) as exc:
        sys.exit(f"triage: cannot read {a[0]}: {exc}")
    if not comments: sys.exit("triage: no comments found")
    piles = triage(comments)
    groups = cluster(piles["question"])
    pin = groups[0]["representative"] if groups else None
    if as_json:
        print(json.dumps({"counts": {k: len(v) for k, v in piles.items()},
                          "question_clusters": [{"count": g["count"], "keywords": g["keywords"],
                                                 "representative": g["representative"]} for g in groups],
                          "pin": pin}, indent=1)); return
    print(f"\n  {len(comments)} comments\n")
    for k in ("question", "correction", "praise", "bait", "other"):
        print(f"    {k:<10} {len(piles[k]):>3}")
    if groups:
        print("\n  repeated questions (your next video topics)")
        for g in groups[:8]:
            print(f"    {g['count']}x  [{', '.join(g['keywords'][:4])}]")
            print(f"         \"{g['representative'][:110]}\"")
    if pin:
        print(f"\n  pin: the question in the biggest group - {pin[:100]}")
    print("\n  Reply under 30 words. Answer the actual question in the first sentence.\n")


if __name__ == "__main__":
    main()
