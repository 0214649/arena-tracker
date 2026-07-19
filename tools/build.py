#!/usr/bin/env python3
"""Assemble index.html from template + icons + verified checked list."""
import json, sys

SP = "."
icons = json.load(open(f"{SP}/icons.json"))
checked = json.load(open(f"{SP}/checked.json"))
roster = list(icons.keys())

missing = [c for c in checked if c not in roster]
if missing:
    sys.exit(f"checked names not in roster: {missing}")

html = open(f"{SP}/template.html").read()
html = html.replace("__ICONS__", json.dumps(icons))
html = html.replace("__ROSTER__", json.dumps(roster))
html = html.replace("__DEFAULT_CHECKED__", json.dumps(checked))
out = sys.argv[1] if len(sys.argv) > 1 else f"{SP}/index.html"
open(out, "w").write(html)
print(f"wrote {out}: {len(roster)} champs, {len(checked)} pre-checked, {len(html)//1024} KB")
