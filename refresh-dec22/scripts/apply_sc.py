"""South Carolina: the Nov 10, 2026 letting read at item level from 24 certified Tabulations of Bids (posted Dec 8, 2026),
and the Dec 8, 2026 letting added at contract level from the Apparent Bids file. Run once from the repo root."""
import glob
from lib import *
tpl = load_tpl(); Y = get_blob(tpl, 'SC_YEAR'); LS = get_blob(tpl, 'SC_LETS')
D = J(ROOT + '/refresh-dec22/deltas/SC_delta_2026-12-08.json')
tabs = {}
for f in glob.glob(ROOT + '/refresh-dec22/deltas/SC_2026-11-10_tabs/*.json'):
    for c in J(f): assert c['reconciled'] and not c['badLines']; tabs[c['cid']] = c
assert len(tabs) == 24
src = [
 ["SCDOT certified Tabulations of Bids for the November 10, 2026 letting (24 files, posted Dec 8, 2026)", "https://info2.scdot.gov/bidtabs/BidTabsDocuments",
  "Bid layer: 24 of the letting's 26 calls read at item level, every bidder's extensions re-added to the printed total to the cent (0776090 Beaufort and 2974700 Greenwood not posted). One lighting contract: 0452120 (Anderson, Midway Road intersection; 18 single light standards, 35 ft, and two lighting electrical system lumps, $423,000.00) — read Dec 22, 2026"],
 ["SCDOT letting of December 8, 2026 — Apparent Bids", "https://info2.scdot.gov/bidsreceived/apparentbids/12082026_apparentbids%20(1).pdf",
  "Contract level: 6 calls with bids, 29 bids, $83,331,025.82 of apparent lows; call 070 (Richland, SC 48 Assembly Street path) moved to the January 12, 2027 letting; certified tabulations not yet posted — read Dec 22, 2026"]]
tpl, n0 = add_sources(tpl, 'SC', src)
SUB = {'6581000': 'lump', '6581145': 'pole'}
nov = [l for l in Y['lettings'] if l['iso'] == '2026-11-10'][0]; diff = 0.0; lit_ids = set(); changed = []; dbids = 0
for r in Y['all']:
    if r['let'] != 'Nov 10, 2026' or r['id'] not in tabs: continue
    c = tabs[r['id']]; rk = sorted(c['ranking'], key=lambda x: x['total'])
    bidders = [[x['name'], x['total'] / 100] for x in rk]
    assert len(bidders) <= len(r['bidders']), r['id']
    if len(bidders) < len(r['bidders']) or abs(bidders[0][1] - r['lowAmt']) > 0.005:
        r['note'] = 'certified tabulation differs from the letting-day Apparent Bids file: %d bidders certified of %d read on the day; certified low $%s (apparent low was $%s, %s)' % (len(bidders), len(r['bidders']), format(bidders[0][1], ',.2f'), format(r['lowAmt'], ',.2f'), r['low'])
        changed.append(r['id']); dbids += len(r['bidders']) - len(bidders)
    diff += bidders[0][1] - r['lowAmt']
    r.update(low=bidders[0][0], lowAmt=bidders[0][1], bidders=bidders, cls='None', reconciled=True)
    items = [it for it in c['items'] if it['code'] in SUB]
    assert not [it for it in c['items'] if it['code'][:3] in ('658', '665') and it['code'] not in SUB and it['code'] != '6888165'], r['id']
    assert not [it for it in c['items'] if it['code'] == '6888165'], r['id']
    if not items: continue
    low = rk[0]['name']; split = {'hardware': 0, 'infrastructure': 0, 'work': 0, 'lump': 0}; per = {x['name']: 0 for x in rk}; out = []; poleN = 0
    for it in items:
        sub = SUB[it['code']]; ext = it['prices'][low]['ext']
        split['hardware' if sub == 'pole' else 'lump'] += ext
        if sub == 'pole': poleN += it['qty']
        for n in per: per[n] += it['prices'][n]['ext']
        out.append({'line': it['line'], 'code': it['code'], 'section': '658', 'desc': it['desc'], 'qty': None if it['lump'] else it['qty'], 'unit': it['unit'],
                    'prices': {n: (p['ext'] if it['lump'] else p['unit']) / 100 for n, p in it['prices'].items()}, 'sub': sub})
    l2 = sum(split.values())
    r['cls'] = 'L2'; lit_ids.add(r['id'])
    Y['lighting'].append({'id': r['id'], 'tip': r['tip'], 'county': r['county'], 'div': r['div'], 'districtLabel': 'District %s' % r['div'], 'let': r['let'],
        'low': low, 'lowAmt': bidders[0][1], 'bidders': len(rk), 'l2': l2 / 100, 'product': split['hardware'] / 100, 'split': {k: v / 100 for k, v in split.items()},
        'nItems': c['nItems'], 'rng': [min(per.values()) / 100, max(per.values()) / 100], 'cls': 'L2', 'desc': r['desc'], 'share': round(l2 / rk[0]['total'], 3),
        'award': 'apparent', 'reconciled': True, 'residual': 0.0, 'awardDate': None,
        'awardNote': "Apparent — SCDOT posts the certified tabulation about a month after the letting but publishes no award list beside it, so nothing here is confirmed awarded {SC-34}.",
        'quantities': ["%g × %s" % (it['qty'], it['desc']) for it in items if SUB[it['code']] == 'pole'], 'items': out,
        'splitHw': {'luminaire': 0, 'pole': split['hardware'] / 100, 'assembly': 0, 'control': 0}, 'lumN': 0, 'poleN': poleN})
assert lit_ids == {'0452120'}, lit_ids
nov['low'] = round(nov['low'] + diff, 2); Y['lowBids'] = round(Y['lowBids'] + diff, 2); nov['read'] = 24; nov['bids'] -= dbids; print('changed', changed, 'bids dropped', dbids); nov['ubt'] = True; nov['tc'] = 'SC-%d' % n0
Y['contractsRead'] += 24
D['letting']['tc'] = 'SC-%d' % (n0 + 1)
merge(Y, D)
for e in LS:
    if e['iso'] == '2026-11-10':
        rows = {r['id']: r for r in Y['all'] if r['let'] == 'Nov 10, 2026'}
        fresh = lets_entry({'letting': nov, 'all': list(rows.values()), 'lighting': [{'id': i} for i in lit_ids]}, 'SC-%d' % n0,
            "From the Apparent Bids file (26 calls, 96 bids) and 24 certified per-contract Tabulations of Bids posted Dec 8, 2026, each reconciled to its printed totals to the cent; two calls' tabulations are not posted. One contract carries lighting: the Midway Road intersection in Anderson County.")
        e.clear(); e.update(fresh)
LS.append(lets_entry(D, 'SC-%d' % (n0 + 1), "From the Apparent Bids file — 6 calls, 29 bids, contract level only until the certified tabulations post."))
Y['lettingsLabel'] = 'Fifteen lettings'
print('SC', len(Y['lettings']), Y['contracts'], Y['contractsRead'], Y['lowBids'], len(Y['lighting']), round(sum(c['l2'] for c in Y['lighting']), 2), sum(l['bids'] for l in Y['lettings']), 'diff', round(diff, 2), 'src', n0)
a = "the Nov 10, 2026 letting is census-level until certification."
assert a in Y['gap']
Y['gap'] = Y['gap'].replace(a, "Nov 10's certified tabulations posted Dec 8 (24 of 26 read; three certified a different bidder list or low than the letting-day file, noted on each); the Dec 8, 2026 letting is at contract level until certification.")
a = "the Nov 10, 2026 letting's notice already lists one lighting system and eighteen 35-ft light standards on an Anderson County intersection job."
assert a in Y['callout']
Y['callout'] = Y['callout'].replace(a, "the Nov 10, 2026 letting's Anderson County intersection job (Midway Road) is now read: eighteen 35-ft light standards at $14,500 each and two lighting electrical system lumps, $423,000 in all.")
tpl = replace_blob(tpl, 'SC_YEAR', Y); tpl = replace_blob(tpl, 'SC_LETS', LS); save_tpl(tpl)
