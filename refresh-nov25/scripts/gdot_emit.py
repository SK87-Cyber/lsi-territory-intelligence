#!/usr/bin/env python3
"""GDOT letting delta from parsed Tabulation of Bids (gdot_tab_parse.py) and Award Announcement text dumps.
Usage: python3 -I gdot_emit.py <iso> <tc> <ac> <out.json> --tabs T.json[,S1.json] --tabtxt T.txt[,S1.txt] --awards A.txt[,S1.txt]
Lighting rule (as in GA_YEAR): a Section 680 item (4xxx standards and 5xxx bracket arms = pole, 6xxx = luminaire, 7xxx = work);
Section 682 wire, conduit and boxes count as infrastructure beside a 680 item, and go to shared[] when a contract has none."""
import json,re,sys,datetime
iso,tc,ac,outp=sys.argv[1:5]; A=dict(zip(sys.argv[5::2],sys.argv[6::2]))
d=datetime.date.fromisoformat(iso); LET=d.strftime('%b ')+str(d.day)+d.strftime(', %Y')
def sub(code):
    if code.startswith('680-4') or code.startswith('680-5'): return 'pole'
    if code.startswith('680-6'): return 'luminaire'
    if code.startswith('680-'): return 'work'
    if code.startswith('682-'): return 'infrastructure'
C={}
for f in A['--tabs'].split(','):
    for c in json.load(open(f)): assert c['reconciled'],c['cid']; C[c['cid']]=c
raw='\n'.join(open(f).read() for f in A['--tabtxt'].split(','))
dist={}
for m in re.finditer(r'Contract ID:\s*(\S+)\s+Counties:.*\n\s*Letting Date:.*?District\(s\):\s*(District (\d+) - [^,\n]+(?:,\s*Area Office \d+ -\s*[^,\n]*)?)',raw): dist.setdefault(m.group(1),(int(m.group(3)),re.sub(r'\s+',' ',m.group(2)).strip().rstrip(',')))
meta={}
for m in re.finditer(r'Contract ID:\s*(\S+)\s+Counties:[\s\S]*?Project\(s\):\s*(.*?)\s*\n[\s\S]*?Contract Description:\s+([\s\S]*?)\n\s*Line No / Item ID',raw):
    meta.setdefault(m.group(1),(m.group(2).strip(),re.sub(r'\s+',' ',m.group(3)).strip()))
for cid,c in C.items():
    if cid in meta: c['tip'],c['desc']=meta[cid]
aw={}
for f in A['--awards'].split(','):
    t=open(f).read(); dm=re.search(r'AWARD IS MADE ON (\w+ \d+, \d{4})',t); adate=dm.group(1) if dm else None
    t=re.sub(r'\n\s+DEPARTMENT OF TRANSPORTATION\n\s+STATE OF GEORGIA\s+Page \d+\n\s+AWARD ANNOUNCEMENT\n','\n',t)
    parts=re.split(r'(?m)^(\d{3})\s*$',t)
    for i in range(1,len(parts),2):
        b=parts[i+1]; cm=re.search(r'(B\d[A-Z]{3}\d+-\d)',b)
        if not cm: continue
        lm=re.search(r'LOW BIDDER\s+(\S.*?)\s*\n(?:\s+\S.*\n)?\s*AMOUNT \$([\d,]+\.\d{2})',b)  # a long bidder name wraps to a second line
        if lm: aw[cm.group(1)]=dict(status='awarded',name=lm.group(1).strip(),amt=float(lm.group(2).replace(',','')),date=adate,call=parts[i])
        else:
            sm=re.search(r'^\s+(REJECTED|DEFERRED|WITHDRAWN)\s*$',b,re.M)
            if cm.group(1) not in aw or aw[cm.group(1)]['status']!='awarded': aw[cm.group(1)]=dict(status=sm.group(1).lower() if sm else 'unknown',date=adate,call=parts[i])
rows=[];light=[];shared=[]
for cid,c in sorted(C.items(),key=lambda x:x[1]['call']):
    rk=c['ranking']; low=rk[0]; a=aw.get(cid,{'status':'none'})
    award='awarded' if a['status']=='awarded' else ('rejected' if a['status']=='rejected' else 'apparent')
    if award=='awarded': assert abs(a['amt']-low['total']/100)<0.005,(cid,a,low)
    dv=dist.get(cid,(None,''))
    cty=', '.join(w.strip() for w in c['county_raw'].split(','))
    row=dict(id=cid,call=c['call'],reconciled=True,tip=c['tip'],county=cty,div=dv[0],desc=c['desc'][:150],let=LET,low=low['name'],lowAmt=low['total']/100,bidders=[[r['name'],r['total']/100] for r in rk],cls='None',award=award)
    if a['status'] in('deferred','rejected'): row['note']=f"{a['status'].capitalize()} in the Award Announcement of {a['date']}."
    items=[]
    for it in c['items']:
        s=sub(it['code'])
        if s: items.append(dict(line=it['line'].split('@')[0],code=it['code'],section=it['code'][:3],desc=it['desc'],qty=it['qty'],unit=it['unit'],prices={n:p['unit']/100 for n,p in it['prices'].items()},sub=s,_ext={n:p['ext']/100 for n,p in it['prices'].items()}))
    has680=any(i['code'].startswith('680') for i in items)
    if has680:
        tot={}; split=dict(hardware=0.0,infrastructure=0.0,work=0.0); hw=dict(luminaire=0.0,pole=0.0,assembly=0,control=0)
        for i in items:
            for n,e in i['_ext'].items(): tot[n]=tot.get(n,0)+e
            e=i['_ext'].get(low['name'],0)
            if i['sub'] in('pole','luminaire'): split['hardware']+=e; hw[i['sub']]+=e
            else: split[i['sub']]+=e
        l2=round(tot[low['name']],2); share=round(l2/(low['total']/100),3)
        full=[n for n in tot if all(n in i['_ext'] for i in items)]
        note={'awarded':f"Awarded — GDOT Award Announcement for the {LET} letting: award made {a.get('date')} to the low bidder, {low['name']}, ${low['total']/100:,.2f}, matching the tabulation to the cent {{{ac}}}.",
              'rejected':f"Not awarded — bids rejected in the Award Announcement of {a.get('date')} {{{ac}}}.",
              'apparent':f"Apparent — {'deferred in the Award Announcement of '+str(a.get('date')) if a['status']=='deferred' else 'not on the Award Announcement'} {{{ac}}}; awarded only when a supplement says so."}[award]
        lum=sum(i['qty'] for i in items if i['code'].startswith('680-6') and i['unit']=='EA'); pol=sum(i['qty'] for i in items if i['code'].startswith('680-4') and i['unit']=='EA')
        row['cls']='L1' if share>=0.75 else 'L2'
        light.append(dict(id=cid,tip=c['tip'],county=cty,div=dv[0],districtLabel=dv[1],let=LET,low=low['name'],lowAmt=low['total']/100,bidders=len(rk),l2=l2,product=round(split['hardware'],2),
            split={k:round(v,2) for k,v in split.items()},nItems=c['nItems'],rng=[round(min(tot[n] for n in full),2),round(max(tot[n] for n in full),2)],cls=row['cls'],desc=c['desc'],share=share,award=award,reconciled=True,
            awardDate=a.get('date') if award=='awarded' else None,awardNote=note,quantities=[f"{int(i['qty']) if i['qty']==int(i['qty']) else i['qty']} × {i['desc']}" for i in items if i['sub'] in('pole','luminaire')],
            splitHw={k:(round(v,2) if isinstance(v,float) else v) for k,v in hw.items()},lumN=lum,poleN=pol,items=[{k:v for k,v in i.items() if k!='_ext'} for i in items]))
    elif items:
        amt=round(sum(i['_ext'].get(low['name'],0) for i in items),2)
        shared.append(dict(id=cid,tip=c['tip'],county=cty,div=dv[0],let=LET,low=low['name'],amount=amt,what='Section 682 wire, cable, conduit and pull boxes'))
    rows.append(row)
inAw=[k for k in aw if k not in C]
L=dict(id='L'+iso[2:4]+iso[5:7]+iso[8:],date=LET,iso=iso,n=len(rows),low=round(sum(r['lowAmt'] for r in rows),2),bids=sum(len(r['bidders']) for r in rows),awarded=sum(r['award']=='awarded' for r in rows),awardArtifact=True,tc=tc,ac=ac)
print(L); print('awards on announcement not in tabulation:',[(k,aw[k]['status']) for k in inAw]); print('not awarded:',[(r['call'],r['id'],r['award'],r.get('note','')) for r in rows if r['award']!='awarded'])
for c in light: print('LIGHT',c['id'],c['county'],c['low'][:30],c['lowAmt'],'l2',c['l2'],'hw',c['product'],c['cls'],c['share'],c['award'],'|',c['desc'][:70]); [print('    ',i['code'],i['sub'],i['qty'],i['unit'],i['desc'][:40],i['prices'][c['low']]) for i in c['items'] if i['sub'] in('pole','luminaire')]
print('shared',[(s['id'],s['county'],s['amount']) for s in shared]); print('no district:',[r['id'] for r in rows if r['div'] is None])
json.dump(dict(letting=L,all=rows,lighting=light,shared=shared),open(outp,'w'),indent=1)
