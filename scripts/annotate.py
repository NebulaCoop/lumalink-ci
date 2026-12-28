"""Prints a `lumalink check --json` report as GitHub annotations, each on its file and line.

annotate.py <report.json> <mod folder in the repository> <the staged copy's folder name>
BUILT (the build step's outcome) and PACK (true or false) come from the environment.
"""
import json, os, re, sys

report, mod, folder = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]

def at(path):
    return os.path.normpath(os.path.join(mod, path))

def clean(text):
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")

def kind(level):
    return {"error": "error", "warning": "warning"}.get(level, "notice")

for f in report.get("findings", []):
    # With a failed build the code is missing; that is the build's error, not one more.
    if os.environ.get("BUILT") != "success" and f.get("code") in ("L500", "L501"):
        continue
    where = []
    if f.get("file") and f["file"] != folder:
        where.append(f"file={at(f['file'])}")
        if f.get("line"):
            where.append(f"line={f['line']}")
            if f.get("column"):
                where.append(f"col={f['column']}")
    where.append(f"title={f.get('code', 'LumaLink')}")
    print(f"::{kind(f.get('level'))} {','.join(where)}::{clean(f.get('message', ''))}")

for s in report.get("script", []):
    m = re.match(r"(error|warning|note) (\w+): (.*) \(([^()]+):(\d+):(\d+)\)$", s.get("text", ""))
    if m:
        print(f"::{kind(m[1])} file={at(m[4])},line={m[5]},col={m[6]},title={m[2]}::{clean(m[3])}")

hint = ""
if os.environ.get("PACK") == "true":
    hint = " Packing needs every rule checked: give the game input, or set pack to false."
for n in report.get("not_checked", []):
    print(f"::warning title={n.get('code')} not checked::{clean(n.get('because', ''))} "
          f"(places: {n.get('places', 0)}).{hint}")
