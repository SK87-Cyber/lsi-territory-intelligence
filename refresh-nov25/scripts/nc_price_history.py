#!/usr/bin/env python3
"""Lighting hardware lines from NCDOT central-letting 'XLS Bid Tabs' workbooks, for the pricing history.
Usage: python3 -I nc_hist.py <out.json> <file.xls>...   The low bidder is the bidder whose item extensions sum lowest."""
import re,sys,json,datetime,xlrd,collections
def kind(code,d):
    if not code[:2] in('50','51','52'): return None
    if re.search(r'REMOV|RELOCAT|FOUNDAT|PORTABLE|TEMPORARY|REINSTALL|STORAGE|CIRCUIT|CONDUIT|CONTROL|JUNCTION|FEEDER|DUCT|ARM\b',d): return None
    if re.search(r'LUMINAIRE|LUMINAR|\bLUM\b',d): return 'assembly' if re.search(r'LITE STD|LIGHT STD|LIGHT STANDARD',d) else 'luminaire'
    if re.search(r'STANDARD|LIGHT POST|LIGHT POLE',d): return 'pole'
out=[]
for f in sys.argv[2:]:
    try: sh=xlrd.open_workbook(f).sheets()[0]
    except Exception as e: print('cannot open',f,e); continue
    C=collections.OrderedDict()
    for r in range(sh.nrows):
        v=sh.row_values(r)
        if not str(v[5]).startswith(('C','D')) or v[16] in('',None): continue
        c=C.setdefault(v[5],{'date':v[2],'county':str(v[9]).title(),'tot':collections.defaultdict(float),'items':{}})
        line=str(v[16]); it=c['items'].setdefault(line,{'code':str(v[14]),'desc':re.sub(r'\s+',' ',(str(v[19])+' '+str(v[20])).replace('*','')).strip(),'qty':v[21],'unit':str(v[22]),'prices':{}})
        for k in (24,29,34):
            if k+3<len(v) and v[k] and v[k+2] not in('',None):
                try: up=float(v[k+2]); ex=float(v[k+3])
                except: continue
                if v[k] not in it['prices']: it['prices'][v[k]]=up; c['tot'][v[k]]+=ex
    for cid,c in C.items():
        if not c['tot']: continue
        low=min(c['tot'],key=c['tot'].get)
        keep=[dict(it,sub=kind(it['code'],it['desc'].upper())) for it in c['items'].values() if kind(it['code'],it['desc'].upper()) and it['unit'].upper()=='EA' and it['prices'] and isinstance(it['qty'],float) and it['qty']>0]
        if not keep: continue
        m,d,y=[int(x) for x in str(c['date']).split('/')]; dt=datetime.date(y,m,d)
        print(dt,cid,c['county'][:18],low[:32],round(c['tot'][low],2),len(c['tot']),'bidders',len(keep),'lines')
        out.append({'id':cid,'county':c['county'],'let':dt.strftime('%b ')+str(dt.day)+dt.strftime(', %Y'),'low':low,'lowAmt':round(c['tot'][low],2),'award':'bid','bidders':len(c['tot']),'items':keep})
json.dump(out,open(sys.argv[1],'w'),indent=1)
