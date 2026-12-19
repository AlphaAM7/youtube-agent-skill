#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""plan.py - a week of uploads that fits the hours you actually have.

    python3 plan.py --hours 9
    python3 plan.py --hours 9 --anchor "retention teardown" --cheap "comment-reply clip" \
                    --days mon,wed,sat --made "half the script for the teardown"

A plan that does not fit the week is a list of regrets. The shape it builds is one anchor, one cheap
video, three Shorts cut from the anchor - and when the hours are short it drops things in a fixed
order (cheap first, then Shorts, never the anchor) and says what it dropped.

Effort is an estimate, not a measurement: 4h for an anchor, 1.5h for the cheap one, 0.5h per Short.
Override them with --anchor-hours, --cheap-hours, --short-hours if your own numbers differ.
"""
import json, sys

DEFAULT_DAYS = ["Mon", "Wed", "Sat"]


def build_week(hours, anchor="anchor video", cheap="cheap video", shorts=3,
               anchor_h=4.0, cheap_h=1.5, short_h=0.5):
    """The plan that fits `hours`, and what was dropped. Pure."""
    items, dropped = [{"kind": "anchor", "title": anchor, "hours": anchor_h}], []
    if hours >= anchor_h + cheap_h + shorts * short_h:
        items.append({"kind": "cheap", "title": cheap, "hours": cheap_h})
        n = shorts
    elif hours >= anchor_h + shorts * short_h:
        dropped.append(("cheap", cheap_h))
        n = shorts
    else:
        n = max(0, int((hours - anchor_h) // short_h))
        dropped.append(("cheap", cheap_h))
        if n < shorts: dropped.append((f"{shorts - n} Short(s)", (shorts - n) * short_h))
    if hours < anchor_h:
        return {"items": [], "fits": False, "cost": 0.0, "dropped": dropped,
                "note": f"the anchor alone is {anchor_h}h - you have {hours}h. Split it or move it."}
    for k in range(n):
        items.append({"kind": "short", "title": f"Short {k + 1} from the anchor", "hours": short_h})
    cost = sum(i["hours"] for i in items)
    return {"items": items, "fits": True, "cost": cost, "dropped": dropped,
            "spare": round(hours - cost, 2)}


def schedule(items, days):
    """Spread the items over the days the creator actually uploads on."""
    out = []
    for n, it in enumerate(items):
        out.append(dict(it, day=days[n % len(days)]))
    return out


def take(args, flag):
    if flag not in args:
        return None
    i = args.index(flag)
    if i + 1 >= len(args):
        sys.exit(f"plan: {flag} needs a value")
    val = args[i + 1]
    del args[i:i + 2]
    return val


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    hours = float(take(a, "--hours") or 7)
    anchor = take(a, "--anchor") or "anchor video"
    cheap = take(a, "--cheap") or "cheap video"
    made = take(a, "--made")
    days = (take(a, "--days") or ",".join(DEFAULT_DAYS)).split(",")
    days = [d.strip().capitalize() for d in days if d.strip()] or DEFAULT_DAYS
    week = build_week(hours, anchor, cheap,
                      anchor_h=float(take(a, "--anchor-hours") or 4),
                      cheap_h=float(take(a, "--cheap-hours") or 1.5),
                      short_h=float(take(a, "--short-hours") or 0.5))
    rows = schedule(week["items"], days)
    if as_json:
        print(json.dumps({"week": rows, **week}, indent=1)); return
    print(f"\n  {hours}h available, {week['cost']}h planned, {len(days)} upload days\n")
    if not week["fits"]:
        print(f"  {week['note']}\n"); return
    print(f"  {'day':<5} {'format':<8} {'hours':>5}  title")
    for r in rows:
        print(f"  {r['day']:<5} {r['kind']:<8} {r['hours']:>5}  {r['title']}")
    if week["dropped"]:
        print("\n  dropped to fit: " + ", ".join(f"{k} ({h}h)" for k, h in week["dropped"]))
        print("  that is the order - the cheap one goes first, the anchor never does.")
    if week.get("spare"):
        print(f"  {week['spare']}h spare: bank it, or make one more Short.")
    if made:
        print(f"  already half-made: {made} - it counts against the anchor's hours, adjust before you start.")
    print()


if __name__ == "__main__":
    main()
