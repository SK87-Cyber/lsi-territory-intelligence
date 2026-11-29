#!/usr/bin/env python3
"""KYTC Active Highway Plan lines for the item numbers printed in the Notices to Contractors.
Usage: python3 -I ky_pull_plan.py <ky_ntc.json> <KY_YEAR.json> <out ky_plan.json>      (also writes ky_plan_raw.json, which ky_build.py reads)"""
import json, re, sys, time, urllib.parse, urllib.request, collections
NTC, YEAR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
B = "https://maps.kytc.ky.gov/arcgis/rest/services/Apps/ActiveHighwayPlan_Ext_Prd/MapServer/"
ID = "KYTCDynamic_Highways.DBO.Project_Locations_Line.Identifier"
def post(url, params, tries=4):
    data = urllib.parse.urlencode(params).encode()
    for k in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"User-Agent": "Mozilla/5.0"}), timeout=180))
        except Exception:
            if k == tries - 1: raise
            time.sleep(3)
def norm(s):   # "03-08857.00" as the notice prints it -> "3-8857.00" as the map layer holds it
    d, rest = s.split("-"); item, sub = (rest.split(".") + ["00"])[:2]   # one notice prints an item with no decimals
    return "%d-%d.%s" % (int(d), int(item), sub)
N = json.load(open(NTC)); Y = json.load(open(YEAR))
want = collections.defaultdict(list)
for c in Y["all"]:
    for s in (N.get(c["id"]) or {}).get("syp", []):
        want[norm(s)].append((c["id"], s))
V = sorted(want); feats = {0: [], 1: [], 2: []}
for lyr in (0, 1, 2):
    for i in range(0, len(V), 40):
        w = "%s IN (%s)" % (ID, ",".join("'%s'" % v for v in V[i:i + 40]))
        d = post(B + str(lyr) + "/query", {"where": w, "outFields": "*", "outSR": 4326, "returnGeometry": "true", "geometryPrecision": 5, "f": "json"})
        if "features" not in d: raise RuntimeError(str(d)[:300])
        feats[lyr] += d["features"]
        if d.get("exceededTransferLimit"): print("  WARNING transfer limit", lyr, i)
    print("layer", lyr, "features", len(feats[lyr]), "items", len({f["attributes"][ID] for f in feats[lyr]}))
json.dump(feats, open(OUT.replace(".json", "_raw.json"), "w"))
O = {}
for lyr in (0, 1, 2):
    for f in feats[lyr]:
        a = f["attributes"]; g = f.get("geometry") or {}; paths = [p for p in g.get("paths", []) if len(p) > 1]
        if not paths: continue
        for cid, printed in want.get(a[ID], []):
            r = O.setdefault(cid, {"pi": [], "lines": [], "points": [], "u": ""})
            if printed not in r["pi"]: r["pi"].append(printed)
            seen = {(round(l[0][0], 4), round(l[0][1], 4), round(l[-1][0], 4), round(l[-1][1], 4), len(l)) for l in r["lines"]}
            for p in paths:
                k = (round(p[0][0], 4), round(p[0][1], 4), round(p[-1][0], 4), round(p[-1][1], 4), len(p))
                if k not in seen:
                    seen.add(k); r["lines"].append([[round(x[0], 5), round(x[1], 5)] for x in p])
json.dump(O, open(OUT, "w"), separators=(",", ":"))
lit = {c["id"] for c in Y["lighting"]}; withS = {c["id"] for c in Y["all"] if (N.get(c["id"]) or {}).get("syp")}
print("KY contracts", len(Y["all"]), "| with an item number in the notice", len(withS), "| with KYTC's line", len(O), "| lighting", len(lit), "drawn", len(lit & set(O)), "| lighting not on the map", sorted(lit - set(O)))
print("item numbers not on any layer", sorted(set(V) - {f["attributes"][ID] for l in feats.values() for f in l})[:40])
