# Examples

Runnable sample inputs for every tool, also used by the test suite. From the repo root:

```bash
# hook panel, ranked
python skills/yt-script/hookscore.py examples/hooks.txt

# edit decision list from an SRT
python skills/yt-edit/deadair.py examples/transcript.srt

# title ranking
python skills/yt-package/title.py examples/titles.txt

# chapters from the same transcript
python skills/yt-chapters/chapters.py examples/transcript.srt

# retention leaks, naming what was said at each cliff
python skills/yt-retention/retention.py examples/retention.csv --transcript examples/transcript.srt --duration 41

# outliers by own-channel multiple
python skills/yt-viral/swipe.py examples/collected.json

# turn a saved yt-dlp dump into collected.json (no network)
python skills/yt-viral/collect.py examples/raw_ytdlp.json --out examples/collected_from_ytdlp.json

# the Shorts hiding in a long video, with ffmpeg cut commands
python skills/yt-shorts/shorts.py examples/transcript.srt --ffmpeg video.mp4 --vertical

# description assembly + the query test
python skills/yt-seo/desc.py --title "Why your videos die at 30 seconds" \
  --query "youtube retention" --first "Your first 30 seconds are why nobody finishes." \
  --link "https://example.com/tool"

# a week that fits your hours
python skills/yt-plan/plan.py --hours 9 --anchor "retention teardown"

# comment triage + repeated-question clusters
python skills/yt-comment/triage.py examples/comments.txt

# whole-channel audit, ending in ONE fix (uses examples/channel/)
python skills/yt-audit/audit.py examples/channel
```

`examples/channel/` holds a titles file, a hooks file, a retention CSV and upload dates - drop in
whatever you actually have, the audit uses what is there.

On Windows use `python` instead of `python3`. Every command also accepts `--json`.
