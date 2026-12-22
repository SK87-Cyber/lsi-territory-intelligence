"""Alabama: the Sep 25, 2026 letting from ALDOT's posted Tabulation of Bids. Run once from the repo root."""
from lib import *
tpl = load_tpl(); Y = get_blob(tpl, 'AL_YEAR'); LS = get_blob(tpl, 'AL_LETS')
D = J(ROOT + '/refresh-dec22/deltas/AL_delta_2026-09-25.json')
src = [["ALDOT Tabulation of Bids — letting of September 25, 2026", "https://alletting.aldot.gov/DW_Pages/Bid_Tabs/bidtab_pdf/lsep2526.pdf",
  "Bid and award layer: 17 contracts, 53 bids, $266,128,845.57 of low bids; every bidder's item extensions re-add to the printed total to the cent. Three contracts carry Section 750/751 lighting: 20260925002 (Tuscaloosa, SR-6 (US-82) bridge replacement; 6 high mast and 72 roadway luminaire assemblies, $2,901,168.29), 20260925004 (Shelby, Buck Creek trail; junction boxes, conduit and conductor, $363,218.46) and 20260925023 (Baldwin, I-10 widening; 9 roadway luminaire assemblies and 14 replacement luminaires, $193,309.07). The November 6 and December 4, 2026 lettings have no tabulation posted — read Dec 22, 2026"]]
tpl, n0 = add_sources(tpl, 'AL', src)
L = D['letting']; L['tc'] = L['ac'] = 'AL-%d' % n0; L.pop('citeNote', None)
for c in D['lighting']:
    c['awardDate'] = None
    c['awardNote'] = "Awarded — the contract appears in ALDOT's posted Tabulation of Bids for the September 25, 2026 letting {AL-%d}, and ALDOT's bid-tab index states that tabulations are not released for projects not awarded {AL-31}." % n0
merge(Y, D)
LS.append(lets_entry(D, 'AL-%d' % n0, "From ALDOT's Tabulation of Bids — 17 contracts, 53 bids, every bidder's items re-added to the printed total; presence in the tabulation is the award."))
Y['lettingsLabel'] = 'Fourteen lettings'
a = 'The Sep 25 and Nov 6, 2026 lettings are bid-opened with no tabulation posted as of December 2, 2026'
assert a in Y['gap']
Y['gap'] = Y['gap'].replace(a, 'The Sep 25, 2026 tabulation was read in December: 17 contracts, three carrying lighting, the largest inside the SR-6 (US-82) bridge replacement in Tuscaloosa County ($2,901,168 of lighting; 6 high mast and 72 roadway luminaire assemblies). The Nov 6 and Dec 4, 2026 lettings are bid-opened with no tabulation posted as of December 22, 2026')
a = 'were read across all thirteen lettings on December 2, 2026'
assert a in Y['callout']; Y['callout'] = Y['callout'].replace(a, 'were read across the thirteen lettings then on record on December 2, 2026')
tpl = replace_blob(tpl, 'AL_YEAR', Y); tpl = replace_blob(tpl, 'AL_LETS', LS); save_tpl(tpl)
print('AL', len(Y['lettings']), Y['contracts'], Y['contractsRead'], Y['lowBids'], len(Y['lighting']), round(sum(c['l2'] for c in Y['lighting']), 2), sum(l['bids'] for l in Y['lettings']), 'src', n0)

# The emitter leaves out Section 756 conduit lines beside lighting; the three Sep 25 lighting rows were then recomputed with
# accuracy-dec02/scripts/al_reread_751.py light_row() (the Build 10.2z rule), which is what the delta file and the record hold.
