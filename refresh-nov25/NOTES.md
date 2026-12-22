# November 2026 lettings refresh (Builds 10.2k and 10.2l, read Nov 25, 2026)

Lettings added to the record with the refresh-oct26 tools:

| State | Letting | Contracts | Low bids | Lighting contracts | Lighting | Status |
|---|---|---|---|---|---|---|
| NC | Nov 17, 2026 | 11 | $572,426,274.53 | 2 | $6,016,242.00 | apparent (no Board record yet) |
| AR | Nov 4, 2026 | 19 | $196,802,399 | 3 | $3,102,011.51 | awarded (Awards List) |
| KY | Nov 19, 2026 | 18 | $29,310,659.09 | not yet priced | — | census level; item index shows lighting on 26-1133 and 26-1521 |
| TN | Nov 6, 2026 | 27 | $65,750,221.73 | 0 | $0 | awarded |

Tool changes: nc_itemc.py knows seven more bidder cities; nc_delta.py classes generic lighting items (5260/5265/5270) by what the
description names (painted light standard = pole; bridge conduit system, railing, formed opening = infrastructure).
Arkansas job 040904 was bid A+B: the parsed base bids were replaced by the contract amounts printed beside them before emitting.
Tennessee: tn_build.py (new) builds the delta from the Apparent Bid Results, Summary of Bids and Contract Awards; all 27 calls'
item extensions re-add to the printed TOTAL CONTRACT for every bidder.
Citation ids are zero-based positions in a state's sources list.

## Second batch (Build 10.2l)

| State | Letting | Contracts | Low bids | Lighting contracts | Lighting | Status |
|---|---|---|---|---|---|---|
| MS | Oct 27, 2026 | 15 | $347,282,838.00 | 3 | $4,844,880.55 | 14 awarded Nov 10, one rejected; one call has no tabulation posted |
| MS | Nov 24, 2026 | 11 | $61,305,960.72 | 1 | $5,730.00 | apparent; one call has no tabulation posted |
| AL | Aug 28, 2026 | 13 | $33,671,530.16 | 2 | $514,322.27 | awarded (posted tabulation) |
| SC | Nov 10, 2026 | 26 | $499,939,710.37 | not yet priced | — | census level until certified tabulations post |

Mississippi: Sep 22 and Sep 29 awards (Commission action Oct 13) applied. Project 108168301 (I-55, Madison) was rejected at the
Aug 25 letting and awarded on its Oct 27 re-let; its lighting is counted once, on the Oct 27 row (the Aug 25 row stays in `all`).
ms_emit_nov.py: a call with no posted tabulation is carried unread (cls UNKNOWN); a tabulation column with no bidder in the
checked results (irregular bid) is ignored.
Alabama: al_tab_parse.py (new) parses the Tabulation of Bids; all 13 contracts reconcile to the cent for every bidder.
al_emit_2026-08-28.py adds Section 751 (replace/remove roadway luminaire, replace pole wiring) to the lighting rule: first met on
20260828008, a lighting-only contract. Earlier lettings were not re-read for Section 751 items.
Alabama Sep 25 and Nov 6 are on the Low Bid Sheet only (no tabulation posted) and are not in the contract record.

## Pricing history (Build 10.2n, read Nov 28, 2026)
Older lettings read only for the Pricing tab; none of it is in YEAR or in any published total.
- Tennessee: Summary of Bids for Nov 1, Dec 6, Dec 18, 2024 and Feb 7, Mar 21, May 9, Jun 6, Jun 27, Jul 25, 2025. Lighting hardware
  in 11 contracts (Dec 6, Feb 7, Mar 21, May 9, Jun 27). tn_price_history.py keeps 714-08/-09/-14/-71/-74 and 790-70 lines with every
  bidder's unit price; each low bidder's items re-add to the printed total. CNZ028 was bid A+B and is carried at the cost part.
- Mississippi: 19 lettings found by probing the bid archive for Tuesdays to Thursdays, Nov 2024 to Aug 2025 (a letting on another weekday
  would be missed); 122 of 123 tabulations fetched (108634301, Jul 31, 2025, not posted). Five contracts carry lighting hardware.
- Tennessee and Mississippi items are grouped into families in pxFamily() in template.html because their descriptions change job to job.

## Pricing history, second batch (Build 10.2o, read Nov 28, 2026)
- Arkansas: ar_price_history.py over 13 tabulation files (Oct 2024 to Aug 2025); six contracts with lighting hardware. Older files use
  U+2010 hyphens. A+C jobs are carried at the bid amount, not the award-consideration total. Awards not checked.
- North Carolina: nc_price_history.py over 16 central-letting XLS workbooks (Nov 19, 2024 to Aug 19, 2025); two contracts. Unit is column 22.
- South Carolina: sc_tab_parse.py (the Alabama tabulation parser adapted) over 173 certified tabulations posted Dec 2024 to Sep 2025;
  six with a light standard or luminaire line; all reconcile. Lump-sum quantities print as (1); very large unit prices wrap to a second line.
- Noted, not done: SCDOT posted 14 tabulations in November 2026, which should be the October 13, 2026 letting.
- PRICE_HIST.json is the full history as embedded in template.html.

## South Carolina October 13, 2026 at item level (Build 10.2p, read Nov 28, 2026)
14 certified tabulations (posted Nov 9, 2026) parsed with sc_tab_parse.py; all 14 reconcile for every bidder; no 658/665 item.
SC_2026-10-13_item_read.json holds the updated contract rows. 4676540 certified total $24,356,034.26 (apparent $24,357,882.26).

## Build 10.2q (read Nov 28, 2026)
- Kentucky Oct 22, 2026 at item level: ky_ubt_parse.py + ky_emit.py delta on the posted Unit Bid Tabulations; the census rows for that
  letting were replaced (KY_delta_2026-10-22_item.json). 41 of 44 awarded; no lighting-specific item.
- Pricing history: Kentucky from ten older Unit Bid Tabulations (items are description-keyed; bidder price keys are 0-based);
  Alabama from eight older tabulations with al_tab_parse.py. Contracts whose items do not re-add are left out (KY 25-1011, AL 20250530001).
- Georgia: upcoming lettings 26121701 (Dec 17, special, 1 proposal) and 26121801 (Dec 18, 31 proposals) read from Bid Express with the
  owner's free account. Tabulation and award PDFs for Aug 21, Sep 18 and Oct 16, 2026 were downloaded to the owner's computer;
  Nov 20 has none posted yet. Item prices on screen need a paid plan; the PDFs do not.

## Georgia, August 21 to October 16, 2026 (Build 10.2r, read Nov 28, 2026)
Source: the owner's Bid Express downloads (free account): T260821, A260821, T260918 (+S1), A260918 (+S1), T261016, A261016.
gdot_tab_parse.py (the tabulation parser with alternate sections keyed apart and blank alternate bids placed by column) and
gdot_emit.py (Section 680 = lighting, 682 beside it = infrastructure, 682 alone = shared; awards from the announcement and supplements).

| Letting | Tabulated | Low bids | Lighting contracts | Lighting | Awarded |
|---|---|---|---|---|---|
| Aug 21 | 22 | $54,762,662.99 | 3 | $432,547.00 | 22 (two calls withdrawn, not tabulated) |
| Sep 18 | 26 | $64,497,953.64 | 1 | $172,095.00 | 26 (two calls rejected, not tabulated) |
| Oct 16 | 30 | $106,897,801.55 | 2 | $705,004.10 | 30 (one call deferred, not tabulated) |

Georgia's pricing items are now keyed by pay item number, because item descriptions were recorded with and without a trailing unit.

Correction, Build 10.2s: the first run matched only contract numbers of the form B#CBA…; the two B3TIA contracts in the October 16 letting are on the Award Announcement and are awarded. gdot_emit.py now matches any three-letter series.

## Georgia price history and the September 26, 2025 special letting (Build 10.2t, read Nov 29, 2026)
Source: the owner's Bid Express downloads from the Georgia DOT archive (free account).
- Tabulations parsed with gdot_tab_parse.py, all contracts re-add: Nov 22, 2024 (22), Dec 20, 2024 (23), Jan 17, 2025 (8), Feb 21, 2025 supplement (1), Mar 21, 2025 (13), Apr 18, 2025 (17), May 16, 2025 (11).
- Section 680 hardware in nine contracts (Jan 17: Monroe, Newton, Jackson; Mar 21: Dawson/Forsyth, Hall; Apr 18: Newton, Wilkinson; May 16: Barrow, Colquitt/Worth). ga_price_history.py writes them to PRICE_HIST.GA.
- The Feb 21, 2025 main tabulation (12 contracts, 274 pages) has no text layer that reads (Type 3 fonts). Read with tesseract; no 680 pay item appears, so nothing was needed from it. It was not parsed or re-added.
- The May 30, 2025 special letting (SR 316 interchange, Gwinnett, low bid $127,934,000) has no attachments on Bid Express.
- Sep 26, 2025 special letting: 2 contracts, 4 bids, $361,086,472.00 low, both awarded Oct 3, 2025; no Section 680; Section 682 conduit and pull boxes ($4,931,679.00 and $2,456,086.75) carried as shared. The joint-venture bidder name is written out in full.
- gdot_emit.py: a low bidder's name that wraps to a second line on the Award Announcement is now matched.

## 2027 letting calendars and the Pricing tab inflation switch (Build 10.2u, Nov 29, 2026)
Calendars read at the agencies' own pages:
- NCDOT 2027 PS&E and Central Letting Timelines: Feb 16, Mar 16, Apr 20, May 18, Jun 15, Jul 20, Aug 17, Sep 21, Oct 19, Nov 16, Dec 21, 2027 (Jan 18, 2028). Dec 15, 2026 and Jan 19, 2027 were already on file.
- SCDOT PCDM-15 (federal fiscal year 2027): Dec 8, 2026; Jan 12, Feb 9, Mar 9, Apr 13, May 11, Jun 8, Aug 10, Sep 14, Oct 12, Nov 9, 2027. No July letting. The memo's table gives day and month only; every date is a second Tuesday.
- ALDOT Tentative Letting Schedule 2025-2027: Jan 29, Feb 26, Mar 26, Apr 30, May 28, Jun 25, Jul 30, Aug 27, Sep 24, Nov 5, Dec 3, 2027. Tentative; confirmed about four weeks ahead.
- KYTC Letting Schedule: Jan 28, Feb 18, Mar 18, Apr 22, May 20, Jun 24, Jul 22, Aug 19, Sep 23, Oct 21, Nov 18, Dec 9, 2027.
- TDOT and ARDOT 2027 schedules were already on file and match the agencies' pages.
- MDOT: 2026 calendar only; Dec 1, 2 and 8, 2026 are special lettings. No 2027 calendar posted. verify.js no longer requires a future letting for Mississippi (as for Georgia).
- GDOT: Bid Express only (Dec 17 and 18, 2026).

Inflation switch (PX_PPI, pxFactor in template.html): BLS PPI by commodity, not seasonally adjusted, 1982 = 100, read from FRED.
- WPU108303, commercial, institutional and industrial electric lighting fixtures: Nov 2024 254.183, Sep 2026 274.551 (table updated Oct 15, 2026).
- WPU107405, fabricated structural metal: Nov 2024 332.466, Sep 2026 380.544, Oct 2026 390.160 (table updated Nov 13, 2026).
Base month September 2026, the last month both series have. Each table was read twice and the two reads agree.
To refresh: re-read both FRED tables, extend the month maps, and move `base` to the latest month both series have.


## Build 10.2w — Roadways markers and smoothing (Nov 29, 2026)

- Marker position: `onRoad(parts)` in `roadways/roadways.html` places each lighting job's marker at the midpoint along the longest part of its own line. The earlier bounding-box centre left 10 of 42 Georgia markers more than 0.1 mile off their line (largest 2.8 miles).
- Legend row added to say the marker is a locator, sized by lighting dollars, and is not the lights.
- Smoothing: tiles for the destination are requested before a flight; panes cross-fade (CSS opacity) rather than switch; `vector-effect:non-scaling-stroke`; SVG renderers are reset at most every 60 ms in flight; flight time follows path length (1.1–3.2 s); resize refits with animation.
- Wording on the map page now takes the agency, unit name and id label from the payload, ready for other states.
- No record figure changes; verify gate extended to require the on-road marker.


## Build 10.2x — Roadways in five more states (Nov 29, 2026)

- Sources found and joined (all public, no account): TDOT Projects Public Viewer (`CONTRACT_ID`), NCDOT STIP map (`TIP`, lines and points), SCDOT programmed projects (`ProjectID`, three layers, last updated June 12, 2025), ARDOT STIP 2025-2028 (`Job_No` inside the layer's popup text, lines and points), ALDOT GeoGIS projects (`PROJECT_CODE`, lines flagged with a location error left out).
- Join results: TN 123/439 (lighting 20/26), NC 8/9 lighting, SC 60/312 (lighting 11/13), AR 42/231 with 21 as points (lighting 10/15), AL 137/246 (lighting 3/14). County agreement 121/121, 8/8, 59/59, 42/42, 137/137 (contracts with one testable county); every drawn lighting job falls in the district the record gives.
- Not joined: TN lighting CN261064 and CN263009 are on TDOT's layer with no geometry; CN262007, CN263056, CNZ303, CNZ903 are not on it. AL: 11 of 14 lighting project numbers are not on the GeoGIS layer (checked by exact number; nine of them also by route and agreement number). NC C205187 has no STIP number in the record.
- Outlines: Census TIGERweb counties dissolved by `TERRITORIES` / `NC_DIVISIONS`. Road network: NTAD National Highway System, grouped by posted route; Interstate labels from the layer's own signing.
- Map page: jobs an agency maps as a point are drawn as a ring; lighting contracts off the agency's map are listed greyed under the drawn ones; Alabama's regions show by name.
- Kentucky: KYTC Active Highway Plan layers are keyed by district-item number; the record holds federal and state project numbers, so no join. Mississippi: MDOT PATH project map carries no project numbers in its page; no REST layer found.
- Tools added: `roadways/tools/pull_common.py`, `pull_state_projects.py`, `process_state.py`.


## Build 10.2y — Roadways in Kentucky (Nov 29, 2026)

- Read: KYTC Notice to Contractors for the fifteen lettings Sep 25, 2025 to Nov 19, 2026 (every part and revision each letting page links). 511 contract IDs printed; all 469 contracts in the record are among them. 196 record contracts print a Highway Plan item number ("SYP NO."); 47 distinct bridge numbers printed.
- KYTC Active Highway Plan map (awarded, current, previous plan layers): 86 of the 196 contracts have a line. Many item numbers are not on the plan map at all (safety and bridge-programme items).
- Method, one project at a time (`roadways/tools/ky_build.py`): road project = milepoint cut on the measured road network, else plan line; bridge project = bridge number in the bridge inventory, else plan line. Plan lines only from the current plan or the latest earlier plan year, and only when KYTC files the line under the project's county.
- Why bridges do not use milepoints: contract 25-5397 (Hickman, US 51, bridge 053B00029N) prints MP 9.813 to 9.940 while the bridge inventory and the plan line put the bridge at MP 2.399; contract 25-5398 (McCreary, bridge 074C00020N) prints CR 1127 MP 0.00 while the inventory and plan line put it on CR 1190 at MP 2.723. Two of 26 checkable bridge projects.
- Why plan lines are county-checked and latest-year only: item 04-80350.00 printed under contract 26-5416 (Green County, KY 61, bridge 044B00008N) is a Washington County bridge on the plan map; item 02-10135.00 carries a stale Webster County line 15 miles from the bridge in the previous-plan layer.
- Parser guard: the route must sit in brackets right after the road name or open the text; "PW" parkway numbers are looked up by number. (An early pass read a cross-road, KY 1682, as the route of the Breathitt Parkway contract; caught by the check against the plan line.)
- Result: 412 of 469 drawn (389 in full, 23 in part); lighting 25 of 28. Not placed: 26-1117 (Warren, US 31W/KY 240 roundabout: no milepoints, item not on the plan map), 26-1126 and 26-1127 (I-75 rest area truck parking: no milepoints, items not on the plan map).
- Rejected rather than drawn: 15 projects whose cut length did not agree with the printed distance; 23 bridge projects with no bridge number in the inventory and no plan line; 16 contracts printed with no single county ("VARIOUS").
- Mississippi remains unmapped.

## Build 10.2z, Dec 2, 2026: accuracy pass (scripts and data in accuracy-dec02/)
- Alabama re-read. Fetch the thirteen tabulations (URLs are the AL tabulation sources in the template), `pdftotext -layout`, then
  `python3 -I refresh-nov25/scripts/al_tab_parse.py txt/<l...>.txt parsed/<l...>.json` for each and
  `python3 -I accuracy-dec02/scripts/al_reread_751.py parsed AL_YEAR.cur.json AL_YEAR.new.json accuracy-dec02/data/AL_reread_report.json`.
  Gates: every contract re-adds to the printed Contract Total; quantity x unit = printed extension on every lighting line; a contract with no new line must reproduce its published row.
- Parser fixes in al_tab_parse.py: item code "999 000" (Trainee Hours At 80 Cents Per Hour) and "Counties:" for multi-county contracts. Before the fix 17 contracts were skipped and 13 failed to add up, always by the trainee line.
- Section 751 families: D infrastructure, K luminaire (hardware), G/I/J/L/M/N work. 751M lump sums are removal work, so "work", not the 750Z "lump" bucket.
- 756A conduit beside a 750/751 item is counted (as in the year read). The Aug 28 emit skipped it; 20260828030 regains two lines.
- Ruled out, with reasons in accuracy-dec02/data/sweep_ledger.json: 730N luminaire extension assembly (19 contracts, 5 with no lighting item at all), 740K temporary area lighting, 519A navigation lighting system.
- `python3 -I accuracy-dec02/scripts/apply_template.py AL_YEAR.new.json AL_hist_new.json sweep.json` writes the template and the ledger. It is a one-time patch; it asserts on the old text.
- `python3 -I accuracy-dec02/scripts/hist_line_check.py refresh-nov25/deltas/PRICE_HIST.json accuracy-dec02/data/hist_line_check.json ST=<dir> ...` is the line check for the older Pricing-only contracts.
- verify.js constants moved: ladder let total 87974619 -> 88619739; $50k floor keeps 135 -> 136 (Tuscaloosa 20250725029 crossed $50,000).
- Open: Georgia B1CBA2502084-0 needs the Jun 13, 2025 tabulation (Bid Express, sign-in). Kentucky 26-4109 to confirm against the Mar 26, 2026 Unit Bid Tabulations. Document-level sweeps for the other seven states. Other states' price histories were not re-run for contracts dropped by a failed add-up.
- ALDOT had not posted tabulations for Sep 25 or Nov 6, 2026 as of Dec 2 (both addresses return 404).

## Build 10.2aa, Dec 2, 2026: document sweep, Arkansas, Tennessee, Kentucky (scripts and data in accuracy-dec02/)
- Arkansas: fetch the twenty Bid Tabulation Summaries from media.ark.org/ardot (AM and PM files per letting; Oct 2025 and Aug 2026 are single files), `pdftotext -layout` into one directory, then
  `python3 -I accuracy-dec02/scripts/doc_sweep.py <dir> --json accuracy-dec02/data/ar_sweep.json` and
  `python3 -I accuracy-dec02/scripts/apply_sweep.py AR accuracy-dec02/data/ar_sweep.json`. The second is a one-time patch; it asserts a line is not already on record.
- The sweep reads names, and every 714-series line whatever its name. Special-provision numbers 904999 and 905504 to 905506 are LED roadway illumination poles ("assembly"); 714732 submersible luminaire is "luminaire" and leaves the dictionary's false-friend list.
- verify.js constants moved: ladder let total 88619739 -> 88907226; $50k floor keeps 136 -> 137 (Benton 090433 crossed $50,000). New gate: every line the ledger says was added is on record at the printed price, and no ruled-out line is.
- Build numbers may carry two letters (build.py, verify.js).
- This build was rebuilt after the first session's workspace was lost. Arkansas was swept again and matched. Tennessee and Kentucky are restated from the sweep record (tn.gov refuses requests from this environment). The first build's correction of the Tennessee Jan 9, 2026 Summary of Bids link was not recoverable and is open.

## Build 10.2ab, Dec 2, 2026: document sweep, Mississippi, South Carolina
- South Carolina: `python3 -I accuracy-dec02/scripts/apply_sweep.py SC accuracy-dec02/data/sc_sweep.json` adds line 0970 (6888165) to contract 2669121 and moves the contract into the lighting list. The line and both bidders' prices are from info2.scdot.org/bidtabs/BidTabsDocuments/2669121.pdf.
- verify.js constants moved: ladder let total 88907226 -> 88914546; lighting contracts 156 -> 157; South Carolina lighting 13 -> 14; award queue 18 -> 19 (South Carolina 13 -> 14, every one apparent). Roadways: South Carolina lighting contracts drawn 11 -> 12 (2669121 was already on the map as a road job).
- Rebuilt after the first session's workspace was lost. Mississippi and the South Carolina exclusions are restated from the sweep record, not run again.
