#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""desc.py - assemble a YouTube description and run the query test on it.

    python3 desc.py --title "..." --query "how to edit faster" --query "youtube pacing" \
                    --first "You can cut your edit time in half." --link "https://..." \
                    --chapters chapters.txt --notes "what the video covers"

The first two lines are the only ones anyone reads: they show above "...more" and they are the
search snippet. So this tool does not write your voice - it checks that the words of the queries
you want to win are actually in the title and those two lines, assembles the rest in the right
order, and proposes disambiguation tags from your own title.

It is a linter and an assembler, not a copywriter: if a query's terms are missing it tells you
which, and the fix is usually the title, not the description.
"""
import json, re, sys, os

STOP = set("a an and are as at be by can do does for from how i if in is it my of on or so that the "
           "this to was what when where which who why will with you your".split())

MAX_TAGS = 15


def terms(text):
    return [w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in STOP and len(w) > 2]


def stem(w):
    """Crude, for matching query words only: titles/title, editing/edit and boxes/box all agree."""
    if len(w) > 4 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 5 and w.endswith("ing"): return w[:-3]
    if len(w) > 4 and w.endswith("ed"): return w[:-2]
    if len(w) > 5 and re.search(r"(s|x|ch|sh)es$", w): return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"): return w[:-1]
    return w


def query_check(title, first_lines, queries):
    """For each query: which of its terms appear in the title + first two lines."""
    hay = " ".join([title] + first_lines).lower()
    hay_words = {stem(w) for w in re.findall(r"[a-z0-9']+", hay)}
    out = []
    for q in queries:
        missing = [t for t in terms(q) if stem(t) not in hay_words]
        out.append({"query": q, "ok": not missing, "missing": missing})
    return out


def tags(title, queries, limit=MAX_TAGS):
    """Disambiguation tags only: tool names, acronyms, spellings people actually type."""
    seen, out = set(), []
    for t in terms(title) + [t for q in queries for t in terms(q)]:
        if t not in seen:
            seen.add(t); out.append(t)
    return out[:limit]


def chapters_block(path):
    """Accept chapters.py --json or plain '0:00 Label' lines."""
    if not path or not os.path.exists(path): return []
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read().strip()
    try:
        rows = json.loads(raw).get("chapters", [])
        return [f"{c['label']} {c['draft_title']}" for c in rows]
    except (ValueError, KeyError, AttributeError):
        return [l.strip() for l in raw.splitlines() if l.strip()]


def assemble(title, first_lines, link=None, chapters=None, notes=None):
    lines = list(first_lines[:2])
    if len(lines) < 2:
        lines.append(title)  # draft only: the second line must earn its place in the user's voice
    block = "\n".join(lines)
    if link: block += f"\n\n{link}"
    if chapters:
        block += "\n\n" + "\n".join(chapters)
    if notes:
        block += f"\n\n{notes}"
    return block


def take(args, flag, multi=False):
    vals = []
    while flag in args:
        i = args.index(flag)
        if i + 1 >= len(args):
            sys.exit(f"desc.py: {flag} needs a value")
        vals.append(args[i + 1]); del args[i:i + 2]
    return vals if multi else (vals[0] if vals else None)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    title = take(a, "--title")
    if not title: print(__doc__); sys.exit(1)
    queries = take(a, "--query", multi=True)
    firsts = take(a, "--first", multi=True)
    link = take(a, "--link")
    notes = take(a, "--notes")
    chap = take(a, "--chapters")
    chapters = chapters_block(chap)
    checks = query_check(title, firsts, queries)
    block = assemble(title, firsts, link, chapters, notes)
    tg = tags(title, queries)
    if as_json:
        print(json.dumps({"queries": checks, "tags": tg, "description": block}, indent=1)); return
    print("\n  query test (title + first two lines)")
    if not checks: print("    no queries given - pass --query to test what you want to win")
    for c in checks:
        mark = "ok" if c["ok"] else "x "
        print(f"    {mark} {c['query']}" + ("" if c["ok"] else f"   missing: {', '.join(c['missing'])}"))
    print("\n  tags (disambiguation only - tags barely matter)")
    print("    " + ", ".join(tg) if tg else "    none")
    print("\n  --- description " + "-" * 40 + "\n")
    for line in block.splitlines(): print("  " + line)
    print("\n  " + "-" * 56)
    print("  First two lines are the snippet. Rewrite them in your voice before pasting.\n")


if __name__ == "__main__":
    main()
