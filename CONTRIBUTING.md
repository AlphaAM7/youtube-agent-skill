# Contributing

This pack is deliberately boring to extend: plain Markdown skills, plain Python tools, no
dependencies, no build step.

## The rules that keep it honest

- **Zero dependencies.** Every tool runs on a clean Python 3 with the standard library only. A pull
  request that adds a `requirements.txt` needs a very good reason.
- **A skill is a folder.** `skills/<name>/SKILL.md` with YAML frontmatter (`name`, `description`),
  plus any tools the skill needs in the same folder. The `description` says when to use it, in the
  words a user would actually type.
- **Never invent a number.** If a skill needs a figure it does not have, it asks for it or writes
  the line without it. Tools that rank or score must say what they cannot tell you.
- **Nothing publishes.** Every skill ends in a block the user copies, and every run ends with
  "ship it, or change it?".
- **Explain the limits in the docstring.** A heuristic is a heuristic; say so at the top of the file.

## Running the tests

From the repo root:

```bash
python -m unittest discover -s tests -v
```

On Windows, `python` instead of `python3`. The suite uses `unittest` only, so there is nothing to
install. CI runs it on Linux, macOS and Windows across Python versions.

## Adding a tool to a skill

1. Write the pure logic as a function (`edl`, `find_chapters`, `analyse`, `rank`, `check`, `score`)
   and keep printing in `main()`. Pure functions are what the tests call.
2. Parse flags with the file's `take(args, flag)` helper so an option's value is never mistaken for
   a filename.
3. Add a test module under `tests/` and a fixture under `examples/` if it needs one.
4. Add the file to the skill's `SKILL.md` with the exact command line a user would run.
