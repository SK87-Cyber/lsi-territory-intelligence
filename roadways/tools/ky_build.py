#!/usr/bin/env python3
"""Kentucky: place each project of each contract from what KYTC itself prints in its Notice to Contractors.

A notice prints every project as
    <COUNTY> COUNTY <project no.> : <road name> (<route>) (MP a) <description> (MP b), A DISTANCE OF x MILES. <work>. SYP NO. dd-nnnnn.nn.
Three KYTC references are used, one project at a time:
  mp      county, route and two milepoints -> KYTC's measured road network (MeasuredRoute, AllRds_M) cut between the two milepoints,
          kept only when the cut is as long as the milepoints and the printed distance say, and the state project number does not name another county, route or mile range
  bridge  the bridge number printed in the text (e.g. 074C00020N) -> its point in KYTC's bridge inventory, kept only when the number's county is the project's county
  plan    the Highway Plan item number ("SYP NO.") -> KYTC's own Active Highway Plan map line, from the current plan or else the latest earlier plan,
          kept only when KYTC files that line under the same county
A road project uses its milepoints, else its plan line. A bridge project (bridge, culvert or deficiency work no longer than half a mile) uses its bridge number,
else its plan line, and never its milepoints: on bridge projects the notices' milepoints sat miles from the bridge in 2 of the 26 cases that could be checked
(checked against the plan lines and the bridge inventory), while on road projects the two agree.
Nothing is placed from a road name or a description. A project with none of the three is left off, and the contract says how many of its projects were placed.

Usage: python3 -I ky_build.py <ky_ntc.json> <KY_YEAR.json> <ky_plan_raw.json from ky_pull_plan.py> <ky_counties_tbl.json> <out ky_projects.json>
ky_counties_tbl.json is the attribute table of the County layer of the MeasuredRoute map service (NAME and SMIS, KYTC's county number)."""
import json, math, re, sys, time, urllib.parse, urllib.request, collections
NTC, YEAR, RAW, CTBL, OUT = sys.argv[1:6]
RT = "https://maps.kytc.ky.gov/arcgis/rest/services/MeasuredRoute/MapServer/0/query"
BR = "https://maps.kytc.ky.gov/arcgis/rest/services/Layers/Bridges_Ext_Prd/MapServer/0/query"
A = "KYTCDynamic_Highways.DBO.TED_CHIPS_ACTIVEPLAN."; ID = "KYTCDynamic_Highways.DBO.Project_Locations_Line.Identifier"
def post(url, params, tries=4):
    data = urllib.parse.urlencode(params).encode()
    for k in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"User-Agent": "Mozilla/5.0"}), timeout=180))
        except Exception:
            if k == tries - 1: raise
            time.sleep(3)
T = json.load(open(CTBL))
CN = {r["NAME"].upper().replace(" ", ""): "%03d" % int(r["SMIS"]) for r in T}   # KYTC county number, 001 to 120 in alphabetical order (not the FIPS code)
NAMES = sorted({r["NAME"].upper() for r in T}, key=len, reverse=True)
SEG = re.compile(r"\b(" + "|".join(re.escape(n) for n in NAMES) + r") COUNTY ((?:(?!COUNTY)[^:]){4,45}?) : ")
ROUTE = r"(I|US|KY|CR|CS|PW)[- ]?(\d{1,4})([A-Z]?)\b"
def norm(s):   # "03-08857.00" as the notice prints it -> "3-8857.00" as the map layer holds it
    d, rest = s.split("-"); item, sub = (rest.split(".") + ["00"])[:2]
    return "%d-%d.%s" % (int(d), int(item), sub)
def segments(text):
    ms = list(SEG.finditer(text))
    for i, m in enumerate(ms):
        yield m.group(1), m.group(2).strip(), text[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(text)]
def miles(l):
    return sum(math.hypot((x2 - x1) * math.cos(math.radians((y1 + y2) / 2)) * 69.17, (y2 - y1) * 69.05) for (x1, y1), (x2, y2) in zip(l, l[1:]))
# ---- plan lines, by item number, with the county KYTC files each under
PLAN = collections.defaultdict(list)
for lyr, feats in json.load(open(RAW)).items():
    for f in feats:
        a = f["attributes"]; paths = [p for p in (f.get("geometry") or {}).get("paths", []) if len(p) > 1]
        if paths: PLAN[a[ID]].append(((a.get(A + "COUNTYNAME") or "").upper().replace(" ", ""), int(a.get(A + "PLANYEAR") or 0), paths))
def plan_lines(item, ckey):
    """The item's lines filed under this county, from the latest plan year that has any."""
    rows = [r for r in PLAN.get(item, []) if r[0] == ckey]
    if not rows: return []
    yr = max(r[1] for r in rows); out = []
    for _, y, paths in rows:
        if y != yr: continue
        for p in paths:
            q = [[round(x[0], 6), round(x[1], 6)] for x in p]
            if q not in out: out.append(q)
    return out
# ---- the printed milepoint reference
def reference(county, projno, seg):
    head = seg[:90]
    m = re.search(r"\(\s*" + ROUTE + r"\s*\)", head) or re.match(r"\s*" + ROUTE, seg)   # the route sits in brackets after the road name, or opens the text
    if not m: return None
    mps_at = seg.find("(MP")
    if mps_at >= 0 and m.start() > mps_at: return None
    pre, num, suf = m.group(1), int(m.group(2)), m.group(3)
    pn = re.match(r"(?:FD|CB|FE)\d\d (\d{3}) (\d{3,4})([A-Z]?) (?:(\d{3})-(\d{3}))?", projno)
    mps = [float(x) for x in re.findall(r"\(MP\s*(\d+(?:\.\d+)?)\)", seg)]
    a = b = None
    if len(mps) >= 2: a, b = mps[0], mps[-1]
    else:
        r = re.search(r"M\.?P\.?\s*(\d+(?:\.\d+)?)\s*TO\s*M\.?P\.?\s*(\d+(?:\.\d+)?)", seg)
        if r: a, b = float(r.group(1)), float(r.group(2))
        else:
            r = re.search(r"AT (?:MP|MILE ?POINT)\s*(\d+(?:\.\d+)?)", seg)
            if r: a = float(r.group(1))
            elif len(mps) == 1: a = mps[0]
    if a is None: return None
    if b is not None and b < a: a, b = b, a
    if pn:   # a state project number carries its own county, route and whole-mile range; all three must agree with the text
        if pn.group(1) != CN.get(county.replace(" ", "")) or int(pn.group(2)) != num: return None
        if pn.group(4) and (a < int(pn.group(4)) - 1.01 or (b if b is not None else a) > int(pn.group(5)) + 1.01): return None
    d = re.search(r"A DISTANCE OF (\d+(?:\.\d+)?) MILES", seg)
    return {"county": county, "pre": pre, "num": num, "suf": suf, "a": a, "b": b, "dist": float(d.group(1)) if d else None}
RC = {}
def route(cnum, pre, num, suf):
    key = (cnum, pre, num, suf)
    if key not in RC:
        if pre == "PW":   # a parkway: the notice writes PW, the network files each parkway under its own two letters
            d = post(RT, {"where": "RT_UNIQUE LIKE '%s-__-%04d%-2s-000'" % (cnum, num, suf), "outFields": "RT_UNIQUE", "returnGeometry": "true", "returnM": "true", "outSR": 4326, "geometryPrecision": 6, "f": "json"})
            fs = [f for f in d.get("features", []) if f["attributes"]["RT_UNIQUE"][4:6] not in ("I ", "US", "KY", "CR", "CS")]
            fs = fs if len({f["attributes"]["RT_UNIQUE"] for f in fs}) == 1 else []
        else:
            d = post(RT, {"where": "RT_UNIQUE='%s-%-2s-%04d%-2s-000'" % (cnum, pre, num, suf), "outFields": "RT_UNIQUE", "returnGeometry": "true", "returnM": "true", "outSR": 4326, "geometryPrecision": 6, "f": "json"})
            fs = d.get("features", [])
        RC[key] = [p for f in fs for p in (f.get("geometry") or {}).get("paths", [])]
    return RC[key]
def cut(paths, a, b):
    out = []
    for p in paths:
        cur = []
        for (x1, y1, m1), (x2, y2, m2) in zip(p, p[1:]):
            if m1 is None or m2 is None or m2 == m1: continue
            lo, hi = (m1, m2) if m1 < m2 else (m2, m1)
            if hi < a or lo > b:
                if len(cur) > 1: out.append(cur)
                cur = []; continue
            at = lambda m: [round(x1 + (m - m1) / (m2 - m1) * (x2 - x1), 6), round(y1 + (m - m1) / (m2 - m1) * (y2 - y1), 6)]
            s, e = (max(a, m1), min(b, m2)) if m1 < m2 else (min(b, m1), max(a, m2))
            ps, pe = at(s), at(e)
            if not cur: cur = [ps]
            elif cur[-1] != ps:
                if len(cur) > 1: out.append(cur)
                cur = [ps]
            cur.append(pe)
        if len(cur) > 1: out.append(cur)
    return out
def at_mp(paths, a):
    for p in paths:
        for (x1, y1, m1), (x2, y2, m2) in zip(p, p[1:]):
            if m1 is None or m2 is None: continue
            if min(m1, m2) <= a <= max(m1, m2):
                t = 0 if m2 == m1 else (a - m1) / (m2 - m1); return [round(x1 + t * (x2 - x1), 6), round(y1 + t * (y2 - y1), 6)]
    return None
def cname(county):   # MCCRACKEN -> McCracken
    return re.sub(r"\bMc([a-z])", lambda m: "Mc" + m.group(1).upper(), county.title())
def rname(L):
    return ("I-%d%s" if L["pre"] == "I" else ("parkway %d%s" if L["pre"] == "PW" else L["pre"] + " %d%s")) % (L["num"], L["suf"])
N = json.load(open(NTC)); Y = json.load(open(YEAR))
# ---- bridge numbers printed in the notices, looked up once
BRID = re.compile(r"\b(\d{3}[BC]\d{5}[NLRP]?)\b")
allb = sorted({b for c in Y["all"] for b in BRID.findall(N[c["id"]]["text"])}); BRG = {}
for i in range(0, len(allb), 60):
    d = post(BR, {"where": "BR_BRIDGEID IN (%s)" % ",".join("'%s'" % b for b in allb[i:i + 60]), "outFields": "BR_BRIDGEID,RT_UNIQUE,MIDPOINT_MP,CNTY_NAME", "outSR": 4326, "returnGeometry": "true", "f": "json"})
    for f in d.get("features", []):
        g = f.get("geometry") or {}
        if isinstance(g.get("x"), (int, float)): BRG[f["attributes"]["BR_BRIDGEID"]] = ([round(g["x"], 6), round(g["y"], 6)], f["attributes"])
print("bridge numbers printed", len(allb), "| in KYTC's bridge inventory", len(BRG))
O = {}; stats = collections.Counter(); why = collections.defaultdict(list); both = []
for c in Y["all"]:
    cid = c["id"]; segs = list(segments(N[cid]["text"])); lines = []; pts = []; refs = []; srcs = set(); placed = 0
    for county, projno, seg in segs:
        ckey = county.replace(" ", ""); cnum = CN[ckey]; done = False
        L = reference(county, projno, seg)
        d = re.search(r"A DISTANCE OF (\d+(?:\.\d+)?) MILES", seg)
        bridge = bool(re.search(r"BRIDGE|CULVERT|DEFICIENCIES", seg)) and (not d or float(d.group(1)) <= 0.5)
        item = ""; mine = []
        for s_ in re.findall(r"SYP NO\.?\s*(\d{1,2}-\d{3,5}(?:\.\d{2})?)", seg):
            mine = plan_lines(norm(s_), ckey)
            if mine: item = s_; break
            elif PLAN.get(norm(s_)): why["plan item filed under another county"].append((cid, s_, county))
        got = []
        if L and L["b"] is not None and L["b"] - L["a"] >= 0.005:
            paths = route(cnum, L["pre"], L["num"], L["suf"])
            if not paths: why["route not on the measured network"].append((cid, county, rname(L)))
            else:
                got = cut(paths, L["a"], L["b"]); ln = sum(miles(l) for l in got); span = L["b"] - L["a"]
                if not (got and abs(ln - span) <= max(0.08, 0.04 * span) and (L["dist"] is None or abs(L["dist"] - span) <= max(0.06, 0.02 * span))):
                    why["length does not agree"].append((cid, county, rname(L), L["a"], L["b"], round(ln, 2), L["dist"])); got = []
        if got and mine: both.append((cid, got, mine, bridge))   # the check set: both references exist
        if bridge:
            for b_ in BRID.findall(seg):
                if b_ in BRG and b_[:3] == cnum:
                    pts.append(BRG[b_][0]); refs.append("Bridge " + b_); srcs.add("bridge"); done = True; break
            if not done and mine:
                lines += mine; refs.append("Highway Plan item " + item); srcs.add("plan"); done = True
            if not done: why["bridge project with no bridge number in the inventory and no plan line"].append((cid, county))
        else:
            if got:
                lines += got; refs.append("%s County, %s, milepoint %g to %g" % (cname(county), rname(L), L["a"], L["b"])); srcs.add("mp"); done = True
            elif mine:
                lines += mine; refs.append("Highway Plan item " + item); srcs.add("plan"); done = True
            elif L and (L["b"] is None or L["b"] - L["a"] < 0.005):
                paths = route(cnum, L["pre"], L["num"], L["suf"]); q = at_mp(paths, L["a"]) if paths else None
                if q: pts.append(q); refs.append("%s County, %s, milepoint %g" % (cname(county), rname(L), L["a"])); srcs.add("mp"); done = True
        placed += 1 if done else 0
    if not segs: stats["no project printed with a county"] += 1; continue
    if not placed: stats["no project placed"] += 1; continue
    O[cid] = {"pi": N[cid]["syp"], "lines": lines, "points": pts, "u": "", "ref": refs, "src": sorted(srcs), "part": [placed, len(segs)]}
    stats["drawn"] += 1; stats["drawn in full"] += placed == len(segs)
    for s in srcs: stats["uses " + s] += 1
json.dump(O, open(OUT, "w"), separators=(",", ":"))
lit = {c["id"] for c in Y["lighting"]}
print("KY contracts", len(Y["all"]), dict(stats), "| lighting drawn", len(lit & set(O)), "of", len(lit), "| lighting not placed", sorted(lit - set(O)))
print("projects placed", sum(v["part"][0] for v in O.values()), "of", sum(v["part"][1] for v in O.values()), "in the drawn contracts")
for k, v in why.items(): print("  ", k, len(v), v[:5])
def near(pt, L):
    best = 99
    for l in L:
        for (x1, y1), (x2, y2) in zip(l, l[1:]):
            kx = math.cos(math.radians(pt[1])) * 69.17; px, py = (pt[0] - x1) * kx, (pt[1] - y1) * 69.05; bx, by = (x2 - x1) * kx, (y2 - y1) * 69.05; q = bx * bx + by * by
            t = max(0, min(1, (px * bx + py * by) / q)) if q else 0; best = min(best, math.hypot(px - t * bx, py - t * by))
    return best
# the check: where a project has both a plan line and printed milepoints, how far is the plan line from the milepoint cut?
res = sorted((max(near(l[len(l) // 2], mp) for l in plan), cid, br) for cid, mp, plan, br in both)
nb = [r for r in res if not r[2]]; wb = [r for r in res if r[2]]
print("check, projects with both a plan line and printed milepoints:", len(res), "| not bridges", len(nb), "of which the plan line lies on the milepoint cut (within 0.1 mile)", sum(1 for r in nb if r[0] <= 0.1), "| bridges", len(wb), "within 0.1 mile", sum(1 for r in wb if r[0] <= 0.1))
print("   apart:", [(round(d, 2), cid, "bridge" if br else "") for d, cid, br in res if d > 0.1])
