#!/usr/bin/env python3
"""Georgia roadway map data: GDOT project lines per contract, district boundaries, state-route network.
Reads the GeoJSON pulled from GDOT's public map services and writes a compact ROADWAYS record (encoded polylines)."""
import json, re, sys, math, collections
IN = sys.argv[1]; OUT = sys.argv[2]
def dp(pts, tol):
    if len(pts) < 3: return pts[:]
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); ax, ay = pts[a]; bx, by = pts[b]; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy; mx = -1; mi = -1
        for i in range(a + 1, b):
            px, py = pts[i]
            if L == 0: d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = ((px - ax) * dx + (py - ay) * dy) / L; t = max(0, min(1, t)); d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > mx: mx = d; mi = i
        if mx > tol * tol: keep[mi] = True; st.append((a, mi)); st.append((mi, b))
    return [p for p, k in zip(pts, keep) if k]
def enc(pts):  # Google encoded polyline, precision 5, input [lon, lat]
    out = []; plat = plon = 0
    for lon, lat in pts:
        la = int(round(lat * 1e5)); lo = int(round(lon * 1e5))
        for v in (la - plat, lo - plon):
            v = ~(v << 1) if v < 0 else (v << 1)
            while v >= 0x20: out.append(chr((0x20 | (v & 0x1f)) + 63)); v >>= 5
            out.append(chr(v + 63))
        plat, plon = la, lo
    return ''.join(out)
def lines(g):
    if g is None: return []
    c = g['coordinates']; L = c if g['type'] == 'MultiLineString' else [c]
    return [[(p[0], p[1]) for p in l] for l in L if len(l) > 1]
def length_mi(l):
    s = 0
    for (x1, y1), (x2, y2) in zip(l, l[1:]):
        s += math.hypot((x2 - x1) * math.cos(math.radians((y1 + y2) / 2)) * 69.17, (y2 - y1) * 69.05)
    return s
Y = json.load(open(IN + '/GA_YEAR.json')); lit = {c['id'] for c in Y['lighting']}
feats = json.load(open(IN + '/ga_projects_raw.geojson'))['features'] + json.load(open(IN + '/ga_projects_old.geojson'))['features']
byPI = collections.defaultdict(list)
for f in feats: byPI[f['properties']['PROJECT_ID']].append(f)
def pis(tip): return [p for p in re.split(r'[,\s/&;]+', str(tip)) if re.fullmatch(r'[A-Z]?[0-9A-Z]{6,7}-?', p)]
P = {}; miss = []; stats = collections.Counter()
for c in Y['all']:
    ps = pis(c.get('tip', '')); L = []; routes = []; src = set(); seen = set()
    for p in ps:
        for f in byPI.get(p, []):
            for l in lines(f['geometry']):
                key = (round(l[0][0], 4), round(l[0][1], 4), round(l[-1][0], 4), round(l[-1][1], 4), len(l))
                if key in seen: continue
                seen.add(key); L.append(l)
            r = (f['properties'].get('ROUTE_NUMS') or '').strip()
            if r and r not in routes: routes.append(r)
            if f['properties'].get('GEOMETRY_SOURCE'): src.add(f['properties']['GEOMETRY_SOURCE'])
    if not L: miss.append((c['id'], c.get('tip'))); continue
    # GDOT draws a project at "various locations" as a box around the state; a straight run of more than 20 miles is that box, not a road
    def longest(l): return max(length_mi([a, b]) for a, b in zip(l, l[1:]))
    box = [l for l in L if longest(l) > 20]; L = [l for l in L if longest(l) <= 20]
    if not L:
        P[c['id']] = {'pi': ps, 'e': [], 'nl': 1}; stats['boxed'] += 1; continue
    if box: stats['boxpart'] += 1
    tol = 0.00003 if c['id'] in lit else 0.00008
    S = [dp(l, tol) for l in L]; mi = sum(length_mi(l) for l in L)
    xs = [p[0] for l in S for p in l]; ys = [p[1] for l in S for p in l]
    P[c['id']] = {'pi': ps, 'e': [enc(l) for l in S], 'mi': round(mi, 2), 'c': [round((min(ys) + max(ys)) / 2, 5), round((min(xs) + max(xs)) / 2, 5)], 'b': [round(min(ys), 5), round(min(xs), 5), round(max(ys), 5), round(max(xs), 5)]}
    if routes: P[c['id']]['rt'] = '; '.join(routes)[:120]
    stats['pts'] += sum(len(l) for l in S); stats['raw'] += sum(len(l) for l in L); stats['lit' if c['id'] in lit else 'other'] += 1
print('statewide box only (not drawn)', stats['boxed'], '| box dropped beside real lines', stats['boxpart'])
print('contracts with a line', sum(1 for v in P.values() if v['e']), 'of', len(Y['all']), '| lighting', stats['lit'], 'of', len(lit), '| missing', miss)
print('points raw', stats['raw'], 'kept', stats['pts'])
# districts
D = []
for f in json.load(open(IN + '/ga_districts.geojson'))['features']:
    g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    rings = [enc([(p[0], p[1]) for p in r]) for poly in polys for r in poly if len(r) > 3]
    D.append({'n': f['properties']['GDOT_DISTRICT'], 'name': f['properties']['DISTRICT_NAME'].split('-')[-1].strip(), 'r': rings})
D.sort(key=lambda d: d['n']); print('districts', [(d['n'], d['name'], len(d['r']), sum(len(x) for x in d['r'])) for d in D])
# state routes
INTER = {401: 'I-75', 402: 'I-20', 403: 'I-85', 404: 'I-16', 405: 'I-95', 406: 'I-59', 407: 'I-285', 408: 'I-475', 415: 'I-520', 417: 'I-575'}   # each pairing is written out in the record's own project descriptions
R = []
for f in json.load(open(IN + '/ga_routes.geojson'))['features']:
    code = f['properties']['ROUTE_CODE']; n = int(code[:6]); suf = code[6:]
    cls = 'I' if 401 <= n <= 422 else 'S'
    L = [dp(l, 0.0012 if cls == 'I' else 0.0025) for l in lines(f['geometry'])]
    L = [l for l in L if len(l) > 1]
    if not L: continue
    r = {'n': n, 'k': cls, 'e': [enc(l) for l in L]}
    if suf != '00': r['s'] = suf
    if n in INTER and suf == '00':
        r['l'] = INTER[n]; big = max(L, key=len); r['at'] = [round(big[len(big) // 2][1], 4), round(big[len(big) // 2][0], 4)]
    R.append(r)
R.sort(key=lambda r: (r['k'], r['n'])); print('routes', len(R), 'interstate class', sum(1 for r in R if r['k'] == 'I'), 'labelled', [r['l'] for r in R if 'l' in r])
allx = [x for d in json.load(open(IN + '/ga_districts.geojson'))['features'] for poly in (d['geometry']['coordinates'] if d['geometry']['type'] == 'MultiPolygon' else [d['geometry']['coordinates']]) for r in poly for x in r]
bounds = [round(min(p[1] for p in allx), 3), round(min(p[0] for p in allx), 3), round(max(p[1] for p in allx), 3), round(max(p[0] for p in allx), 3)]
out = {'read': '2026-11-29', 'bounds': bounds, 'districts': D, 'routes': R, 'projects': P}
s = json.dumps(out, separators=(',', ':'), ensure_ascii=True); open(OUT, 'w').write(s)
print('bounds', bounds, '| bytes', len(s), '| projects', len(json.dumps(P, separators=(',', ':'))), 'routes', len(json.dumps(R, separators=(',', ':'))), 'districts', len(json.dumps(D, separators=(',', ':'))))
