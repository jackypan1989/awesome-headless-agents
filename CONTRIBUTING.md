# Contributing

Thanks for helping keep this list sharp. Quality beats quantity.

## Before you open a PR

Confirm the tool passes the **headless test**:

- [ ] Runs unattended — no TTY, interactive prompt, or GUI step required
- [ ] Machine-readable output (JSON / NDJSON / Markdown / structured)
- [ ] Predictable failure (non-zero exit codes or explicit errors)
- [ ] Scriptable auth (env vars, token files — no forced browser login)
- [ ] Meaningful activity within the last 12 months
- [ ] At least 100 GitHub stars, or equivalent adoption (downloads, users) noted in the PR

## Entry format

```
- [Name](link) 🆓 - One-line description, ending with a period.
```

- Separate the name (and tags) from the description with ` - `, not an em dash.
- Use tags: 🆓 open source · 💲 paid / hosted · 🔌 has an MCP server
- Don't add a ★ star count; a weekly workflow fills it in.
- Describe what it does **for an agent**, not marketing copy.
- Keep entries alphabetical within a section unless the section notes otherwise.
- One tool per PR.
- After editing README.md, run `python3 scripts/build_json.py` to regenerate `tools.json`, and commit both.

CI checks the format, order, and duplicates on every PR, and looks up the repositories it adds. Run the same checks locally with:

```sh
python3 scripts/check_list.py  # format only, no network
GITHUB_TOKEN=$(gh auth token) python3 scripts/check_list.py --online  # every repository too
```

## Will be rejected

- GUI-first tools with a thin CLI wrapper
- The agents themselves (Claude Code, Codex, etc.) — see Related Lists
- Abandoned or unmaintained projects
- Redundant tools where a clearly better option is already listed
