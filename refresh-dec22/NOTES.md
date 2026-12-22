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
- Not re-read in the first run, then re-read the same day (Build 10.2ad, see "Re-checks" below): Programme for NC, GA, AL, TN, AR; NC product list.
  Mississippi's programme is the one layer still STALE and listed in verify.js `carried`.
- Found in the first run, added in the second: NCDOT STIP line HL-0057, "Install overhead street lights", Mount Holly-Huntersville Road to I-85 North ramp,
  construction year 2026. The Sep query matched LIGHTING and so missed "lights".
- Roadways map: the new contracts are not placed on the map lines; each state's "not on the map" count grew.

## Re-checks (Build 10.2ad, read Dec 22, 2026)
`scripts/apply_rechecks.py`; the reads are in `rechecks/`.
- Correction to the first run's note: Tennessee's service was never down to one lighting project. That query was case-sensitive.
  Asked with UPPER(), the STIP_Projects service returns the same 21 hits as in September and the same 16 kept (15 with a PIN plus
  Hendersonville's streetlight conversion); every estimated cost matches the record. Nothing changed.
- Georgia: Project Hub (loaded Dec 22, 2026). Active projects with GDOT work type "Lighting": 20. Fourteen were on record; six were not
  and are added (0018293 Clayton SR 3/US 19, 0020373 Whitfield I-75 at Carbondale Road, 0020608 Haralson I-20 at SR 100,
  0021859 Bryan I-16 at SR 30/US 280, 0021860 Dooly I-75 at Hawkinsville Road, 0021872 Liberty I-95 at SR 38/US 84). Whether they are
  new since September or were missed then is not known; the September query was not kept. The 2034 lump sum moved into the Construction
  Work Program and the 2037 one moved to Long Range. Georgia pipeline 15 -> 21.
- Alabama: the statewide report opens without a sign-in at cpmsapps.aldot.gov/OfficeEngineer/StipRpts/Hwy/StatewideHwy.pdf
  (found by opening it once in a browser). Print date Dec 22, 2026; 2,062 projects (2,032 in October); al_stip_parse_oct26.py and
  al_stip_emit_oct26.py: same 29 lighting projects, none new, none gone. CRPNU I059 (466) $681,000 -> $539,000; HSIP 0017 (597)
  construction FY 2027 -> FY 2028 and total $11,738,000 -> $2,802,000 as the emitter adds it (the main block now lists only
  preliminary engineering, right of way and utilities; not checked further). The emitter prints a fixed October date; ignore it.
  NH-STPBH I059 (469) now prints with (470) under the Phase 2 description; the record's wording was left as it is.
- North Carolina: STIP map service re-queried; Board minutes of Nov 5, 2026 searched (HS-2414C more construction money; I-2513AC
  municipal agreement, Asheville pays up to $664,304 for betterments that include decorative lighting). HL-0057 added
  (NC 24, Mecklenburg, $1,532,000, construction year 2026). NC pipeline 14 -> 15.
- North Carolina approved products: the application answers a form post (group RWL). Twelve LED lighting entries as before, plus
  NP26-10186, Transpo Industries, Pole-Safe Breakaway Light Pole Support.
- Arkansas: 2025-2028 list (file dated Nov 10, 2025; 458 projects) and the 2027-2030 draft (Jun 2026): unchanged, no lighting project.
  ardot.gov refused this session, so whether a final 2027-2030 STIP has been posted was not checked.
- Mississippi: both Schedule of Proposed Projects pages returned HTTP 500 ("Login failed for user ...", a fault on MDOT's side),
  at about 4:40 pm and again at about 5 pm Eastern. Not re-read.
