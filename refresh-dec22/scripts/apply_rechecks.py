"""Re-checks of Dec 22, 2026 (second run of the day): programme layers for NC, GA, AL, TN, AR and North Carolina's
approved-products list. Mississippi's programme pages returned a server error and are not re-dated. Run once from the repo root."""
from lib import *
tpl = load_tpl()
def rep(old, new, n=1):
    global tpl
    assert tpl.count(old) == n, (old[:70], tpl.count(old)); tpl = tpl.replace(old, new)
# --- North Carolina: one pure lighting project the September search missed (it matched "lighting", the STIP says "street lights")
i = tpl.index('{tip:"HL-0157"'); j = tpl.index('\n {tip:', i)
entry = ('\n {tip:"HL-0057",wbs:"STIP 2026\\u20132035",county:"Mecklenburg",div:10,route:"NC 24 (W.T. Harris Boulevard)",cost:1532000,year:"2026",kind:"pure",src:"stip",\n'
         '  what:"NC 24 (W.T. Harris Boulevard) from SR-2004 (Mount Holly-Huntersville Road) to the I-85 North ramp \\u2014 install overhead street lights",\n'
         '  stage:"Programmed, construction year 2026 \\u00b7 total project cost $1,532,000 \\u00b7 Division 10 category",cls:"L4",\n'
         '  note:"A pure lighting project. Added Dec 22, 2026: the STIP describes it as street lights, and the earlier search matched only the word lighting."},')
tpl = tpl[:j] + entry + tpl[j:]
rep("Pure interchange lighting, and the only STIP project in the state whose entire scope is lighting.", "Pure interchange lighting; one of two STIP projects whose entire scope is lighting (HL-0057 is the other).")
# --- Georgia: six lighting projects in the Construction Work Program that were not on record; two status changes
G = J(ROOT + '/refresh-dec22/rechecks/ga_new.json'); G.sort(key=lambda a: a['PROJECT_ID'])
route = {'0018293': 'SR 3 / US 19', '0020373': 'I-75', '0020608': 'I-20', '0021859': 'I-16', '0021860': 'I-75', '0021872': 'I-95'}
add = ''
for a in G:
    assert a['STATUS'] == 'Construction Work Program'
    d = ' '.join((a['PROJECT_DESCR'] or '').split()); name = ' '.join(a['PROJECT_NAME'].split())
    note = '' if d.upper() == name.upper() else d[:240]
    add += ' {tip:%s,wbs:"Project Hub \\u00b7 CWP",county:%s,div:%d,route:%s,cost:0,year:"\\u2014",kind:"pure",src:"stip",cls:"L4",what:%s,stage:"Construction Work Program",note:%s},\n' % (
        json.dumps(a['PROJECT_ID']), json.dumps(a['COUNTIES']), int(a['GDOT_DISTRICTS']), json.dumps(route[a['PROJECT_ID']]),
        json.dumps(name + ('' if 'LIGHT' in name.upper() else ' \u2014 lighting (GDOT work type: Lighting)')), json.dumps(note))
k = tpl.index(' {tip:"0007573"'); tpl = tpl[:k] + add + tpl[k:]
rep('{tip:"0019987",wbs:"Project Hub \\u00b7 Long Range",county:"Statewide",div:0,route:"",cost:0,year:"2034",kind:"pure",src:"stip",cls:"L4",what:"LUMP SUM INTERCHANGE/ROADWAY LIGHTING - 2034",stage:"Long Range Program"',
    '{tip:"0019987",wbs:"Project Hub \\u00b7 CWP",county:"Statewide",div:0,route:"",cost:0,year:"2034",kind:"pure",src:"stip",cls:"L4",what:"LUMP SUM INTERCHANGE/ROADWAY LIGHTING - 2034",stage:"Construction Work Program"')
rep('{tip:"0021781",wbs:"Project Hub \\u00b7 CWP",county:"Statewide",div:0,route:"",cost:0,year:"2037",kind:"pure",src:"stip",cls:"L4",what:"LUMP SUM INTERCHANGE/ROADWAY LIGHTING - 2037",stage:"Construction Work Program"',
    '{tip:"0021781",wbs:"Project Hub \\u00b7 Long Range",county:"Statewide",div:0,route:"",cost:0,year:"2037",kind:"pure",src:"stip",cls:"L4",what:"LUMP SUM INTERCHANGE/ROADWAY LIGHTING - 2037",stage:"Long Range Program"')
# --- Alabama: same 29 projects; two figures moved
U = {r['tip']: r for r in J(ROOT + '/refresh-dec22/rechecks/al_update.json')['lighting']}
P = get_blob(tpl, 'AL_PIPELINE'); assert len(P) == 29 and set(U) == {p['tip'] for p in P}
for p in P:
    u = U[p['tip']]
    if p['tip'] == 'CRPNU I059 (466)': assert p['cost'] == 681000; p['cost'] = u['cost']
    if p['tip'] == 'HSIP 0017 (597)': p['cost'] = u['cost']; p['year'] = u['year']; p['stage'] = u['stage']
tpl = replace_blob(tpl, 'AL_PIPELINE', P)
tpl, n_al = add_sources(tpl, 'AL', [["ALDOT FY 2024–2027 STIP — statewide highway report, print date December 22, 2026", "https://cpmsapps.aldot.gov/OfficeEngineer/StipRpts/Hwy/StatewideHwy.pdf",
  "Programme re-read: 2,062 projects in 798 pages; the same 29 name roadway lighting (12 lighting-only, $23.05M of pure scope), none added and none removed since October. The Exit 89 lighting upgrade now prints at $539,000; the Prichard SR-17 job's construction moved to FY 2028. The report opens at this address without a sign-in — read Dec 22, 2026"]])
# --- freshness dates and what each says it read
S = get_blob(tpl, 'PIPE_SNAPSHOT')
for st in ('NC', 'GA', 'AL', 'TN', 'AR'): S[st]['asOf'] = 'Dec 22, 2026'; S[st]['iso'] = '2026-12-22'
S['NC']['source'] = 'NCDOT STIP 2026–2035 map service plus Board actions through November 2026'
S['AL']['source'] = 'ALDOT FY 2024–2027 STIP statewide highway report (print date Dec 22, 2026)'
tpl = replace_blob(tpl, 'PIPE_SNAPSHOT', S)
C = get_blob(tpl, 'CADENCE'); C['listAsOf']['NC'] = '2026-12-22'; tpl = replace_blob(tpl, 'CADENCE', C)
M = get_blob(tpl, 'MFR'); L = M['NC']['list']
assert L['date'] == 'live database; newest entry NP26-10020 (2026)' and L['poles'] is False
L['date'] = 'live database, read Dec 22, 2026; newest entry NP26-10186 (2026)'
L['note'] = L['note'].replace('Twelve entries, every one', 'Twelve LED lighting entries, every one', 1) + ' One entry is new since September: NP26-10186, Transpo Industries, Pole-Safe Breakaway Light Pole Support (a breakaway base, not a pole).'
assert 'Twelve LED lighting entries' in L['note']
tpl = replace_blob(tpl, 'MFR', M); save_tpl(tpl); print('rechecks applied; AL source', n_al)
