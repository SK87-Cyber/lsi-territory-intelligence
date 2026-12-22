"""Tennessee: lettings of Dec 4 and Dec 11, 2026 into TN_YEAR, TN_LETS and the sources list. Run once from the repo root."""
from lib import *
tpl = load_tpl(); Y = get_blob(tpl, 'TN_YEAR'); LS = get_blob(tpl, 'TN_LETS')
W = 'https://mytdot.tn.gov/wp-content/uploads/'
D4 = J(ROOT + '/refresh-dec22/deltas/TN_delta_2026-12-04.json'); D11 = J(ROOT + '/refresh-dec22/deltas/TN_delta_2026-12-11.json')
for r in D4['all']:
    if r['award'] == 'withdrawn':
        r['county'] = re.sub(r'\s+,', ',', r['county']).replace('Etc.', 'etc.')
        r['note'] = 'CONTRACT WITHDRAWN on the Apparent Bid Results; no bids opened and no Summary of Bids entry'
src = [
 ["TDOT letting of December 4, 2026 — Apparent Bid Results and Summary of Bids", W + "tdot-docs/tdot/construction/2026-bid-lettings/december-4-2026-letting/20261204-apparent-bid-results.pdf",
  "Bid layer: 59 calls, 148 bids, $201,982,747.59 of low bids, equal to TDOT's printed Letting Total; 57 calls in the Summary of Bids, every bidder's rows re-adding to the printed TOTAL CONTRACT; two calls withdrawn. One lighting contract: CN264076, I-40 at Christmasville Road, Madison County, $252,594.00 of Section 714 items — read Dec 22, 2026"],
 ["TDOT Contract Awards for the letting of December 4, 2026", W + "2026/12/20261204_ContractAwards.pdf",
  "Award layer: 57 of 59 calls awarded to the low bidder at the bid amount; calls 017 and 049 withdrawn — read Dec 22, 2026"],
 ["TDOT special letting of December 11, 2026 — Apparent Bid Results and Summary of Bids", W + "2026/12/20261211_SummaryOfBids.pdf",
  "Bid layer: one call, CN264077, U.S. 78 (Lamar Avenue) in Memphis, Shelby County; 2 bids, low $135,950,896.62, equal to the printed Letting Total; both bidders' rows re-add to the printed TOTAL CONTRACT. Section 714 lighting $4,134,992.79: 131 light standards (45 ft), 6 high-mast standards (150 ft), 176 LED luminaires — read Dec 22, 2026"],
 ["TDOT Contract Awards for the special letting of December 11, 2026", W + "2026/12/20261211_ContractAwards.pdf",
  "Award layer: CN264077 awarded to the low bidder at the bid amount — read Dec 22, 2026"]]
tpl, n0 = add_sources(tpl, 'TN', src)
for D, tc, ac in ((D4, n0, n0 + 1), (D11, n0 + 2, n0 + 3)):
    D['letting']['tc'] = 'TN-%d' % tc; D['letting']['ac'] = 'TN-%d' % ac
    for c in D['lighting']:
        c['awardDate'] = None
        c['awardNote'] = "Awarded — %s appears on TDOT's Contract Awards list for the %s letting at the bid amount {TN-%d}." % (c['low'], D['letting']['date'], ac)
    merge(Y, D)
    Y['cites']['tabs'] += ' {TN-%d}' % tc; Y['cites']['awards'] += ' {TN-%d}' % ac
L4, L11 = D4['letting'], D11['letting']
LS.append(lets_entry(D4, 'TN-%d' % n0, "From TDOT's Apparent Bid Results, the Summary of Bids (57 of 59 calls at item level, every bidder's rows summed to the printed TOTAL CONTRACT) and the Contract Awards file — 59 calls, 148 bids, 57 awarded, 2 withdrawn. One contract carries lighting: I-40 at Christmasville Road, Madison County."))
LS.append(lets_entry(D11, 'TN-%d' % (n0 + 2), "Special letting, one call. From TDOT's Apparent Bid Results, Summary of Bids and Contract Awards file — U.S. 78 (Lamar Avenue) in Memphis, 2 bids, awarded. It carries the largest lighting package in the Tennessee record."))
Y['lettingsLabel'] = 'Fourteen lettings'
Y['gap'] = Y['gap'].replace('14 of 412 calls', '16 of 499 calls').replace('(13 ALL BIDS REJECTED,', '(13 ALL BIDS REJECTED, two withdrawn on Dec 4, 2026,')
assert '16 of 499' in Y['gap'] and 'two withdrawn' in Y['gap']
Y['callout'] = Y['callout'].replace(" TDOT builds interstate lighting where", " The Dec 11, 2026 special letting added the largest package in the record: U.S. 78 (Lamar Avenue) in Memphis, $4,134,993 of Section 714 lighting inside a $135,950,897 contract — 131 light standards, 6 high-mast standards and 176 LED luminaires. TDOT builds interstate lighting where")
assert 'Lamar Avenue' in Y['callout']
tpl = replace_blob(tpl, 'TN_YEAR', Y); tpl = replace_blob(tpl, 'TN_LETS', LS); save_tpl(tpl)
print('TN', len(Y['lettings']), Y['contracts'], Y['contractsRead'], Y['lowBids'], len(Y['lighting']), round(sum(c['l2'] for c in Y['lighting']), 2), 'sources from', n0)
# After the merge: every Dec 4 and Dec 11 row carries the parser's reconciliation flag (true for the 58 calls in the
# Summary of Bids, null for the two withdrawn calls), as the earlier lettings' rows do.
