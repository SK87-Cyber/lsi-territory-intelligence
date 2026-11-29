#!/usr/bin/env python3
"""Read KYTC's Notices to Contractors: for each call, the contract ID and the Highway Plan item numbers ("SYP NO.") printed under it.
Usage: python3 -I ky_parse_notices.py <folder of ntc_*.txt> <out ky_ntc.json>"""
import glob, json, re, sys, collections
folder, out = sys.argv[1], sys.argv[2]
R = collections.OrderedDict()
for fn in sorted(glob.glob(folder + "/ntc_*.txt")):
    t = open(fn, errors="replace").read()
    # drop page headers so a block that runs over a page stays whole
    t = re.sub(r"\n\s*KENTUCKY TRANSPORTATION CABINET\s*\n.*?NOTICE TO CONTRACTORS[^\n]*\n", "\n", t, flags=re.S)
    parts = re.split(r"\n\s*CALL\s+(\d{3})\s+CONTRACT ID\s+(\d{6})\s*\n", t)
    date = re.search(r"ntc_(\d{4}-\d{2}-\d{2})", fn).group(1)
    for i in range(1, len(parts), 3):
        call, cid, body = parts[i], parts[i + 1], parts[i + 2]
        body = re.split(r"\n\s*(?:PROPOSALS? |BID PROPOSALS|SPECIMEN PROPOSALS|A CONTRACTOR MAY|NOTE:|THE FOLLOWING)", body)[0] if i + 3 >= len(parts) else body
        key = cid[:2] + "-" + cid[2:]
        syp = re.findall(r"SYP NO\.?\s*(\d{1,2}-\d{3,5}(?:\.\d{2})?)", body)
        r = R.setdefault(key, {"call": call, "let": date, "syp": [], "text": "", "files": []})
        for s in syp:
            if s not in r["syp"]:
                r["syp"].append(s)
        txt = re.sub(r"\s+", " ", body).strip()
        if len(txt) > len(r["text"]):
            r["text"] = txt
        r["files"].append(fn.split("/")[-1])
json.dump(R, open(out, "w"), indent=0)
print("contracts in the notices", len(R), "| with an item number", sum(1 for v in R.values() if v["syp"]), "| item numbers", sum(len(v["syp"]) for v in R.values()))
