"""Kentucky: the Nov 19, 2026 letting replaced at item level from the posted Unit Bid Tabulations, and the
Dec 10, 2026 letting added. Run once from the repo root."""
from lib import *
tpl = load_tpl(); Y = get_blob(tpl, 'KY_YEAR'); LS = get_blob(tpl, 'KY_LETS')
P = 'https://transportation.ky.gov/Construction-Procurement/Publications/'
N = J(ROOT + '/refresh-dec22/deltas/KY_delta_2026-11-19_item.json'); D = J(ROOT + '/refresh-dec22/deltas/KY_delta_2026-12-10.json')
src = [
 ["KYTC Unit Bid Tabulations for the letting of November 19, 2026", P + "2026-11-19/Unit%20Bid%20Tabulations.pdf",
  "Bid and award layer: 17 of 18 calls in the tabulation (= awarded), every bidder's items re-added to the printed total; two lighting contracts — 26-1133 (Oldham, I-71 rest area: 3 high mast poles, 9 high mast LED luminaires, $326,561.30) and 26-1521 (Fayette, Liberty Road widening: 84 pole bases and conduit, $361,736.25); call 26-3085 (McCreary) not in the tabulation — read Dec 22, 2026"],
 ["KYTC letting of December 10, 2026 — Letting Results", P + "2026-12-10/Letting%20Results.pdf",
  "Bid layer: 36 calls, 106 bids, $129,045,605.96 of apparent lows — read Dec 22, 2026"],
 ["KYTC Unit Bid Tabulations for the letting of December 10, 2026", P + "2026-12-10/Unit%20Bid%20Tabulations.pdf",
  "Bid and award layer: 35 of 36 calls in the tabulation (= awarded), every bidder's items re-added to the printed total; one lighting contract — 26-1140 (Jefferson, I-64: lighting control equipment, conduit and wiring, $101,384.56); call 26-1138 (Ballard, $74,987,405.18 low) not in the tabulation — read Dec 22, 2026"]]
tpl, n0 = add_sources(tpl, 'KY', src); assert n0 == 62, n0
old = [l for l in Y['lettings'] if l['iso'] == '2026-11-19'][0]
Y['lettings'].remove(old); Y['contracts'] -= old['n']; Y['contractsRead'] -= old['read']; Y['lowBids'] = round(Y['lowBids'] - old['low'], 2)
for k in ('all', 'lighting', 'shared'): Y[k] = [r for r in Y[k] if r['let'] != 'Nov 19, 2026']
N['letting']['tc'] = 'KY-55'; N['letting']['ac'] = 'KY-62'; D['letting']['tc'] = 'KY-63'; D['letting']['ac'] = 'KY-64'
for X in (N, D):
    X.pop('estimates', None); merge(Y, X)
LS = [e for e in LS if e['iso'] != '2026-11-19']
LS.append(lets_entry(N, 'KY-62', "From the Letting Day Results and the Unit Bid Tabulations posted in December 2026 — 18 calls, 50 bids; 17 awarded and read at item level, every bidder's items re-added to the printed total. Two contracts carry lighting: the I-71 rest area in Oldham County and the Liberty Road widening in Fayette County."))
LS.append(lets_entry(D, 'KY-64', "From the Letting Results and the Unit Bid Tabulations — 36 calls, 106 bids; 35 awarded and read at item level, every bidder's items re-added to the printed total. One contract carries lighting: I-64 in Jefferson County."))
Y['lettingsLabel'] = 'Sixteen lettings'
a = 'The Nov 19, 2026 letting is census-level from the Letting Day Results until its tabulation posts.'
assert a in Y['gap']; Y['gap'] = Y['gap'].replace(a, 'The Nov 19 and Dec 10, 2026 Unit Bid Tabulations are posted and read: 17 of 18 and 35 of 36 calls awarded. The two calls not in a tabulation (26-3085, McCreary; 26-1138, Ballard, $74,987,405 low) stay apparent.')
a = ' The letting ahead is the one to watch:'
assert a in Y['callout']; Y['callout'] = Y['callout'].replace(a, ' The Nov 19, 2026 letting added the I-71 rest area in Oldham County (Hall Contracting; 3 high mast poles, 9 high mast LED luminaires, $326,561) and the Liberty Road widening in Fayette County (84 pole bases and conduit, $361,736, no poles or luminaires in the contract); Dec 10 added an I-64 job in Jefferson County ($101,385, control equipment and wiring). One call is still to watch:')
tpl = replace_blob(tpl, 'KY_YEAR', Y); tpl = replace_blob(tpl, 'KY_LETS', LS); save_tpl(tpl)
print('KY', len(Y['lettings']), Y['contracts'], Y['contractsRead'], Y['lowBids'], len(Y['lighting']), round(sum(c['l2'] for c in Y['lighting']), 2), sum(l['bids'] for l in Y['lettings']), sum(l['awarded'] for l in Y['lettings']))
