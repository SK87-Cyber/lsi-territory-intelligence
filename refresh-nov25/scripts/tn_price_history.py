#!/usr/bin/env python3
"""Lighting hardware lines from a TDOT Summary of Bids text dump (pdftotext -layout), for the pricing history.
Usage: python3 -I tn_hist.py <YYYYMMDD> <SummaryOfBids.txt> <ContractAwards.txt|-> <out.json>
Keeps contracts that carry a Section 714 light standard or luminaire, or a 790-70 street light, each with every bidder's unit price.
Gate: each kept contract's low bidder's item extensions re-add to its printed TOTAL CONTRACT."""
import re,sys,json,datetime
M=r'\$([\d,]+\.\d+)'
def sub_of(code,desc):
    if code.startswith('714-09'): return 'luminaire'
    if code.startswith(('714-08','714-71','714-74','714-14')): return 'pole'
    if code.startswith('790-70'): return 'assembly'
def main(key,sob,aw,out):
    t=open(sob).read(); awt=open(aw).read() if aw!='-' else ''
    d=datetime.date(int(key[:4]),int(key[4:6]),int(key[6:])); let=d.strftime('%b ')+str(d.day)+d.strftime(', %Y')
    awarded={}
    ps=list(re.finditer(r'Call (\d{3})\s+Contract (CN\w+)',awt))
    for i,m in enumerate(ps):
        b=awt[m.end(): ps[i+1].start() if i+1<len(ps) else len(awt)]
        r=re.search(r'^\s+(\S.*?)\s{3,}\$([\d,]+\.\d{2})\s+\$([\d,]+\.\d{2})\s*$',b,re.M)
        awarded[m.group(2)]='awarded' if r else ('rejected' if re.search('REJECT',b,re.I) else 'apparent')
    hs=list(re.finditer(r'^(.*?) \(Contract No\. (CN\w+) Call (\d{3})\)',t,re.M)); res=[]
    for i,m in enumerate(hs):
        b=t[m.end(): hs[i+1].start() if i+1<len(hs) else len(t)]
        if 'TOTAL CONTRACT' not in b or not re.search(r'^ *(714-0[89]|714-7[14]|790-70)',b,re.M): continue
        body,tc=b.split('UNIT PRICE',1)[1] if 'UNIT PRICE' in b else b, b.split('TOTAL CONTRACT',1)[1].split('PAGE',1)[0]
        totals=[(n.strip(),float(a.replace(',',''))) for n,a in re.findall(r'^\s*(\S.*?)\s{3,}\$([\d,]+\.\d{2})\s*$',tc,re.M)]
        if not totals: continue
        totals.sort(key=lambda x:x[1]); low=totals[0][0]
        lines=body.split('\n'); items=[]; cur=None; sums={}
        for ln in lines:
            im=re.match(r'^(\d{3}-\d{2}(?:\.\d{2})?)\s+(\S.*?)\s*$',ln)
            if im: cur={'code':im.group(1),'desc':im.group(2),'qty':None,'unit':None,'prices':{}}; items.append(cur); continue
            if cur is None: continue
            qm=re.match(r'^\s+([\d,]+\.\d{3})\s+(\S.*?)\s*$',ln)
            if qm and cur['qty'] is None: cur['qty']=float(qm.group(1).replace(',','')); cur['unit']=qm.group(2); continue
            bm=re.match(r'^\s+(\S.*?)\s{2,}'+M+r'\s+'+M+r'\s*$',ln)
            if bm: cur['prices'][bm.group(1).strip()]=float(bm.group(2).replace(',','')); sums[bm.group(1).strip()]=sums.get(bm.group(1).strip(),0)+float(bm.group(3).replace(',','')); continue
            if ln.strip() and cur['qty'] is None and not re.search(M,ln) and 'PAGE' not in ln and not ln.startswith('SUB-TOTAL'): cur['desc']+=' '+ln.strip()
        ok=abs(sums.get(low,0)-totals[0][1])<0.01
        cty=re.sub(r'\s+',' ',m.group(1)); cty=re.sub(r'^COUNT(Y|IES) | COUNT(Y|IES)$','',cty); cty=', '.join(w.strip().title() for w in re.sub(r',? AND ',', ',cty).split(',') if w.strip())
        keep=[]
        for it in items:
            s=sub_of(it['code'],it['desc'])
            if s and it['prices'] and it['qty']: keep.append({'code':it['code'],'desc':re.sub(r'\s+',' ',it['desc']),'qty':it['qty'],'unit':it['unit'],'prices':it['prices'],'sub':s})
        if keep: res.append({'id':m.group(2),'call':m.group(3),'county':cty,'let':let,'low':low,'lowAmt':totals[0][1],'award':awarded.get(m.group(2),'apparent' if not awt else 'apparent'),'reconciled':ok,'bidders':len(totals),'items':keep})
        print(key,m.group(2),cty[:24],low[:30],totals[0][1],'recon',ok,'award',res[-1]['award'] if keep else '-',len(keep),'hardware lines')
    json.dump(res,open(out,'w'),indent=1)
main(*sys.argv[1:5])
