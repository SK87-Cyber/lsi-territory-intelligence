"""Pull the three older-format project numbers, GDOT's district boundaries and its state route network.
Usage (from the same work folder): python3 -I pull_layers.py
Writes ga_projects_old.geojson, ga_districts.geojson and ga_routes.geojson."""
import json,urllib.request,urllib.parse,sys
def q(base,params):
    data=urllib.parse.urlencode(params).encode()
    req=urllib.request.Request(base,data=data,headers={'User-Agent':'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(req,timeout=120))
# 1. the three old-format project numbers
B='https://enterprisegis.dot.ga.gov/hosting/rest/services/GDOT_Public_Outreach/Project_Hub/MapServer/0/query'
d=q(B,{'where':"PROJECT_ID LIKE '422390%' OR PROJECT_ID LIKE '311400%' OR PROJECT_ID LIKE '322460%'",'outFields':'PROJECT_ID,STATUS,COUNTIES,ROUTE_NUMS,PROJECT_NAME,PRIMARY_WORK_TYPE,PROJECT_DESCR,GDOT_DISTRICTS,CITIES,GEOMETRY_SOURCE','outSR':4326,'geometryPrecision':5,'f':'geojson'})
print('old ids',[(f['properties']['PROJECT_ID'],f['properties']['COUNTIES'],f['properties']['PROJECT_DESCR'][:60]) for f in d['features']])
json.dump(d,open('ga_projects_old.geojson','w'))
# 2. districts
D='https://enterprisegis.dot.ga.gov/hosting/rest/services/GDOT_Boundaries/MapServer/3/query'
d=q(D,{'where':'1=1','outFields':'GDOT_DISTRICT,DISTRICT_NAME,DISTRICT_URL,STATUS,EFFECTIVE_DATE','outSR':4326,'geometryPrecision':4,'maxAllowableOffset':0.002,'f':'geojson'})
print('districts',[(f['properties']['GDOT_DISTRICT'],f['properties']['DISTRICT_NAME'],f['properties'].get('STATUS'),f['properties'].get('EFFECTIVE_DATE'),f['geometry']['type'],sum(len(r) for p in (f['geometry']['coordinates'] if f['geometry']['type']=='MultiPolygon' else [f['geometry']['coordinates']]) for r in p)) for f in d['features']])
json.dump(d,open('ga_districts.geojson','w'))
# 3. state routes, mainline, one direction
R='https://rnhp.dot.ga.gov/hosting/rest/services/GDOT_STATE_ROUTE_NETWORK/MapServer/0/query'
feats=[]; off=0
while True:
    d=q(R,{'where':"FUNCTION_TYPE='1' AND DIRECTION='INC'",'outFields':'ROUTE_CODE,SYSTEM_CODE,FUNCTION_TYPE','outSR':4326,'geometryPrecision':4,'maxAllowableOffset':0.0015,'resultOffset':off,'resultRecordCount':200,'orderByFields':'OBJECTID','f':'geojson'})
    if 'features' not in d: print('ERR',str(d)[:300]); break
    feats+=d['features']; print('routes page',off,len(d['features']))
    if len(d['features'])<200: break
    off+=200
json.dump({'type':'FeatureCollection','features':feats},open('ga_routes.geojson','w'))
print('routes',len(feats),sorted({f['properties']['ROUTE_CODE'] for f in feats})[:12])
