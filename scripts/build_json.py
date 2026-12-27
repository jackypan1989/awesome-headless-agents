#!/usr/bin/env python3
"""Generate tools.json, the machine-readable version of the README list.

Usage: python3 scripts/build_json.py [--check]

README.md is the source of truth; never edit tools.json by hand. With --check,
writes nothing and exits 1 if tools.json does not match README.md.
"""

import argparse
import json
import sys
from pathlib import Path

from check_list import UNTAGGED_SECTION, parse

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
OUTPUT = ROOT / "tools.json"


def star_count(text):
    """Turn a README count such as "40.7k" into 40700, or None if absent."""
    if text is None:
        return None
    return round(float(text[:-1]) * 1000) if text.endswith("k") else int(text)


def build(readme):
    entries, _, _, errors = parse(readme)
    if errors:
        raise ValueError("\n".join(f"README.md:{line}: {message}" for line, message in errors))
    tools = [
        {
            "name": e["name"],
            "url": e["url"],
            "section": e["section"],
            "subsection": e["group"] if e["group"] != e["section"] else None,
            "description": e["description"],
            "open_source": "🆓" in e["tags"],
            "paid": "💲" in e["tags"],
            "has_mcp_server": "🔌" in e["tags"],
            "stars": star_count(e["stars"]),
        }
        for e in entries
        if e["section"] != UNTAGGED_SECTION
    ]
    return json.dumps({"tools": tools}, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Generate tools.json from README.md.")
    parser.add_argument("--check", action="store_true", help="fail if tools.json is out of date")
    args = parser.parse_args()

    try:
        expected = build(README.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit(str(e))
    if not args.check:
        OUTPUT.write_text(expected, encoding="utf-8")
    elif not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != expected:
        sys.exit("tools.json is out of date; run: python3 scripts/build_json.py")


if __name__ == "__main__":
    main()
