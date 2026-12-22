# December 2026 data refresh (Build 10.2ac, read Dec 22, 2026)

Everything each agency had posted since the Nov 25 read, brought into the contract record with the tools in
refresh-oct26/, refresh-nov25/ and this folder. Deltas are in `deltas/`; each `scripts/apply_*.py` is a one-time patch.

| State | Letting | Contracts | Low bids | Lighting contracts | Lighting | Status |
|---|---|---|---|---|---|---|
| TN | Dec 4, 2026 | 59 | $201,982,747.59 | 1 | $252,594.00 | 57 awarded, 2 withdrawn |
| TN | Dec 11, 2026 (special) | 1 | $135,950,896.62 | 1 | $4,134,992.79 | awarded |
| AL | Sep 25, 2026 | 17 | $266,128,845.57 | 3 | $3,457,695.82 | awarded (posted tabulation) |
| KY | Nov 19, 2026 (now at item level) | 18 | $29,310,659.09 | 2 | $688,297.55 | 17 awarded, 1 apparent |
| KY | Dec 10, 2026 | 36 | $129,045,605.96 | 1 | $101,384.56 | 35 awarded, 1 apparent |
| SC | Nov 10, 2026 (now at item level, 24 of 26) | 26 | $501,628,938.01 | 1 | $423,000.00 | apparent (SCDOT posts no awards) |
| SC | Dec 8, 2026 | 6 | $83,331,025.82 | not yet priced | — | contract level |
| MS | Nov 24, 2026 (awards and the last tabulation) | 11 | $61,305,960.72 | 1 | $5,730.00 | 10 awarded, 1 not (the lighting one) |
| MS | Dec 1, 2 and 8, 2026 (special) | 3, 4, 1 | $2,834,945.00 | 0 | $0 | 7 awarded; Dec 8 apparent |
| NC | Dec 15, 2026 | 8 | $66,879,899.12 | not yet priced | — | contract level (no bid tabulation posted) |

Territory: 157 → 166 lighting contracts; $88,914,546 → $97,972,511 of lighting.

## State notes
- Tennessee: TDOT moved its letting pages to mytdot.tn.gov (tn.gov/tdot/... now redirects there); file names changed
  (`20261204-apparent-bid-results.pdf`). parse_tdot2.py and tn_emit.py unchanged. The withdrawn calls (017, 049) carry
  `reconciled: null`; verify.js accepts `withdrawn` beside rejected and pending. The older tn.gov links on the Sources page
  were not re-tested.
- Alabama: al_tab_parse.py, then `al_emit_2026-09-25.py` (the Aug 28 emitter with the full Section 751 family list). The emitter
  leaves out Section 756 conduit lines beside lighting, so the three lighting rows were recomputed with
  `accuracy-dec02/scripts/al_reread_751.py` `light_row()`. `accuracy-dec02/data/sweep_ledger.json` family counts were extended
  to the fourteenth letting. Nov 6 and Dec 4, 2026 have Low Bid Sheets only.
- Kentucky: the Nov 19 results file is named `Letting Day Results.pdf`; Dec 10's is `Letting Results.pdf`. ky_biqi_parse.py
  returned no rows on either Bid Item Quantity Index and was not used. 26-1520 (76 poles, 76 LED luminaires) has not re-let.
- South Carolina: info2.scdot.org now redirects to info2.scdot.gov. `sc_apparent.py` (new) reads the Apparent Bids file.
  Three certified tabulations differ from letting day: 1578380 (one bidder dropped), 2376940 (low $31,200 higher),
  5777490 (the letting-day low bidder is not in the certified tabulation; certified low is $1,658,027.64 higher). Each row has a note.
  0776090 and 2974700 have no tabulation posted.
- Mississippi: `ms_tab_parse.py` here reads a column numbered 10 (the Dec 8 call had ten bidders). Proposal 110076301 (Oct 27)
  still has no tabulation. The Dec 8 award list for Nov 24 matches the record's awarded sum to the dollar ($45,034,035.72).
- North Carolina: Item C only. NCDOT posted Notification of Award letters for the Nov 17 contracts (C205222 dated Nov 24, 2026),
  but the December Board record is not in the archive (202612 returns 404), so by the standing rule both lighting contracts stay apparent.
- Arkansas: no letting between Nov 4, 2026 and Jan 20, 2027. Georgia: Bid Express, owner sign-in; not read.

## Freshness
- Re-read Dec 22: every public letting calendar (BX_READ); South Carolina's programme service (unchanged, same three projects);
  Tennessee's QPL (print date Dec 2, 2026) and Kentucky's List of Approved Materials (printed Dec 22, 2026): still no luminaire or pole list.
- Not re-read, shown STALE on the page and listed in verify.js `carried`: Programme for NC, GA, AL, MS, TN, AR; NC product list.
  Alabama's STIP report needs a browser session. TDOT's STIP_Projects service now returns 711 projects with one naming lighting
  (the record's 16 came from the Sep 5 read), so Tennessee needs a full re-read, not a date change.
- Lead, not in the record: NCDOT STIP line HL-0057, "Install overhead street lights", Mount Holly-Huntersville Road to I-85 North ramp,
  construction year 2026. The Sep query matched LIGHTING and so missed "lights".
- Roadways map: the new contracts are not placed on the map lines; each state's "not on the map" count grew.
