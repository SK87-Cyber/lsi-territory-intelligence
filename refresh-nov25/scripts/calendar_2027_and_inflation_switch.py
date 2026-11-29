#!/usr/bin/env python3
"""Build 10.2u: 2027 letting calendars and the Pricing tab inflation switch."""
import json, html, sys, datetime
sys.path.insert(0, '/tmp/rf'); import src
P = '/home/claude/lsi-territory-intelligence/template.html'

# ---------- A. calendar sources ----------
nc = src.add('NC', [["NCDOT 2027 PS&E and Central Letting Timelines",
    "https://connect.ncdot.gov/letting/12%20Month%20Tentative%20Letting%20Library/2027%20PS&E%20&%20CENTRAL%20LETTING%20TIMELINES.pdf",
    "Letting calendar: twelve central lettings on the third Tuesday of each month, February 16, 2027 to January 18, 2028 — read Nov 29, 2026"]])[0]
sc = src.add('SC', [["SCDOT Preconstruction Design Memorandum PCDM-15 — dates for federal fiscal year 2027",
    "https://www.scdot.org/content/dam/scdot-legacy/business/pdf/preconstructiondesignmemos/PCDM15-FY2027.pdf",
    "Letting calendar: eleven lettings on the second Tuesday, December 8, 2026 to November 9, 2027; no July letting — read Nov 29, 2026"]])[0]
al = src.add('AL', [["ALDOT Tentative Letting Schedule 2025–2027",
    "https://alletting.dot.state.al.us/DW_Pages/Pages/TentativeLetting.html",
    "Letting calendar: eleven lettings in 2027, January 29 to December 3, no October letting; the dates are tentative and confirmed about four weeks ahead — read Nov 29, 2026"]])[0]
print('sources', nc, sc, al)

t = open(P, encoding='utf-8').read()
def rep(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

NC27 = ["2026-12-15","2027-01-19","2027-02-16","2027-03-16","2027-04-20","2027-05-18","2027-06-15","2027-07-20","2027-08-17","2027-09-21","2027-10-19","2027-11-16","2027-12-21"]
SC27 = ["2027-02-09","2027-03-09","2027-04-13","2027-05-11","2027-06-08","2027-08-10","2027-09-14","2027-10-12","2027-11-09"]
AL27 = ["2027-01-29","2027-02-26","2027-03-26","2027-04-30","2027-05-28","2027-06-25","2027-07-30","2027-08-27","2027-09-24","2027-11-05","2027-12-03"]
KY27 = ["2027-03-18","2027-04-22","2027-05-20","2027-06-24","2027-07-22","2027-08-19","2027-09-23","2027-10-21","2027-11-18","2027-12-09"]
# every date must fall on the weekday its agency names
wd = lambda d: datetime.date.fromisoformat(d).weekday()
assert all(wd(d) == 1 for d in NC27 + SC27), 'NC/SC Tuesdays'
assert all(wd(d) == 4 for d in AL27), 'AL Fridays'
assert all(wd(d) == 3 for d in KY27), 'KY Thursdays'
q = lambda L: ','.join('"%s"' % d for d in L)

rep('pattern:"Monthly, third Tuesday, with occasional supplemental dates", start:[2025,9], src:"{NC-28}", kind:"observed" },',
    'pattern:"Monthly, third Tuesday, with occasional supplemental dates; NCDOT\'s 2027 timeline lists a central letting every month through December 21, 2027", start:[2025,9], src:"{%s}", kind:"scheduled",\n         dates:[%s] },' % (nc, q(NC27)))
rep('(no July letting)", start:[2025,9], src:"{SC-17}", kind:"observed",', '(no July letting); SCDOT\'s schedule for federal fiscal year 2027 runs to November 9, 2027, again with no July letting", start:[2025,9], src:"{%s}", kind:"scheduled",' % sc)
rep('"2026-12-08","2027-01-12"] },', '"2026-12-08","2027-01-12",%s] },' % q(SC27))
rep('(no October 2025 letting; November 7 instead)", start:[2025,7], src:"{AL-13}", kind:"observed",', '(no October 2025 letting; November 7 instead); ALDOT\'s tentative schedule lists eleven lettings in 2027, through December 3", start:[2025,7], src:"{%s}", kind:"scheduled",' % al)
rep('"2026-09-25","2026-11-06","2026-12-04"] },', '"2026-09-25","2026-11-06","2026-12-04",%s] },' % q(AL27))
rep('"2026-12-10","2027-01-28","2027-02-18"] },', '"2026-12-10","2027-01-28","2027-02-18",%s] },' % q(KY27))
rep('next Sep 22, 2026 (Sep 1 special already held)", start:[2025,8], src:"{MS-61}", kind:"observed",', 'three special lettings posted for December 1, 2 and 8, 2026; MDOT had not posted a 2027 calendar when read Nov 29, 2026", start:[2025,8], src:"{MS-61}", kind:"observed",')
rep('{"id":"L261124","date":"2026-11-24","n":null},{"id":"L261202","date":"2026-12-02","n":3}', '{"id":"L261124","date":"2026-11-24","n":null},{"id":"L261201","date":"2026-12-01","n":null},{"id":"L261202","date":"2026-12-02","n":3}')
rep('const BX_READ = "2026-11-25";', 'const BX_READ = "2026-11-29";')
rep('"the agency’s own letting pages, read "+BX_READ+" (no Bid Express login this session)"', '"the agency’s own letting pages, read "+BX_READ', 2)
rep('read "+BX_READ+" (Bid Express not read — no login this session) · re-read every', 'read "+BX_READ+" (Georgia’s from Bid Express) · re-read every')
rep('read Oct 26–27, 2026 (no Bid Express', 'read Nov 29, 2026, with the 2027 schedules of NCDOT, SCDOT, ALDOT, TDOT, KYTC and ARDOT in BIDSRC[].cal (earlier note: no Bid Express')

# ---------- B. Timeline: scheduled lettings ----------
k = t.index('const X=') + 8
X, _ = json.JSONDecoder().raw_decode(html.unescape(t[k:k + 900000]))
enc = html.escape(json.dumps(X, ensure_ascii=False), quote=True); assert t[k:k + len(enc)] == enc
TODAY = '2026-11-29'
SCHED = {
 'NC': (NC27, 'Agency schedule (NCDOT central letting, third Tuesday)'),
 'SC': (["2026-12-08","2027-01-12"] + SC27, 'Agency schedule (SCDOT letting dates for federal fiscal year 2027)'),
 'AL': (["2026-12-04"] + AL27, 'Agency schedule (ALDOT tentative letting schedule; confirmed about four weeks ahead)'),
 'MS': (["2026-12-01","2026-12-02","2026-12-08"], 'Agency calendar · special letting · MDOT has not posted a 2027 calendar'),
 'TN': (["2026-12-04","2027-02-12","2027-03-19","2027-05-07","2027-06-25","2027-08-13","2027-10-01","2027-11-05"], 'Agency schedule'),
 'KY': (["2026-12-10","2027-01-28","2027-02-18"] + KY27, 'Agency schedule'),
 'AR': (["2027-01-20","2027-03-03","2027-04-14","2027-05-19","2027-06-30","2027-08-11","2027-09-22","2027-11-03"], 'Agency schedule'),
}
before = len(X['E'])
X['E'] = [e for e in X['E'] if not (e.get('t') == 'next' and e.get('h') == 'Next letting')]
removed = before - len(X['E'])
added = 0
for st, (dates, basis) in SCHED.items():
    fut = [d for d in dates if TODAY <= d < '2027-12-01']
    for i, d in enumerate(fut):
        e = {'s': st, 'd': d, 't': 'next', 'h': 'Next letting' if i == 0 else 'Scheduled letting', 'x': basis, 'k': 'let'}
        if st == 'TN' and d == '2027-11-05': e['x'] = 'Agency schedule (mowing and litter removal)'
        X['E'].append(e); added += 1
for e in X['E']:
    if e.get('t') == 'next' and e.get('s') == 'GA' and 'letting' in e.get('h', '').lower(): e['k'] = 'let'
X['E'].sort(key=lambda e: e['d'])
t = t[:k] + html.escape(json.dumps(X, ensure_ascii=False), quote=True) + t[k + len(enc):]
print('timeline: removed', removed, 'added', added, 'events now', len(X['E']))
old = "const up=X.E.map((e,i)=>Object.assign({i:i},e)).filter(e=>e.t!='solo'&&e.t!='bud'&&e.d>=TODAY).sort("
new = "const up=X.E.map((e,i)=>Object.assign({i:i},e)).filter(e=>e.t!='solo'&&e.t!='bud'&&e.d>=TODAY&&!(e.k=='let'&&ms(e.d)>ms(TODAY)+120*864e5)).sort("
rep(html.escape(old, quote=True), html.escape(new, quote=True))

# ---------- C. Pricing tab: inflation switch ----------
LUM = {"2024-09":252.109,"2024-10":252.100,"2024-11":254.183,"2024-12":254.189,"2025-01":255.790,"2025-02":256.738,"2025-03":256.864,"2025-04":261.229,"2025-05":264.217,"2025-06":264.789,"2025-07":264.789,"2025-08":264.849,"2025-09":264.890,"2025-10":264.799,"2025-11":266.433,"2025-12":266.736,"2026-01":268.092,"2026-02":268.149,"2026-03":268.125,"2026-04":268.207,"2026-05":268.473,"2026-06":268.474,"2026-07":268.775,"2026-08":269.383,"2026-09":274.551}
POLE = {"2024-09":331.788,"2024-10":332.189,"2024-11":332.466,"2024-12":332.410,"2025-01":332.294,"2025-02":338.479,"2025-03":349.438,"2025-04":353.326,"2025-05":354.215,"2025-06":357.897,"2025-07":354.629,"2025-08":358.626,"2025-09":359.691,"2025-10":362.229,"2025-11":365.581,"2025-12":365.304,"2026-01":365.600,"2026-02":368.790,"2026-03":369.662,"2026-04":366.727,"2026-05":358.904,"2026-06":361.361,"2026-07":365.949,"2026-08":371.452,"2026-09":380.544,"2026-10":390.160}
PPI = {"base":"2026-09","baseLabel":"September 2026","read":"Nov 29, 2026",
       "luminaire":{"id":"WPU108303","name":"commercial, institutional and industrial electric lighting fixtures","cite":"{FH-1}","v":LUM},
       "pole":{"id":"WPU107405","name":"fabricated structural metal","cite":"{FH-2}","v":POLE}}
JS = r'''/* Inflation switch (Build 10.2u). Two BLS Producer Price Index series, monthly, not seasonally adjusted, read from FRED on Nov 29, 2026.
   Adjusted price = bid price x (index in the base month / index in the month of the letting). Luminaires use the lighting-fixture index,
   poles and arms the fabricated-structural-metal index, assemblies the average of the two factors. A letting later than the last published
   month uses the last published month. These are factory-price indexes: they do not carry installation labor. */
const PX_PPI = __PPI__;
function pxFactor(kind,t){ const d=new Date(t), m=d.getUTCFullYear()+"-"+String(d.getUTCMonth()+1).padStart(2,"0");
  const one=k=>{ const V=PX_PPI[k].v, ks=Object.keys(V).sort(), use=V[m]!=null?m:(m>ks[ks.length-1]?ks[ks.length-1]:ks[0]); return V[PX_PPI.base]/V[use]; };
  return kind==="assembly"?(one("luminaire")+one("pole"))/2:one(kind==="luminaire"?"luminaire":"pole"); }
'''.replace('__PPI__', json.dumps(PPI, separators=(',', ':')))
rep('function pricingPoints(){\n', JS + 'function pricingPoints(real){ if(real===undefined) real=!!PX_STATE.real;\n')
rep('const PX_STATE={kind:"all",st:"ALL",rng:false,item:null};', 'const PX_STATE={kind:"all",st:"ALL",rng:false,item:null,real:false};')
rep('''    if(!all.length||low==null||isNaN(t)) return; all.sort((a,b)=>a-b);
    const fam=pxFamily(st,String(it.code),it.desc,it.sub); if(fam==="") return;
    rows.push({st,t,cid:c.id,''', '''    if(!all.length||low==null||isNaN(t)) return; all.sort((a,b)=>a-b);
    const fam=pxFamily(st,String(it.code),it.desc,it.sub); if(fam==="") return;
    const raw=low, f=real?pxFactor(it.sub,t):1; if(real){ low=low*f; for(let i=0;i<all.length;i++) all[i]=all[i]*f; }
    rows.push({raw,f,st,t,cid:c.id,''')
rep('''<label><input type="checkbox" id="pxRng"${S.rng?" checked":""}> Show every bidder's range</label></div>''',
    '''<label><input type="checkbox" id="pxRng"${S.rng?" checked":""}> Show every bidder's range</label><label><input type="checkbox" id="pxReal"${S.real?" checked":""}> Adjust for inflation (${PX_PPI.baseLabel} dollars)</label></div>${S.real?`<p class="px-note" style="margin-top:-4px">Inflation switch on. Each price is multiplied by the index in ${PX_PPI.baseLabel} divided by the index in the month of its letting. From November 2024 to ${PX_PPI.baseLabel} the luminaire index rose ${up("luminaire")}% and the pole index ${up("pole")}%.</p>`:""}''')
rep('''  const btn=(k,l,on,attr)=>`<button type="button" ${attr}="${k}" aria-pressed="${on?"true":"false"}">${l}</button>`;''',
    '''  const btn=(k,l,on,attr)=>`<button type="button" ${attr}="${k}" aria-pressed="${on?"true":"false"}">${l}</button>`;
  const up=k=>((PX_PPI[k].v[PX_PPI.base]/PX_PPI[k].v["2024-11"]-1)*100).toFixed(1);''')
rep(''' Prices are as bid, not adjusted for inflation.</p></div>`;''',
    ''' ${S.real?`Prices are restated in ${PX_PPI.baseLabel} dollars: luminaires by the BLS producer price index for ${PX_PPI.luminaire.name} ${evText(PX_PPI.luminaire.cite)}, poles and arms by the index for ${PX_PPI.pole.name} ${evText(PX_PPI.pole.cite)}, and assemblies by the average of the two. These indexes follow factory prices and carry no installation labor, so they correct only part of an installed price. A letting later than the last published month uses that last month.`:`Prices are shown as bid. The inflation switch above restates them in ${PX_PPI.baseLabel} dollars.`}</p></div>`;''')
rep('''Winning price ${money(p.low)} each, ${pct(p.idx)} of the state norm of ${money(p.norm)}.''',
    '''Winning price ${money(p.low)} each${S.real?" in "+PX_PPI.baseLabel+" dollars (bid at "+money(p.raw)+")":""}, ${pct(p.idx)} of the state norm of ${money(p.norm)}.''')
rep('''  on("#pxRng","change",e=>{ S.rng=e.target.checked; renderPricing(); });''',
    '''  on("#pxRng","change",e=>{ S.rng=e.target.checked; renderPricing(); });
  on("#pxReal","change",e=>{ S.real=e.target.checked; renderPricing(); });''')
rep('<th class="r">Winning price</th><th class="r">State norm</th>', '<th class="r">Winning price${S.real?" (adjusted)":""}</th><th class="r">State norm</th>')
# federal sources
old = 'the dataset r94d-n4f9 fetched Sep 6, 2026 — 92 quarters"]];'
new = 'the dataset r94d-n4f9 fetched Sep 6, 2026 — 92 quarters"],["BLS Producer Price Index by Commodity: commercial, institutional and industrial electric lighting fixtures (WPU108303) — monthly, 1982 = 100, through September 2026","https://fred.stlouisfed.org/data/WPU108303","Pricing tab inflation switch, luminaires: 254.183 in November 2024, 274.551 in September 2026; FRED table last updated Oct 15, 2026 — read Nov 29, 2026"],["BLS Producer Price Index by Commodity: fabricated structural metal (WPU107405) — monthly, 1982 = 100, through October 2026","https://fred.stlouisfed.org/data/WPU107405.txt","Pricing tab inflation switch, poles and arms: 332.466 in November 2024, 380.544 in September 2026, 390.160 in October 2026; FRED table last updated Nov 13, 2026 — read Nov 29, 2026"]];'
rep(old, new)
rep('refGroup("Federal indices — FHWA",FED_SOURCES,"FH")', 'refGroup("Federal indices — FHWA and BLS",FED_SOURCES,"FH")')
open(P, 'w', encoding='utf-8').write(t)
print('template patched')
