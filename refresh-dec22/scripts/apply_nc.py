"""North Carolina: the Dec 15, 2026 Central letting at contract level from its Item C (no bid tabulation posted yet).
Run once from the repo root."""
from lib import *
tpl = load_tpl(); Y = get_blob(tpl, 'NC_YEAR')
D = J(ROOT + '/refresh-dec22/deltas/NC_delta_2026-12-15.json'); L = D['letting']
assert not D['lighting'] and not D['shared'] and all(r['cls'] == 'UNKNOWN' for r in D['all'])
src = [["NCDOT Central Letting of December 15, 2026 — letting details page and Item C", "https://connect.ncdot.gov/letting/pages/Central-Letting-Details.aspx?let_type=Central&let_date=2026-12-15%2000:00:00",
  "Contract level: 8 contracts, 42 bids, $66,879,899.12 of low bids, equal to the printed LETTING TOTAL (estimate $77,174,000.00); C205267 (Lee) withdrawn from advertisement. No bid tabulation posted yet, so no contract is read for lighting — read Dec 22, 2026"]]
tpl, n0 = add_sources(tpl, 'NC', src)
assert not any(l.get('date') == L['date'] for l in Y['lettings']); assert len(Y['lettings']) == 19
Y['lettings'].append(L); Y['contracts'] += L['n']; Y['lowBids'] = round(Y['lowBids'] + L['low'], 2)
Y['span'] = Y['span'].split('–')[0].strip() + ' – ' + L['date']
Y['gap'] = ("All twenty Central lettings posted through December 15, 2026 are included. The Dec 15, 2026 letting (8 contracts, $66,879,899) is at contract level "
            "from its Item C until the bid tabulations post, so none of its contracts is read for lighting yet. The two Nov 17, 2026 lighting contracts stay apparent: "
            "the December Board of Transportation record is not in the Board archive yet.")
tpl = replace_blob(tpl, 'NC_YEAR', Y); save_tpl(tpl)
print('NC', len(Y['lettings']), Y['contracts'], Y['contractsRead'], Y['lowBids'], 'src', n0)
