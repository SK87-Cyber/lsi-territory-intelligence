#!/usr/bin/env python3
"""Lighting hardware lines from ARDOT Bid Tabulation Summary text dumps (pdftotext -layout), for the pricing history.
Usage: python3 -I ar_hist.py <out.json> <tab.txt>...   Gate: the low bidder's items re-add to its printed base bid (whole dollars)."""
import re,sys,json,datetime
def kind(d):
    d=d.upper()
    if re.search(r'REMOV|RELOCAT|FOUNDATION|PLATFORM|CONDUCTOR|CONDUIT|SERVICE|CONTROL|WIRING',d): return None
    if re.search(r'ILLUMINATION ASSEMBLY|ILLUMINATION POLE',d): return 'assembly'
    if re.search(r'LUMINAIRE|LED FIXTURE',d): return 'luminaire'
out=[]
for f in sys.argv[2:]:
    t=open(f).read().replace('\u2010','-').replace('\u2011','-'); jobs={}
    parts=re.split(r'(?=Call Order:\s*\d+\s+Contract ID:)',t)
    for p in parts[1:]:
        cid=re.search(r'Contract ID:\s*(\S+)',p).group(1); jobs.setdefault(cid,[]).append(p)
    for cid,ps in jobs.items():
        b='\n'.join(ps); h=ps[0]
        ld=re.search(r'Letting Date:\s*(\d+)/(\d+)/(\d{4})',h); d=datetime.date(int(ld.group(3)),int(ld.group(1)),int(ld.group(2)))
        cty=re.search(r'Counties:\s*(.*)',h).group(1).strip().title()
        rk=re.findall(r'^\s+(\d+)\s+(\S+)\s+(\S.*?)\s{2,}\$([\d,]+)(?:\s+\d+\s+\$[\d,]+)?\s+[\d.]+%\s*$',b,re.M)
        seen={}; 
        for r,v,n,a in rk: seen.setdefault(v,(int(r),n.strip(),float(a.replace(',',''))))
        if not seen: continue
        lowv=min(seen,key=lambda v:seen[v][0]); items={}; cur=None; sums={}
        for ln in b.split('\n'):
            im=re.match(r'^(\d{4}) - (\w+) - \S+ - (.*) - ([\d,]+\.\d{3}) (\S+)\s*$',ln)
            if im: cur=items.setdefault(im.group(1),{'code':im.group(2),'desc':im.group(3),'qty':float(im.group(4).replace(',','')),'unit':im.group(5),'prices':{}}); continue
            bm=re.match(r'^\s+(\S+)\s+(\S.*?)\s{2,}([\d,]+\.\d{2})\s+([\d,]+\.\d{2})\s*$',ln)
            if bm and cur is not None and bm.group(1) in seen:
                if seen[bm.group(1)][1] not in cur['prices']:
                    cur['prices'][seen[bm.group(1)][1]]=float(bm.group(3).replace(',','')); sums[bm.group(1)]=sums.get(bm.group(1),0)+float(bm.group(4).replace(',',''))
        keep=[dict(it,sub=kind(it['desc'])) for it in items.values() if it['code'].startswith('714') and kind(it['desc']) and it['unit'].upper() in('EACH','EA') and it['prices']]
        if not keep: continue
        ok=abs(sums.get(lowv,0)-seen[lowv][2])<=1.0
        print(d,cid,cty[:20],seen[lowv][1][:30],seen[lowv][2],'items sum',round(sums.get(lowv,0),2),'OK' if ok else 'NOT RECONCILED',len(keep),'lines')
        out.append({'id':cid,'county':cty,'let':d.strftime('%b ')+str(d.day)+d.strftime(', %Y'),'low':seen[lowv][1],'lowAmt':seen[lowv][2],'award':'bid','reconciled':ok,'bidders':len(seen),'items':keep})
json.dump(out,open(sys.argv[1],'w'),indent=1)
