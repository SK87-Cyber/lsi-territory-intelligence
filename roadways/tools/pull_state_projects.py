#!/usr/bin/env python3
"""Each agency's own map geometry for the contracts in the record, joined on the number the agency itself prints.

  TN  TDOT Projects Public Viewer            join: contract number (CNxxxxxx)
  NC  NCDOT STIP map (lines and points)       join: STIP number (e.g. I-2513AC)
  SC  SCDOT programmed projects (three layers) join: project ID (P0xxxxx)
  AR  ARDOT STIP 2025-2028 map                join: job number
  AL  ALDOT GeoGIS projects (lines and points) join: project number (e.g. NH-0012(585))

Usage: python3 -I pull_state_projects.py <work folder> <ST>
Reads <work>/<ST>_YEAR.json (the state's year record, copied out of template.html) and writes <work>/<st>_projects.json:
  { contract id: { "pi": [agency ids matched], "lines": [[[lon, lat], ...], ...], "points": [[lon, lat], ...], "u": project page or "" } }
A contract with no match is left out. Nothing is located by name or description: a number matches or the contract is not drawn."""
import collections, html, json, re, sys, time, urllib.parse, urllib.request


def post(url, params, tries=4):
    data = urllib.parse.urlencode(params).encode()
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "Mozilla/5.0"})
            return json.load(urllib.request.urlopen(req, timeout=180))
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3)


def geo(g):
    """GeoJSON or Esri geometry -> (lines, points)."""
    if not g:
        return [], []
    if "paths" in g:
        return [[(p[0], p[1]) for p in l] for l in g["paths"] if len(l) > 1], []
    if "x" in g:
        return ([], [(g["x"], g["y"])]) if isinstance(g["x"], (int, float)) else ([], [])
    t, c = g.get("type"), g.get("coordinates")
    if t == "LineString":
        return ([[(p[0], p[1]) for p in c]] if len(c) > 1 else []), []
    if t == "MultiLineString":
        return [[(p[0], p[1]) for p in l] for l in c if len(l) > 1], []
    if t == "Point":
        return [], [(c[0], c[1])]
    if t == "MultiPoint":
        return [], [(p[0], p[1]) for p in c]
    return [], []


def query_in(layer, field, values, out, chunk=50, fmt="geojson"):
    feats, V = [], sorted(set(values))
    for i in range(0, len(V), chunk):
        w = "%s IN (%s)" % (field, ",".join("'%s'" % v.replace("'", "''") for v in V[i:i + chunk]))
        p = {"where": w, "outFields": out, "outSR": 4326, "returnGeometry": "true", "f": fmt}
        if fmt == "geojson":
            p["geometryPrecision"] = 5
        d = post(layer + "/query", p)
        if "features" not in d:
            raise RuntimeError(str(d)[:300])
        for f in d["features"]:
            feats.append((f.get("properties") or f.get("attributes"), f.get("geometry")))
        if d.get("exceededTransferLimit") or (d.get("properties") or {}).get("exceededTransferLimit"):
            print("  WARNING: transfer limit reached at chunk", i)
    return feats


class Out(dict):
    def add(self, cid, pid, g, u=""):
        L, P = geo(g)
        if not L and not P:
            return
        r = self.setdefault(cid, {"pi": [], "lines": [], "points": [], "u": ""})
        if pid not in r["pi"]:
            r["pi"].append(pid)
        seen = {(round(l[0][0], 4), round(l[0][1], 4), round(l[-1][0], 4), round(l[-1][1], 4), len(l)) for l in r["lines"]}
        for l in L:
            k = (round(l[0][0], 4), round(l[0][1], 4), round(l[-1][0], 4), round(l[-1][1], 4), len(l))
            if k not in seen:
                seen.add(k); r["lines"].append([[round(x, 5), round(y, 5)] for x, y in l])
        for p in P:
            q = [round(p[0], 5), round(p[1], 5)]
            if q not in r["points"]:
                r["points"].append(q)
        if u and not r["u"]:
            r["u"] = u


def rows(Y):
    return Y.get("all") or Y["lighting"]


def TN(Y):
    L = "https://spatial.tdot.tn.gov/arcgis/rest/services/Roadway_Projects/Projects_Public_Viewer/FeatureServer/0"
    O = Out()
    for a, g in query_in(L, "CONTRACT_ID", [c["id"] for c in rows(Y)], "CONTRACT_ID,PIN,PROJECT_WEB_LINK", 60):
        O.add(a["CONTRACT_ID"], str(a.get("PIN") or "").strip(), g, (a.get("PROJECT_WEB_LINK") or "").strip())
    return O


def NC(Y):
    B = "https://gis11.services.ncdot.gov/arcgis/rest/services/NCDOT_STIP/MapServer/"
    want = collections.defaultdict(list)
    for c in rows(Y):
        for t in re.split(r"\s*[,;/&]\s*", str(c.get("tip") or "")):
            if re.fullmatch(r"[A-Z]{1,3}-\d{3,5}[A-Z]{0,3}", t):
                want[t].append(c["id"])
    O = Out()
    for lyr in (1, 0):
        for a, g in query_in(B + str(lyr), "TIP", list(want), "TIP", 40):
            for cid in want.get(a["TIP"], []):
                O.add(cid, a["TIP"], g)
    return O


def SC(Y):
    want = collections.defaultdict(list)
    for c in rows(Y):
        for t in re.findall(r"P\d{6}", str(c.get("tip") or "")):
            want[t].append(c["id"])
    O = Out()
    for name in ("LinearProgrammedProjects1", "AllProgrammedProjects", "Point_Programmed_Projects"):
        L = "https://services1.arcgis.com/VaY7cY9pvUYUP1Lf/arcgis/rest/services/%s/FeatureServer/0" % name
        for a, g in query_in(L, "ProjectID", list(want), "ProjectID,URL" if name != "Point_Programmed_Projects" else "*", 80):
            u = str(a.get("URL") or "").strip()
            for cid in want.get(a["ProjectID"], []):
                O.add(cid, a["ProjectID"], g, u if u.startswith("https://") else "")
    return O


def AR(Y):
    B = "https://gis.ardot.gov/hosting/rest/services/Hosted/STIP_2025_2028_WFL1/FeatureServer/"
    ids = {c["id"] for c in rows(Y)}
    O = Out()
    for lyr in (2, 1):
        off = 0
        while True:
            d = post(B + str(lyr) + "/query", {"where": "1=1", "outFields": "objectid,popupinfo", "outSR": 4326, "geometryPrecision": 5,
                                                "resultOffset": off, "resultRecordCount": 500, "f": "geojson"})
            for f in d["features"]:
                t = re.sub(r"<[^>]+>", "|", html.unescape(f["properties"].get("popupinfo") or ""))
                m = re.search(r"\|Job_No\|[\s|]*([^|]+?)\s*\|", re.sub(r"\|[\s|]*", "|", t))
                if m and m.group(1).strip() in ids:
                    O.add(m.group(1).strip(), m.group(1).strip(), f.get("geometry"))
            if len(d["features"]) < 500:
                break
            off += 500
    return O


def AL(Y):
    B = "https://aldotgis.dot.state.al.us/pubgis1/rest/services/GeoGIS_Services/GeoGISProjects/MapServer/"
    want = collections.defaultdict(list)
    for c in rows(Y):
        for t in re.split(r"\s*[,;/&]\s*|\s+AND\s+", str(c.get("tip") or "")):
            if t.strip():
                want[t.strip()].append(c["id"])
    O = Out()
    for lyr in (1, 0):
        for a, g in query_in(B + str(lyr), "PROJECT_CODE", list(want), "PROJECT_CODE,LOC_ERROR", 40, fmt="json"):
            if str(a.get("LOC_ERROR") or "").strip().upper() not in ("", "NO ERROR"):
                continue   # ALDOT flags the lines it could not place; those are not drawn
            for cid in want.get(a["PROJECT_CODE"], []):
                O.add(cid, a["PROJECT_CODE"], g)
    return O


if __name__ == "__main__":
    work, st = sys.argv[1], sys.argv[2]
    Y = json.load(open("%s/%s_YEAR.json" % (work, st)))
    O = {"TN": TN, "NC": NC, "SC": SC, "AR": AR, "AL": AL}[st](Y)
    json.dump(O, open("%s/%s_projects.json" % (work, st.lower()), "w"), separators=(",", ":"))
    lit = {c["id"] for c in Y["lighting"]}
    print(st, "contracts", len(rows(Y)), "| with the agency's geometry", len(O), "(lines %d, point only %d)" % (sum(1 for v in O.values() if v["lines"]), sum(1 for v in O.values() if not v["lines"])),
          "| lighting", len(lit), "drawn", len(lit & set(O)), "| lighting not on the agency map", sorted(lit - set(O)))
