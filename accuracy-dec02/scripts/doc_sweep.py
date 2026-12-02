#!/usr/bin/env python3
"""Document sweep, Arkansas: every line in ARDOT's Bid Tabulation Summaries whose printed name carries a lighting word,
set against the lighting lines on record for the same job. Run from the repository root.
Usage: python3 -I accuracy-dec02/scripts/doc_sweep.py <dir of pdftotext -layout texts> [--json out.json]
A line not on record is printed with the ruling the rules below give it; "ADD" lines are what apply_sweep.py writes."""
import glob, json, os, re, sys
src = sys.argv[1]
s = open("template.html", encoding="utf-8").read()
Y = json.loads(re.search(r"^const AR_YEAR *= *(\{.*\});?$", s, re.M).group(1))
rec = {c["id"]: {(i["line"], i["code"]) for i in c["items"]} for c in Y["lighting"]}
ids = {c["id"] for c in Y["all"]}
WORD = re.compile(r"LUMINAIRE|LIGHTING|ILLUMINAT|HIGH ?MAST|STREET ?LIGHT|LIGHT (POLE|STANDARD)|\bLIGHTS?\b", re.I)
# ARDOT numbers traffic-signal mast arms and poles in the 714 series beside its illumination poles, so every 714 line is swept
# whatever its name, and the signal lines are ruled out by name.
ITEM = re.compile(r"^(\d{4}) - (\d{6}) - (.*) - ([\d,]+\.\d{3}) (\S.*?)\s*$")
BID = re.compile(r"^\s+([A-Z0-9]{4,8})\s{2,}(\S.*?\S)\s{2,}([\d,]+\.\d{2})\s+([\d,]+\.\d{2})\s*$")
def ruling(job, code, desc):
    d = desc.upper()
    if "TRAFFIC SIGNAL" in d or "MAST ARM" in d: return "out", "traffic-signal mast arm and pole that ARDOT numbers in the 714 series"
    if "PORTABLE CONSTRUCTION LIGHTING" in d: return "out", "portable construction lighting, removed when the job ends"
    if "GRATING" in d: return "out", "metal grating for a high-mast service platform, structure and not a light"
    if "IN-ROAD LIGHTING" in d or "CROSSWALK" in d: return "out", "in-road crosswalk lighting system (Section 707), a pedestrian warning device"
    if re.search(r"REMOV", d) and job not in rec: return "out", "removal only, in a job that builds no lighting"
    return "ADD", ""
found, lines, jobs = [], 0, set()
for fn in sorted(glob.glob(os.path.join(src, "*.txt"))):
    if "Bid-Tabs" not in fn and "BID-TABS" not in fn: continue
    job, cur = None, None
    for ln in open(fn, encoding="utf-8", errors="replace"):
        m = re.search(r"Contract ID:\s*(\S+)", ln)
        if m: job = m.group(1); jobs.add(job); cur = None; continue
        m = ITEM.match(ln)
        if m:
            cur = None
            line, code, desc, qty, unit = m.groups(); desc = re.sub(r"^SP - ", "", desc)
            if WORD.search(desc) or code.startswith("714"):
                lines += 1
                if (line, code) in rec.get(job, ()): continue
                r, why = ruling(job, code, desc)
                cur = {"job": job, "line": line, "code": code, "desc": desc, "qty": float(qty.replace(",", "")), "unit": unit, "prices": {}, "ruling": r, "reason": why, "doc": os.path.basename(fn)}
                found.append(cur)
            continue
        m = BID.match(ln)
        if m and cur is not None: cur["prices"][m.group(2)] = float(m.group(3).replace(",", ""))
add = [f for f in found if f["ruling"] == "ADD"]; out = [f for f in found if f["ruling"] == "out"]
print(f"jobs in the documents {len(jobs)}, of them in the record {len(jobs & ids)} of {len(ids)}; missing from the documents {sorted(ids - jobs)}")
print(f"lighting-named lines {lines}; not on record {len(found)}: add {len(add)}, ruled out {len(out)}")
why = {}
for f in out: why[f["reason"]] = why.get(f["reason"], 0) + 1
for k, v in sorted(why.items(), key=lambda x: -x[1]): print(f"  out {v:3d}  {k}")
for f in add: print("  ADD", f["job"], f["line"], f["code"], f["desc"], f["qty"], f["unit"], f["prices"])
if "--json" in sys.argv: json.dump({"add": add, "out": out, "jobs": len(jobs & ids), "of": len(ids), "linesNamed": lines}, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1, ensure_ascii=False)
