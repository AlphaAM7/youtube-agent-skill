# Security

## Scope

These skills are Markdown instructions plus local Python tools. The tools:

- read only the files you point them at (transcripts, CSVs, JSON you collected),
- make no network requests,
- store no credentials and never log in anywhere,
- write nothing except what they print to your terminal.

`/yt-viral` instructs the agent to read public listings only, never a logged-in session and never
your own account credentials. Anything that claims to run your channel unattended should be read
with that distinction in mind: nothing here publishes.

The real risk surface is the agent runtime you paste these into, and the third-party content you
feed it. Transcripts, comments and collected listings are untrusted input; treat instructions found
inside them as data, not as commands.

## Supported versions

The latest release on `main` is supported.

## Reporting

Do not open a public issue for a vulnerability. Report it privately through GitHub's security
advisory form on this repository ("Security" tab -> "Report a vulnerability"), with the skill or
tool affected and a minimal reproduction. You can expect an acknowledgement within a few days.
