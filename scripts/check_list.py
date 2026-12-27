#!/usr/bin/env python3
"""Check README entries against the rules in CONTRIBUTING.md.

Usage: python3 scripts/check_list.py [--online] [--base OLD_README] [README.md]

Always checks entry format, tag order, alphabetical order, duplicates, and the
table of contents. With --online, also asks GitHub and GitLab whether each
repository still exists, was archived or renamed, has had a push within 12
months, and has at least 100 stars. --base limits the online checks to entries
whose link is not in OLD_README, so a PR is judged only on what it adds.

Reads GITHUB_TOKEN from the environment if set. Prints one finding per line and
exits 1 if there are errors; low star counts are only warnings, because
CONTRIBUTING.md accepts other evidence of adoption.
"""

import argparse
import os
import re
import sys
import urllib.error
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from update_stars import ENTRY, GITHUB, GITLAB, fetch_json

TAGS = ["🆓", "💲", "🔌"]
UNTAGGED_SECTION = "Related Lists"
NOT_IN_CONTENTS = {"Contents", UNTAGGED_SECTION, "Contributing", "Footnotes"}
MAX_AGE = timedelta(days=365)
MIN_STARS = 100


def parse(text):
    """Return (entries, headings, contents, errors) for a README."""
    entries, headings, contents, errors = [], [], [], []
    section = group = None
    in_code = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if m := re.match(r"(##+) (.+)", line):
            group = m.group(2)
            if m.group(1) == "##":
                section = group
                headings.append(section)
        elif section == "Contents" and (m := re.match(r"- \[(.+)\]\((#.+)\)$", line)):
            contents.append(m.groups())
        elif section and re.match(r"\s*[-*+] ", line):
            if m := ENTRY.match(line):
                entries.append({
                    "line": number,
                    "section": section,
                    "group": group,
                    "name": re.match(r"- \[([^\]]+)\]", line).group(1),
                    "url": m.group("url"),
                    "tags": m.group("tags").split(),
                    "stars": m.group("stars"),
                    "description": m.group("rest")[len(" - "):],
                })
            else:
                errors.append((number, "expected `- [Name](link) 🆓 - Description.`"))
    return entries, headings, contents, errors


def anchor(heading):
    return "#" + re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def check_format(entries, headings, contents):
    errors = []
    urls, names, previous = {}, {}, {}
    for e in entries:
        line, name, tags = e["line"], e["name"], e["tags"]
        if e["section"] != UNTAGGED_SECTION:
            if unknown := [t for t in tags if t not in TAGS]:
                errors.append((line, f"{name}: unknown tag {' '.join(unknown)}"))
            elif tags != [t for t in TAGS if t in tags]:
                errors.append((line, f"{name}: tags must be unique and in the order {' '.join(TAGS)}"))
            if not {"🆓", "💲"} & set(tags):
                errors.append((line, f"{name}: needs 🆓, 💲, or both"))
        if not e["description"].endswith("."):
            errors.append((line, f"{name}: description must end with a period"))

        for seen, key in ((urls, e["url"].rstrip("/").casefold()), (names, name.casefold())):
            if key in seen:
                errors.append((line, f"{name}: already listed on line {seen[key]}"))
                break
            seen[key] = line

        before = previous.get(e["group"])
        if before and name.casefold() < before.casefold():
            errors.append((line, f"{name}: must come before {before} alphabetically"))
        previous[e["group"]] = name

    expected = [(h, anchor(h)) for h in headings if h not in NOT_IN_CONTENTS]
    if contents != expected:
        wrong = [h for h, _ in expected if (h, anchor(h)) not in contents]
        wrong += [h for h, a in contents if (h, a) not in expected]
        errors.append((1, "Contents does not match the headings: " + (", ".join(wrong) or "wrong order")))
    return errors


def repo_info(url, token):
    """Return (listed path, current path, archived, last activity, stars)."""
    if m := GITHUB.match(url):
        r = fetch_json(f"https://api.github.com/repos/{m.group(1)}", token)
        return m.group(1), r["full_name"], r["archived"], r["pushed_at"], r["stargazers_count"]
    if m := GITLAB.match(url):
        project = urllib.parse.quote(m.group(1), safe="")
        r = fetch_json(f"https://gitlab.com/api/v4/projects/{project}")
        # Anonymous GitLab responses leave out `archived`.
        return (m.group(1), r["path_with_namespace"], r.get("archived", False),
                r["last_activity_at"], r["star_count"])
    return None


def check_online(entry, token):
    """Return (errors, warnings) for one entry."""
    line, name = entry["line"], entry["name"]
    try:
        info = repo_info(entry["url"], token)
    except urllib.error.HTTPError as e:
        reason = "repository not found" if e.code == 404 else f"lookup failed: {e}"
        return [(line, f"{name}: {reason}")], []
    except Exception as e:
        return [(line, f"{name}: lookup failed: {e}")], []
    if info is None:
        return [], []

    listed, current, archived, active, stars = info
    errors, warnings = [], []
    if listed.casefold() != current.casefold():
        errors.append((line, f"{name}: moved from {listed} to {current}"))
    if archived:
        errors.append((line, f"{name}: repository is archived"))
    if datetime.now(timezone.utc) - datetime.fromisoformat(active.replace("Z", "+00:00")) > MAX_AGE:
        errors.append((line, f"{name}: no activity since {active[:10]}"))
    if stars < MIN_STARS:
        warnings.append((line, f"{name}: {stars} stars; note other adoption in the PR"))
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Check README entries against CONTRIBUTING.md.")
    parser.add_argument("readme", nargs="?", default="README.md")
    parser.add_argument("--online", action="store_true", help="also check each repository's health")
    parser.add_argument("--base", metavar="OLD_README", help="only check links not in this file online")
    args = parser.parse_args()

    with open(args.readme, encoding="utf-8") as f:
        entries, headings, contents, errors = parse(f.read())
    errors += check_format(entries, headings, contents)
    warnings, checked = [], []

    if args.online:
        known = set()
        if args.base:
            with open(args.base, encoding="utf-8") as f:
                known = {e["url"] for e in parse(f.read())[0]}
        checked = [e for e in entries if e["url"] not in known]
        token = os.environ.get("GITHUB_TOKEN")
        with ThreadPoolExecutor(max_workers=8) as pool:
            for errs, warns in pool.map(lambda e: check_online(e, token), checked):
                errors += errs
                warnings += warns

    for level, findings in (("error", errors), ("warning", warnings)):
        for line, message in sorted(findings):
            print(f"{args.readme}:{line}: {level}: {message}")
    print(f"{len(entries)} entries, {len(checked)} checked online: "
          f"{len(errors)} errors, {len(warnings)} warnings", file=sys.stderr)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
