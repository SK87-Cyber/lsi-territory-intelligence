"""Pull GDOT's map line for every project number in Georgia's contract record.
Usage (from an empty work folder): python3 -I pull_projects.py <path to template.html>
Writes GA_YEAR.json and ga_projects_raw.geojson into the current folder."""
import json,re,urllib.request,urllib.parse,sys
T=sys.argv[1]
t=open(T,encoding='utf-8').read()
k=t.index('const GA_YEAR'); k=t.index('{',k); Y,_=json.JSONDecoder().raw_decode(t[k:])
json.dump(Y,open('GA_YEAR.json','w'))
allc=Y['all']; lit={c['id']:c for c in Y['lighting']}
pis=set()
def split(tip): return [p for p in re.split(r'[,\s/&;]+',str(tip)) if re.fullmatch(r'[A-Z]?[0-9A-Z]{6,7}',p)]
bad=[]
for c in allc:
    ps=split(c.get('tip',''))
    if not ps: bad.append((c['id'],c.get('tip')))
    pis.update(ps)
print('contracts',len(allc),'lighting',len(lit),'distinct PIs',len(pis),'no PI',bad[:8])
print('lighting tips',[lit[i].get('tip') for i in list(lit)[:50]])
B='https://enterprisegis.dot.ga.gov/hosting/rest/services/GDOT_Public_Outreach/Project_Hub/MapServer/0/query'
feats=[]; P=sorted(pis)
for i in range(0,len(P),60):
    w="PROJECT_ID IN (%s)"%','.join("'%s'"%p for p in P[i:i+60])
    data=urllib.parse.urlencode({'where':w,'outFields':'PROJECT_ID,STATUS,COUNTIES,ROUTE_NUMS,PROJECT_NAME,PRIMARY_WORK_TYPE,PROJECT_DESCR,GDOT_DISTRICTS,CITIES,GEOMETRY_SOURCE','outSR':4326,'geometryPrecision':5,'f':'geojson'}).encode()
    req=urllib.request.Request(B,data=data,headers={'User-Agent':'Mozilla/5.0'})
    d=json.load(urllib.request.urlopen(req,timeout=90))
    if 'features' not in d: print('ERR',str(d)[:300]); sys.exit(1)
    feats+=d['features']; print(i,len(d['features']),d.get('exceededTransferLimit'))
json.dump({'type':'FeatureCollection','features':feats},open('ga_projects_raw.geojson','w'))
got={f['properties']['PROJECT_ID'] for f in feats}
print('features',len(feats),'distinct',len(got),'missing',sorted(pis-got)[:30],len(pis-got))
