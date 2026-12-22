#!/usr/bin/env python3
"""Build the Southeast DOT Lighting Intelligence site from template.html.

Usage:  python3 build.py 1.6          -> writes southeast-dot-lighting-intelligence-build-1.6.html
        python3 build.py 1.6 --out /mnt/user-data/outputs

The template never contains the logos; it contains two placeholders,
__LSI_B64__ and __COOPER_B64__, which this script replaces with base64 PNGs.
Edit template.html, never the built file.
"""
import json, base64, sys, os, re

here = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
build = args[0] if args else None
out_dir = here
if "--out" in sys.argv:
    out_dir = sys.argv[sys.argv.index("--out") + 1]

tpl = open(os.path.join(here, "template.html"), encoding="utf-8").read()
assert tpl.count("__LSI_B64__") == 1 and tpl.count("__COOPER_B64__") == 1, "template placeholders missing"

if build:
    # stamp the build number everywhere it appears
    tpl = re.sub(r"Build \d+\.\d+[a-z]{0,2}", f"Build {build}", tpl)

geo_path = os.path.join(here, "geo-se.json")
if os.path.exists(geo_path):
    geo = open(geo_path, encoding="utf-8").read().strip()
    print(f"embedding geo-se.json ({os.path.getsize(geo_path):,} bytes) - map renders offline")
else:
    geo = "null"
    print("no geo-se.json - the built page will load boundaries from the CDN")
assert tpl.count("__GEO_JSON__") == 1, "geometry placeholder missing"
tpl = tpl.replace("__GEO_JSON__", geo)

# Roadways: the per-state map lines (roadways/XX.json, built by roadways/tools from each agency's public map
# services) and the map page that shows them (roadways/roadways.html). Both go into the main script as JavaScript
# values, so every "<" is written as \u003c: the HTML parser must never see a tag inside the script.
roads_dir = os.path.join(here, "roadways")
roads = {}
for fn in sorted(os.listdir(roads_dir)) if os.path.isdir(roads_dir) else []:
    if re.fullmatch(r"[A-Z]{2}\.json", fn):
        roads[fn[:2]] = json.load(open(os.path.join(roads_dir, fn), encoding="utf-8"))
roads_doc = open(os.path.join(roads_dir, "roadways.html"), encoding="utf-8").read() if roads else ""
assert not roads or roads_doc.count("__ROADS_PAYLOAD__") == 1, "roadways page has no payload slot"
safe = lambda v: json.dumps(v, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
assert tpl.count("__ROADWAYS_JSON__") == 1 and tpl.count("__ROADWAYS_DOC__") == 1, "roadways placeholders missing"
tpl = tpl.replace("__ROADWAYS_JSON__", safe(roads)).replace("__ROADWAYS_DOC__", safe(roads_doc))
print(f"embedding roadways for {', '.join(roads) or 'no state'} ({sum(os.path.getsize(os.path.join(roads_dir, k + '.json')) for k in roads):,} bytes of lines)")

lsi = base64.b64encode(open(os.path.join(here, "lsi-logo.png"), "rb").read()).decode()
coop = base64.b64encode(open(os.path.join(here, "cooper-logo.png"), "rb").read()).decode()
html = tpl.replace("__LSI_B64__", lsi).replace("__COOPER_B64__", coop)

name = f"southeast-dot-lighting-intelligence-build-{build}.html" if build else "southeast-dot-lighting-intelligence.html"
path = os.path.join(out_dir, name)
os.makedirs(out_dir, exist_ok=True)
open(path, "w", encoding="utf-8").write(html)
print(f"wrote {path} ({len(html):,} bytes)")
