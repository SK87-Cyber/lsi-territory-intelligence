#!/usr/bin/env python3
"""Georgia price history for the Pricing tab: Section 680 hardware lines (standards, bracket arms, luminaires) from parsed
GDOT Tabulations of Bids (gdot_tab_parse.py). Usage: python3 -I ga_price_history.py <out.json> <iso>=<T.json>[,<S.json>] ...
These contracts are read for prices only; awards are not checked and nothing here enters a published total."""
import json,sys,datetime
out=[]
def sub(code):
    if code.startswith('680-4') or code.startswith('680-5'): return 'pole'
    if code.startswith('680-6'): return 'luminaire'
for a in sys.argv[2:]:
    iso,fs=a.split('='); d=datetime.date.fromisoformat(iso); LET=d.strftime('%b ')+str(d.day)+d.strftime(', %Y')
    for f in fs.split(','):
        for c in json.load(open(f)):
            assert c['reconciled'],c['cid']
            its=[dict(code=i['code'],desc=i['desc'],qty=i['qty'],unit=i['unit'],prices={n:p['unit']/100 for n,p in i['prices'].items()},sub=sub(i['code'])) for i in c['items'] if sub(i['code'])]
            if not its: continue
            rk=c['ranking']; out.append(dict(id=c['cid'],county=', '.join(w.strip() for w in c['county_raw'].split(',')),let=LET,low=rk[0]['name'],lowAmt=rk[0]['total']/100,award='bid',bidders=len(rk),items=its))
json.dump(out,open(sys.argv[1],'w'),indent=1)
for r in out: print(r['let'],r['id'],r['county'],r['low'],r['lowAmt'],r['bidders'],[(i['code'],i['desc'][:34],i['qty'],i['unit'],i['prices'].get(r['low'])) for i in r['items']])
