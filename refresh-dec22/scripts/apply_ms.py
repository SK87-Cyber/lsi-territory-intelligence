"""Mississippi: special lettings of Dec 1, 2 and 8, 2026 added; the Nov 24, 2026 letting re-emitted with the
Commission's Dec 8 Bid Awards list and the tabulation for call 02 that had not been posted. Run once from the repo root."""
from lib import *
tpl = load_tpl(); Y = get_blob(tpl, 'MS_YEAR'); LS = get_blob(tpl, 'MS_LETS')
B = 'https://mdot.ms.gov/bidsystem_data/'
def dl(d): return J(ROOT + '/refresh-dec22/deltas/MS_delta_%s.json' % d)
N = dl('2026-11-24_reread'); D1, D2, D8 = dl('2026-12-01'), dl('2026-12-02'), dl('2026-12-08')
src = [
 ["MDOT special letting of December 1, 2026 — Checked Bid Results and tabulations", B + "20261201/LETDOCS/20261201CheckedBidResults.pdf",
  "Bid layer: 3 calls (districtwide emergency maintenance contracts for storm damage, Districts 1, 3 and 6), 22 bids, $1,155,576.00 of low bids; 3 of 3 tabulations re-add; no lighting item — read Dec 22, 2026"],
 ["MDOT Bid Awards for the December 1, 2026 letting (Commission action December 8, 2026)", B + "20261201/LETDOCS/20261201BidAwards.pdf", "Award layer: 3 of 3 awarded — read Dec 22, 2026"],
 ["MDOT special letting of December 2, 2026 — Checked Bid Results and tabulations", B + "20261202/LETDOCS/20261202CheckedBidResults.pdf",
  "Bid layer: 4 calls (bridge preventive maintenance in Bolivar, Holmes and Yazoo counties; emergency maintenance contracts in Districts 2, 5 and 7), 30 bids, $1,415,385.00 of low bids; 4 of 4 tabulations re-add; no lighting item — read Dec 22, 2026"],
 ["MDOT Bid Awards for the December 2, 2026 letting (Commission action December 8, 2026)", B + "20261202/LETDOCS/20261202BidAwards.pdf", "Award layer: 4 of 4 awarded — read Dec 22, 2026"],
 ["MDOT special letting of December 8, 2026 — Checked Bid Results and tabulation", B + "20261208/LETDOCS/20261208CheckedBidResults.pdf",
  "Bid layer: 1 call (storm damage repairs on SR 589 and US 49, Covington County), 10 bids, low $263,984.00; the tabulation re-adds for all ten bidders; no lighting item; no Bid Awards list posted yet — read Dec 22, 2026"],
 ["MDOT Bid Awards for the November 24, 2026 letting (Commission action December 8, 2026)", B + "20261124/LETDOCS/20261124BidAwards.pdf",
  "Award layer: 10 of 11 calls awarded, $45,034,035.72; the Hinds County median barrier job on US 80 (109131301) is listed under postponed, withdrawn, rejected or to be readvertised — read Dec 22, 2026"]]
tpl, n0 = add_sources(tpl, 'MS', src); assert n0 == 90, n0
# replace the Nov 24 letting
old = [l for l in Y['lettings'] if l['iso'] == '2026-11-24'][0]
Y['lettings'].remove(old); Y['contracts'] -= old['n']; Y['contractsRead'] -= old['read']; Y['lowBids'] = round(Y['lowBids'] - old['low'], 2)
for k in ('all', 'lighting', 'shared'): Y[k] = [r for r in Y[k] if r['let'] != 'Nov 24, 2026']
for c in N['lighting']:
    assert c['id'] == '109131301' and c['award'] == 'rejected'
    c['awardDate'] = None
    c['awardNote'] = "Not awarded — listed under postponed, withdrawn, rejected or to be readvertised on the December 8, 2026 Bid Awards list {MS-95}."
for D in (N, D1, D2, D8):
    assert not D['lighting'] or D is N
    merge(Y, D)
Y['cites']['tabs'] += ' {MS-90} {MS-92} {MS-94}'; Y['cites']['awards'] += ' {MS-95} {MS-91} {MS-93}'
LS = [e for e in LS if e['iso'] != '2026-11-24']
LS.append(lets_entry(N, 'MS-86', "Regular letting. From MDOT's Checked Bid Results and the per-proposal tabulations — 11 calls, 43 bids, 11 of 11 tabulations read and reconciled; the Commission acted on December 8, 2026: 10 awarded, 1 not."))
LS.append(lets_entry(D1, 'MS-90', "Special letting — three districtwide emergency maintenance contracts for storm damage; 22 bids, 3 of 3 reconciled, all awarded December 8, 2026. No lighting items."))
LS.append(lets_entry(D2, 'MS-92', "Special letting — one bridge preventive maintenance job and three districtwide emergency maintenance contracts; 30 bids, 4 of 4 reconciled, all awarded December 8, 2026. No lighting items."))
LS.append(lets_entry(D8, 'MS-94', "Special letting — storm damage repairs on SR 589 and US 49 in Covington County; 10 bids, reconciled; no Bid Awards list posted yet. No lighting items."))
Y['lettingsLabel'] = 'Thirty-two lettings'
a = 'The Sep 22 and Sep 29, 2026 award lists are not yet posted, so those calls are apparent.'
assert a in Y['gap']; Y['gap'] = Y['gap'].replace(a, 'Every letting through December 2, 2026 has its Bid Awards list; the December 8, 2026 special letting (one call) does not yet, so that call is apparent.')
a = 'November 24 one small one (Hinds County, $5,730, apparent)'
assert a in Y['callout']; Y['callout'] = Y['callout'].replace(a, 'November 24 one small one (Hinds County, $5,730, not awarded on December 8)')
tpl = replace_blob(tpl, 'MS_YEAR', Y); tpl = replace_blob(tpl, 'MS_LETS', LS); save_tpl(tpl)
print('MS', len(Y['lettings']), Y['contracts'], Y['contractsRead'], Y['lowBids'], len(Y['lighting']), round(sum(c['l2'] for c in Y['lighting']), 2), [l['iso'] for l in Y['lettings'][-4:]])
