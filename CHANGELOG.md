# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and this project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

- `retention.py`: the opening drop-off was reported twice, once as HOOK LEAK and again as a CLIFF.
  Cliffs now start after position 0, and are ranked by drop RATE so a gentle drift over a long
  segment is no longer called a cliff.
- `retention.py`, `swipe.py`, `deadair.py`, `chapters.py`: an option's value (`--duration 600`,
  `--min 2.0`, `--floor 0.35`, `--target 8`) could be read as a filename when it appeared before
  the file. All tools now parse flags through a shared `take()` helper.
- `deadair.py`: a blank line now ends a cue (stray text after a cue is no longer attached to it),
  and a numeric line inside cue text is kept instead of being treated as an SRT index.
- `deadair.py`: division by zero on an empty transcript in the summary line.
- `chapters.py`: video duration now comes from the last cue END, not the last cue's start, so an
  unsorted or partially overlapping transcript no longer produces an invalid final chapter.
- `hooks.json` consumers: a missing or malformed `hooks.json` now fails with a clear message
  instead of a traceback.
- `title.py`: two-letter acronyms (`AI`, `CEO`) now count toward the all-caps ceiling; the
  good-tag bonus is capped so padding a title cannot buy back a real issue.
- `hookscore.py`: removed the duplicate `m` unit alternative in the concrete-figure regex.

### Added

- Tooling for the skills that were prompt-only:
  - `yt-shorts/shorts.py` - ranks self-contained Shorts spans from a transcript, penalises
    channel-greeting openers, and prints ready-to-run ffmpeg cut commands (`--ffmpeg`,
    `--vertical` for 9:16). It never runs ffmpeg itself.
  - `yt-seo/desc.py` - assembles the description in the right order and runs the query test
    (which query words are missing from the title + first two lines), plus disambiguation tags.
  - `yt-plan/plan.py` - builds the week inside your real hours, drops the cheap video first when
    it does not fit, and prints the honest hours line.
  - `yt-comment/triage.py` - sorts comments into question/correction/praise/bait and clusters
    repeated questions into next-video topics.
  - `yt-audit/audit.py` - scores packaging, hooks, retention and rhythm from one folder and ends
    in ONE fix.
  - `yt-viral/collect.py` - turns a saved yt-dlp JSON dump into `collected.json` offline.
  - `yt-edit/transcribe.py` - wraps whisperx (optional, not bundled; found via `--exe`,
    `$WHISPERX` or PATH) to produce a transcript the other tools read.
- A test suite (`tests/`, 113 tests) covering every tool, run with
  `python -m unittest discover -s tests`.
- GitHub Actions CI running the suite on Linux, macOS and Windows across Python versions.
- `examples/` with runnable sample inputs for every tool (`examples/channel/` for the audit).
- `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `.editorconfig`.

### Changed

- The pure logic of `deadair.py`, `chapters.py`, `retention.py` and `swipe.py` is now exposed as
  functions (`edl`, `find_chapters`, `is_valid`, `analyse`, `rank`) so it can be tested and reused
  without going through the CLI.
- Skills point at the voice profile in the project root as well, so they work outside Claude Code.

## [1.0.0] - 2026-09-16

### Added

- Eleven YouTube skills: `/yt-script`, `/yt-package`, `/yt-edit`, `/yt-comment`, `/yt-plan`,
  `/yt-viral`, `/yt-retention`, `/yt-shorts`, `/yt-seo`, `/yt-chapters`, `/yt-audit`.
- Six zero-dependency Python tools: `hookscore.py`, `title.py`, `deadair.py`, `chapters.py`,
  `retention.py`, `swipe.py`.
- 21 hook formulas in `skills/yt-script/hooks.json` and a shared `templates/voice.md`.
- Claude Code plugin and marketplace manifests.
