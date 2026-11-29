#!/usr/bin/env python3
"""Build roadways/<ST>.json for a state other than Georgia (Georgia has its own process.py, built on GDOT's layers).

  projects  : <work>/<st>_projects.json, from pull_state_projects.py (the agency's own lines and points, matched on its own numbers)
  districts : Census county boundaries (<work>/<st>_counties.geojson) dissolved by the county lists the site already
              holds for the state (<work>/territories.json, copied out of TERRITORIES / NC_DIVISIONS in template.html)
  routes    : the National Highway System in the state (<work>/<st>_nhs.geojson), grouped by posted route

Usage: python3 -I process_state.py <work folder> <ST> <out.json> <read date>"""
import collections, json, math, re, sys
from shapely.geometry import shape, MultiPolygon, Polygon, LineString, MultiLineString
from shapely.ops import unary_union, linemerge

work, ST, OUT, READ = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
st = ST.lower()


def dp(pts, tol):
    if len(pts) < 3:
        return pts[:]
    keep = [False] * len(pts); keep[0] = keep[-1] = True; stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop(); ax, ay = pts[a]; bx, by = pts[b]; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy; mx = -1; mi = -1
        for i in range(a + 1, b):
            px, py = pts[i]
            if L == 0:
                d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L)); d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > mx:
                mx = d; mi = i
        if mx > tol * tol:
            keep[mi] = True; stack.append((a, mi)); stack.append((mi, b))
    return [p for p, k in zip(pts, keep) if k]


def enc(pts):   # Google encoded polyline, precision 5, input [lon, lat]
    out = []; plat = plon = 0
    for lon, lat in pts:
        la = int(round(lat * 1e5)); lo = int(round(lon * 1e5))
        for v in (la - plat, lo - plon):
            v = ~(v << 1) if v < 0 else (v << 1)
            while v >= 0x20:
                out.append(chr((0x20 | (v & 0x1f)) + 63)); v >>= 5
            out.append(chr(v + 63))
        plat, plon = la, lo
    return "".join(out)


def length_mi(l):
    return sum(math.hypot((x2 - x1) * math.cos(math.radians((y1 + y2) / 2)) * 69.17, (y2 - y1) * 69.05) for (x1, y1), (x2, y2) in zip(l, l[1:]))


norm = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("saint", "st"))

# ---- districts: counties dissolved by the site's own county lists
T = json.load(open(work + "/territories.json"))[ST]
C = {norm(f["properties"]["BASENAME"]): shape(f["geometry"]).buffer(0) for f in json.load(open("%s/%s_counties.geojson" % (work, st)))["features"]}
D = []; used = set()
for n in sorted(T["counties"], key=int):
    geoms = []
    for name in T["counties"][n]:
        k = norm(name)
        if k not in C:
            raise SystemExit("county not found in the Census layer: %s (%s %s)" % (name, ST, n))
        used.add(k); geoms.append(C[k])
    u = unary_union(geoms).buffer(0.0004).buffer(-0.0004).simplify(0.0012)
    polys = list(u.geoms) if isinstance(u, MultiPolygon) else [u]
    big = max(p.area for p in polys)
    rings = [enc([(x, y) for x, y in p.exterior.coords]) for p in sorted(polys, key=lambda p: -p.area) if p.area > big * 0.002]   # coastal islets are left out
    D.append({"n": int(n), "name": (T.get("names") or {}).get(n, ""), "r": rings})
if used != set(C):
    raise SystemExit("counties in no district: %s" % sorted(set(C) - used))
allgeo = unary_union(list(C.values())); minx, miny, maxx, maxy = allgeo.bounds
bounds = [round(miny, 3), round(minx, 3), round(maxy, 3), round(maxx, 3)]
print(ST, "districts", [(d["n"], d["name"], len(d["r"]), sum(len(x) for x in d["r"])) for d in D], "| counties", len(C))

# ---- routes: the National Highway System, grouped by posted route
G = collections.defaultdict(list)
for f in json.load(open("%s/%s_nhs.geojson" % (work, st)))["features"]:
    p = f["properties"]; t = (p.get("SIGNT1") or "").strip(); s1 = (p.get("SIGN1") or "").strip()
    if t not in ("I", "U", "S") or not s1 or not f.get("geometry"):
        continue
    g = shape(f["geometry"])
    G[(t, s1)] += list(g.geoms) if isinstance(g, MultiLineString) else [g]
R = []
for (t, s1), parts in sorted(G.items()):
    m = linemerge(parts) if len(parts) > 1 else parts[0]
    ls = list(m.geoms) if isinstance(m, MultiLineString) else [m]
    tol = 0.0012 if t == "I" else 0.003
    L = [dp([(x, y) for x, y in l.coords], tol) for l in ls]
    L = [l for l in L if len(l) > 1 and length_mi(l) > (0.3 if t == "I" else 1.0)]
    if not L:
        continue
    num = re.sub(r"^[IUS]", "", s1)
    r = {"n": s1, "k": "I" if t == "I" else "S", "e": [enc(l) for l in L]}
    if t == "I" and re.fullmatch(r"\d+", num):
        big = max(L, key=length_mi); half = length_mi(big) / 2; run = 0; at = big[len(big) // 2]
        for a, b in zip(big, big[1:]):
            d = length_mi([a, b])
            if run + d >= half and d > 0:
                k = (half - run) / d; at = (a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])); break
            run += d
        r["l"] = "I-" + num; r["at"] = [round(at[1], 4), round(at[0], 4)]
    R.append(r)
R.sort(key=lambda r: (r["k"], r["n"]))
print(ST, "routes", len(R), "| interstates", [r["l"] for r in R if "l" in r], "| bytes", len(json.dumps(R, separators=(",", ":"))))

# ---- projects
Y = json.load(open("%s/%s_YEAR.json" % (work, ST))); lit = {c["id"] for c in Y["lighting"]}
J = json.load(open("%s/%s_projects.json" % (work, st)))
P = {}; stats = collections.Counter()
for c in (Y.get("all") or Y["lighting"]):
    j = J.get(c["id"])
    if not j:
        continue
    L = [[(p[0], p[1]) for p in l] for l in j["lines"]]
    # a straight run of more than 20 miles is a placeholder drawn across the state, not a road
    longest = lambda l: max(length_mi([a, b]) for a, b in zip(l, l[1:]))
    box = [l for l in L if longest(l) > 20]; L = [l for l in L if longest(l) <= 20]
    pts = [(p[0], p[1]) for p in j["points"] if miny - 0.2 <= p[1] <= maxy + 0.2 and minx - 0.2 <= p[0] <= maxx + 0.2]
    if not L and not pts:
        P[c["id"]] = {"pi": j["pi"], "e": [], "nl": 1}; stats["boxed"] += 1; continue
    tol = 0.00003 if c["id"] in lit else 0.00008
    S = [dp(l, tol) for l in L]
    xs = [p[0] for l in S for p in l] + [p[0] for p in pts]; ys = [p[1] for l in S for p in l] + [p[1] for p in pts]
    pad = 0 if S else 0.004
    rec = {"pi": j["pi"], "e": [enc(l) for l in S], "c": [round((min(ys) + max(ys)) / 2, 5), round((min(xs) + max(xs)) / 2, 5)],
           "b": [round(min(ys) - pad, 5), round(min(xs) - pad, 5), round(max(ys) + pad, 5), round(max(xs) + pad, 5)]}
    if S:
        rec["mi"] = round(sum(length_mi(l) for l in L), 2)
    if pts:
        rec["p"] = [[round(p[1], 5), round(p[0], 5)] for p in pts]
    if j.get("u"):
        rec["u"] = j["u"]
    for k in ("ref", "src", "part"):   # Kentucky: the printed reference each project was placed from, which kind it is, and how many of the contract's projects were placed
        if j.get(k):
            rec[k] = j[k]
    P[c["id"]] = rec
    stats["lit" if c["id"] in lit else "other"] += 1; stats["pointonly"] += 0 if S else 1; stats["pts"] += sum(len(l) for l in S)
drawn = [k for k, v in P.items() if v["e"] or v.get("p")]
print(ST, "contracts", len(Y.get("all") or Y["lighting"]), "| drawn", len(drawn), "(point only %d)" % stats["pointonly"], "| lighting drawn", stats["lit"], "of", len(lit),
      "| placeholder only", stats["boxed"], "| line points", stats["pts"])
out = {"read": READ, "bounds": bounds, "districts": D, "routes": R, "projects": P}
s = json.dumps(out, separators=(",", ":"), ensure_ascii=True); open(OUT, "w").write(s)
print(ST, "bytes", len(s), "| projects", len(json.dumps(P, separators=(",", ":"))), "| districts", len(json.dumps(D, separators=(",", ":"))))
