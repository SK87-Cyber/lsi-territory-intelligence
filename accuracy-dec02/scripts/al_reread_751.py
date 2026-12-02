#!/usr/bin/env python3
"""Re-read every Alabama letting on record for Section 751 lighting lines (Build 10.2z).

Usage: python3 -I al_reread_751.py <parsed_dir> <AL_YEAR.cur.json> <AL_YEAR.new.json> <report.json>
  parsed_dir: one JSON per letting from refresh-nov25/scripts/al_tab_parse.py (l<mon><dd><yy>.json)

Why: Section 751 joined the lighting dictionary at the Aug 28, 2026 letting with three families (751D/K/L) and the
earlier lettings were never read again for it. This pass applies one dictionary to all thirteen lettings.
Dictionary (lighting side): Section 750 as before; Section 751 complete -- D replace wiring (infrastructure),
K replace luminaire (luminaire, hardware), G/I/J/L/M/N remove, store, install state-owned, modify (work).
756A conduit counts only beside a 750/751 item, as in the year read.
Gate 1: every contract re-adds to ALDOT's printed Contract Total for every bidder (the parser's own gate).
Gate 2: a contract with no newly dictionaried line must reproduce its published row to the cent, line for line.
"""
import json, sys, glob, os

SUB = {"750A": "assembly", "750B": "assembly", "750H": "control", "750I": "control",
       "750C": "infrastructure", "750D": "infrastructure", "750E": "infrastructure", "750F": "infrastructure",
       "750G": "infrastructure", "750Z": "lump", "750J": "work", "756A": "infrastructure",
       "751D": "infrastructure", "751K": "luminaire",
       "751G": "work", "751I": "work", "751J": "work", "751L": "work", "751M": "work", "751N": "work"}
HW = {"assembly", "control", "luminaire"}
LET = {"ljul2525": "Jul 25, 2025", "laug2925": "Aug 29, 2025", "lsep2625": "Sep 26, 2025", "lnov0725": "Nov 7, 2025",
       "ldec0525": "Dec 5, 2025", "ljan3026": "Jan 30, 2026", "lfeb2726": "Feb 27, 2026", "lmar2726": "Mar 27, 2026",
       "lapr2426": "Apr 24, 2026", "lmay2926": "May 29, 2026", "ljun2626": "Jun 26, 2026", "ljul3126": "Jul 31, 2026",
       "laug2826": "Aug 28, 2026"}

def light_row(c):
    rk = sorted(c["ranking"], key=lambda r: r["total"]); low = rk[0]["name"]; low_c = rk[0]["total"]
    has = any(it["code"].startswith(("750", "751")) for it in c["items"])
    if not has: return None
    l2 = 0; split = {"hardware": 0, "infrastructure": 0, "work": 0, "lump": 0}
    shw = {"luminaire": 0, "pole": 0, "assembly": 0, "control": 0}; per = {r["name"]: 0 for r in rk}
    items = []; lum = pole = 0.0
    for it in c["items"]:
        fam = it["code"][:4]
        if fam not in SUB: continue
        sub = SUB[fam]; ext = it["prices"][low]["ext"]; l2 += ext
        split["hardware" if sub in HW else sub if sub in ("lump", "work") else "infrastructure"] += ext
        if sub in HW: shw[sub] += ext
        if sub == "assembly": lum += it["qty"]; pole += it["qty"]
        if sub == "luminaire": lum += it["qty"]
        for n in per: per[n] += it["prices"][n]["ext"]
        for n, p in it["prices"].items():      # line gate: quantity x unit price = printed extension
            if not it["lump"]: assert abs(round(it["qty"] * p["unit"]) - p["ext"]) <= 1, (c["cid"], it["line"], n)
        items.append({"line": it["line"], "code": it["code"], "section": it["code"][:3], "desc": it["desc"], "qty": it["qty"],
                      "unit": it["unit"], "prices": {n: (p["ext"] if it["lump"] else p["unit"]) / 100 for n, p in it["prices"].items()},
                      "sub": sub})
    assert sum(split.values()) == l2 and sum(shw.values()) == split["hardware"]
    return {"low": low, "lowAmt": low_c / 100, "bidders": len(rk), "l2": l2 / 100, "product": split["hardware"] / 100,
            "split": {k: v / 100 for k, v in split.items()}, "splitHw": {k: v / 100 for k, v in shw.items()},
            "nItems": c["nItems"], "rng": [min(per.values()) / 100, max(per.values()) / 100],
            "cls": "L1" if l2 / low_c >= 0.5 else "L2", "share": round(l2 / low_c, 3), "items": items, "lumN": lum, "poleN": pole}

def main(pdir, cur_p, new_p, rep_p):
    Y = json.load(open(cur_p)); cur = {r["id"]: r for r in Y["lighting"]}; allr = {r["id"]: r for r in Y["all"]}
    rep = {"contracts": 0, "reconciled": 0, "changed": [], "unchanged": 0, "newLighting": [], "linesAdded": 0}
    out = []; seen = set()
    for f in sorted(glob.glob(os.path.join(pdir, "l*.json"))):
        let = LET[os.path.basename(f)[:-5]]
        for c in json.load(open(f)):
            rep["contracts"] += 1; assert c["reconciled"], c["cid"]; rep["reconciled"] += 1
            a = allr[c["cid"]]; assert a["let"] == let and abs(a["lowAmt"] - min(r["total"] for r in c["ranking"]) / 100) < 0.005, c["cid"]
            row = light_row(c); old = cur.get(c["cid"]); seen.add(c["cid"])
            if row is None: assert old is None, c["cid"]; continue
            if old is None: rep["newLighting"].append(c["cid"]); raise SystemExit("new lighting contract %s: needs a full row" % c["cid"])
            oldl = {i["line"] for i in old["items"]}; newl = [i for i in row["items"] if i["line"] not in oldl]
            assert oldl <= {i["line"] for i in row["items"]}, c["cid"]
            for i in row["items"]:                                   # carried lines: same unit prices as published
                o = next((x for x in old["items"] if x["line"] == i["line"]), None)
                if o: assert o["code"] == i["code"] and o["sub"] == i["sub"] and all(abs(o["prices"][n] - v) < 0.005 for n, v in i["prices"].items()), (c["cid"], i["line"])
            if not newl:
                for k in ("l2", "product", "lumN", "poleN", "cls", "nItems"): assert old[k] == row[k] or abs(old[k] - row[k]) < 0.005, (c["cid"], k, old[k], row[k])
                for k in ("split", "splitHw"): assert all(abs(old[k][x] - row[k][x]) < 0.005 for x in row[k]), (c["cid"], k)
                rep["unchanged"] += 1; continue
            new = dict(old); new.update({k: row[k] for k in ("l2", "product", "split", "splitHw", "rng", "cls", "share", "items", "lumN", "poleN")})
            if new["cls"] != allr[c["cid"]]["cls"]: allr[c["cid"]]["cls"] = new["cls"]
            rep["linesAdded"] += len(newl)
            rep["changed"].append({"id": c["cid"], "let": let, "county": old["county"], "l2_old": old["l2"], "l2_new": new["l2"],
                                   "product_old": old["product"], "product_new": new["product"], "cls_old": old["cls"], "cls_new": new["cls"],
                                   "lumN_old": old["lumN"], "lumN_new": new["lumN"],
                                   "added": [{"line": i["line"], "code": i["code"], "desc": i["desc"], "qty": i["qty"], "unit": i["unit"], "sub": i["sub"],
                                              "low": i["prices"][new["low"]]} for i in newl]})
            cur[c["cid"]] = new
    assert seen == set(allr), "letting files do not cover the record"
    Y["lighting"] = [cur[r["id"]] for r in Y["lighting"]]; Y["all"] = [allr[r["id"]] for r in Y["all"]]
    rep["lighting_old"] = round(sum(r["l2"] for r in json.load(open(cur_p))["lighting"]), 2); rep["lighting_new"] = round(sum(r["l2"] for r in Y["lighting"]), 2)
    rep["product_old"] = round(sum(r["product"] for r in json.load(open(cur_p))["lighting"]), 2); rep["product_new"] = round(sum(r["product"] for r in Y["lighting"]), 2)
    json.dump(Y, open(new_p, "w"), separators=(",", ":")); json.dump(rep, open(rep_p, "w"), indent=1)
    print("contracts %d reconciled %d | lighting rows unchanged %d changed %d | lines added %d | lighting $%s -> $%s | hardware $%s -> $%s" % (
        rep["contracts"], rep["reconciled"], rep["unchanged"], len(rep["changed"]), rep["linesAdded"],
        f'{rep["lighting_old"]:,.2f}', f'{rep["lighting_new"]:,.2f}', f'{rep["product_old"]:,.2f}', f'{rep["product_new"]:,.2f}'))
if __name__ == "__main__": main(*sys.argv[1:5])
