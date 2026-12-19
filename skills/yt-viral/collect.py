#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""collect.py - turn yt-dlp JSON into the collected.json that swipe.py ranks.

    yt-dlp --flat-playlist -J "https://www.youtube.com/@channel/videos" > raw.json
    python3 collect.py raw.json
    python3 collect.py raw.json --out collected.json

It reads a file you already saved - it never touches the network, never logs in, and never sees
your credentials. Input can be a yt-dlp channel/playlist dump ({"entries": [...]}), a single video
dump, or a plain list of either. Entries without a title or a view count are skipped and counted,
because a video with no views number would otherwise rank as a zero and poison its channel median.
"""
import json, sys, os


def rows_from(data, channel=None):
    """Flatten any yt-dlp dump shape into collected.json rows. Returns (rows, skipped)."""
    if isinstance(data, dict) and "entries" in data:
        channel = channel or data.get("channel") or data.get("uploader") or data.get("title")
        data = data["entries"]
    elif isinstance(data, dict):
        data = [data]
    rows, skipped = [], 0
    for e in data or []:
        if not isinstance(e, dict): skipped += 1; continue
        if "entries" in e:  # nested playlist
            nested, s = rows_from(e, channel)
            rows += nested; skipped += s; continue
        title = e.get("title")
        views = e.get("view_count")
        if views is None: views = e.get("views")
        if not title or views is None: skipped += 1; continue
        rows.append({
            "channel": channel or e.get("channel") or e.get("uploader") or "?",
            "title": title,
            "views": int(views),
            "url": e.get("webpage_url") or e.get("url") or (
                f"https://www.youtube.com/watch?v={e['id']}" if e.get("id") else ""),
            "duration": e.get("duration"),
        })
    return rows, skipped


def take(args, flag):
    if flag not in args:
        return None
    i = args.index(flag)
    if i + 1 >= len(args):
        sys.exit(f"collect: {flag} needs a value")
    val = args[i + 1]
    del args[i:i + 2]
    return val


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    out = take(a, "--out")
    files = [x for x in a if not x.startswith("--")]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    try:
        with open(files[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        sys.exit(f"collect: cannot read {files[0]}: {exc}")
    rows, skipped = rows_from(data)
    payload = json.dumps(rows, indent=1)
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(payload + "\n")
        print(f"{len(rows)} videos written to {out} ({skipped} skipped: no title or view count)")
    else:
        print(payload)


if __name__ == "__main__":
    main()
