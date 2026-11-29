#!/usr/bin/env python3
"""Shared layers for a state's Roadways map, from two federal public services.

  counties : U.S. Census Bureau TIGERweb, current county boundaries (generalised on request)
  routes   : USDOT Bureau of Transportation Statistics, National Highway System (NTAD)

Usage: python3 -I pull_common.py <work folder> <ST> [<ST> ...]
Writes <work>/<st>_counties.geojson and <work>/<st>_nhs.geojson."""
import json, sys, time, urllib.parse, urllib.request

FIPS = {"AL": "01", "AR": "05", "GA": "13", "KY": "21", "MS": "28", "NC": "37", "SC": "45", "TN": "47"}
COUNTIES = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1/query"
NHS = "https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/NTAD_National_Highway_System/FeatureServer/0/query"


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


def paged(url, params, size):
    feats, off = [], 0
    while True:
        p = dict(params, resultOffset=off, resultRecordCount=size)
        for k in range(5):   # the hosted services now and then answer a good request with an error; ask again
            d = post(url, p)
            if "features" in d:
                break
            time.sleep(4)
        else:
            raise RuntimeError(str(d)[:300])
        feats += d["features"]
        if len(d["features"]) < size:
            return feats
        off += size


if __name__ == "__main__":
    work = sys.argv[1]
    for st in sys.argv[2:]:
        f = FIPS[st]
        c = paged(COUNTIES, {"where": "STATE='%s'" % f, "outFields": "GEOID,BASENAME,NAME", "outSR": 4326, "geometryPrecision": 5,
                             "maxAllowableOffset": 0.0008, "orderByFields": "GEOID", "f": "geojson"}, 200)
        json.dump({"type": "FeatureCollection", "features": c}, open("%s/%s_counties.geojson" % (work, st.lower()), "w"))
        r = paged(NHS, {"where": "STFIPS=%d" % int(f), "outFields": "SIGN1,SIGNT1,SIGNN1,LNAME,FCLASS,NHS", "outSR": 4326, "geometryPrecision": 4,
                        "maxAllowableOffset": 0.0012, "orderByFields": "OBJECTID", "f": "geojson"}, 1000)
        json.dump({"type": "FeatureCollection", "features": r}, open("%s/%s_nhs.geojson" % (work, st.lower()), "w"))
        print(st, "counties", len(c), "| NHS segments", len(r))
