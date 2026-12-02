#!/usr/bin/env python3
"""Builds 10.2aa and 10.2ab: write the document sweep into template.html (run from the repository root).
Usage: python3 -I accuracy-dec02/scripts/apply_sweep.py AR accuracy-dec02/data/ar_sweep.json
       python3 -I accuracy-dec02/scripts/apply_sweep.py SC accuracy-dec02/data/sc_sweep.json
Each "add" line in the sweep file (written by doc_sweep.py from the agency's own tabulation) joins its contract's items with
every bidder's unit price; the contract's totals, split, range, share and counts are then recomputed from its items."""
import json, re, sys
st, sweep_p = sys.argv[1:3]
s = open("template.html", encoding="utf-8").read()
def line(name):
    m = re.search(r"^const %s *= *(\{.*\});?$" % name, s, re.M); assert m, name; return m
SUB = {"904999": "assembly", "905504": "assembly", "905505": "assembly", "905506": "assembly", "714732": "luminaire", "6888165": "luminaire"}
HW = ("luminaire", "pole", "assembly", "control")
def recompute(c):
    low = c["low"]; tot = {}; split = {"hardware": 0.0, "infrastructure": 0.0, "work": 0.0, "lump": 0.0}; hw = {k: 0.0 for k in HW}; lum = pole = 0.0; q = []
    for it in c["items"]:
        n = it["qty"] if it["qty"] is not None else 1.0
        for b, p in it["prices"].items(): tot[b] = tot.get(b, 0.0) + p * n
        v = it["prices"][low] * n; sub = it["sub"]
        if sub in HW:
            split["hardware"] += v; hw[sub] += v; q.append("%g × %s" % (n, it["desc"]))
            if sub in ("luminaire", "assembly"): lum += n
            if sub in ("pole", "assembly"): pole += n
        else: split[sub] += v
    r2 = lambda v: round(v + 1e-9, 2)
    had_lump = "lump" in c.get("split", {})
    c["l2"] = r2(tot[low]); c["product"] = r2(split["hardware"])
    c["split"] = {k: r2(v) for k, v in split.items() if k != "lump" or had_lump or v}
    c["splitHw"] = {k: r2(v) for k, v in hw.items()}; c["lumN"] = lum; c["poleN"] = pole
    c["rng"] = [r2(min(tot.values())), r2(max(tot.values()))]; c["share"] = round(c["l2"] / c["lowAmt"], 3); c["quantities"] = q
    assert abs(sum(c["split"].values()) - c["l2"]) < 0.02 and abs(sum(c["splitHw"].values()) - c["product"]) < 0.02, c["id"]

sw = json.load(open(sweep_p)); name = st + "_YEAR"; m = line(name); Y = json.loads(m.group(1))
before = (sum(c["l2"] for c in Y["lighting"]), sum(c["product"] for c in Y["lighting"]), len(Y["lighting"]))
for a in sw["add"]:
    c = next((x for x in Y["lighting"] if x["id"] == a["job"]), None)
    if c is None:                                   # the contract was on record with no lighting: it joins the lighting list
        row = next(x for x in Y["all"] if x["id"] == a["job"]); tmpl = a["contract"]
        assert row["low"] == tmpl["low"] and abs(row["lowAmt"] - tmpl["lowAmt"]) < 0.01
        c = dict(tmpl); c["items"] = []; c["split"] = {"hardware": 0, "infrastructure": 0, "work": 0, "lump": 0}
        Y["lighting"].append(c); Y["lighting"].sort(key=lambda x: [r["id"] for r in Y["all"]].index(x["id"])); row["cls"] = c["cls"]
    assert all((i["line"], i["code"]) != (a["line"], a["code"]) for i in c["items"]), a
    assert set(a["prices"]) == {b for b in (x[0] for x in next(r for r in Y["all"] if r["id"] == a["job"])["bidders"])}, a
    it = {"line": a["line"], "code": a["code"], "section": a["code"][:3], "desc": a["desc"], "qty": a["qty"], "unit": a["unit"], "prices": a["prices"], "sub": SUB[a["code"]]}
    hwi = [k for k, i in enumerate(c["items"]) if i["sub"] in HW]; pos = (hwi[-1] + 1) if hwi else min(1, len(c["items"]))
    c["items"].insert(pos, it)
    recompute(c)
after = (sum(c["l2"] for c in Y["lighting"]), sum(c["product"] for c in Y["lighting"]), len(Y["lighting"]))
if st == "AR":
    Y["lightRule"] = ("a roadway-illumination item by name (LED illumination poles, luminaire assemblies, high-mast assemblies, roadway-lighting "
                      "reinstallation), whether ARDOT numbers it in Section 714 or under a special-provision number (904999, 905504 to 905506), "
                      "or ARDOT's 708451 conductors for luminaires")
    d = line("AR_DICT"); D = json.loads(d.group(1))
    D["falseFriends"] = [f for f in D["falseFriends"] if not f.startswith("714732")]
    D["falseFriends"] += ["714689 METAL GRATING FOR PLATFORM (structure on a high-mast service platform)", "707225 IN-ROAD LIGHTING SYSTEM (crosswalk warning device)"]
    D["families"].insert(1, ["904999 · 905504 – 905506", "LED roadway illumination poles priced under special-provision numbers instead of the 714 series — read by name (document sweep, Dec 2, 2026)", "hardware"])
    D["families"].insert(3, ["714732", "Submersible luminaire (1,500 lumens, LED)", "hardware"])
    s2 = s[:d.start(1)] + json.dumps(D, separators=(",", ":"), ensure_ascii=True) + s[d.end(1):]
    m = re.search(r"^const %s *= *(\{.*\});?$" % name, s2, re.M); s = s2
if st == "SC":
    Y["lightRule"] = Y["lightRule"] + ", or a luminaire the contract buys for a signal pole (6888165, furnish and install single luminaire including arms and hardware)"
s = s[:m.start(1)] + json.dumps(Y, separators=(",", ":"), ensure_ascii=False) + s[m.end(1):]
open("template.html", "w", encoding="utf-8").write(s)
print(st, "lighting $%.2f -> $%.2f; hardware $%.2f -> $%.2f; contracts %d -> %d; lines added %d" % (before[0], after[0], before[1], after[1], before[2], after[2], len(sw["add"])))
