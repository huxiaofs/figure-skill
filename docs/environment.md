# Environment: what else is installed, and what to do with it

This repository intentionally contains **only the two skills written for this work**. Everything else here is
third-party and should be reinstalled, not copied. Copying vendor skills freezes a stale version and, for
marketplace plugins, is the vendor's to distribute.

## Skills on this machine

| Group | Where it lives | How to restore on a new machine | Relevant to figure work? |
|---|---|---|---|
| `figure-design`, `pdf-figure-edit` | this repo, linked into `~/.claude/skills/` by `install.sh` | `git clone … && ./install.sh` | yes, these are the work |
| `pdf` (read/edit/merge/OCR), `dataviz` (chart design) | shipped with Claude Code | available automatically; no install | `pdf` yes, `dataviz` for data figures |
| 28 `lark-*` skills (Feishu docs, sheets, slides, wiki, drive, mail, calendar, …) | `~/.agents/skills/`, symlinked into `~/.claude/skills/` (≈6.4 MB) | reinstall with the Lark CLI that created `~/.agents/skills`; do **not** copy into this repo | tangential: `lark-doc`, `lark-markdown`, `lark-sheets` if paper text lives in Feishu |
| Plugin skills (`skill-creator`, `plugin-dev`, `frontend-design`, `project-artifact`, `session-report`, `mcp-server-dev`, `claude-code-setup`, `hookify`, `claude-md-management`, …) | `~/.claude/plugins/marketplaces/claude-plugins-official` | `/plugin` → reinstall from the official marketplace | `skill-creator` is the one worth using when adding a new skill here |

Useful one to know: **`skill-creator`** — when a new kind of figure work appears, write it up as a skill with
that, then add it under `skills/` here so it survives a machine change.

## Not skills, but part of the setup

- Python packages: `requirements.txt` (pikepdf, fonttools, PyMuPDF, pdfplumber, numpy, scipy, pillow, matplotlib).
- TeX: `xelatex` from MacTeX (only needed to rebuild the TikZ figure).
- Fonts: see the Font policy in the README; `install.sh` installs the bundled Comic Neue.
- Custom `claude-stats` binary + hooks in `~/.claude/settings.json` — personal telemetry, not needed for figures.

## Warning: do not back up `~/.claude/settings.json`

It contains an `ANTHROPIC_AUTH_TOKEN` in plaintext. If you ever mirror `~/.claude/` somewhere, exclude
`settings.json`, `settings.local.json`, `history.jsonl` and `projects/` (session transcripts). This repository
deliberately contains none of them.
