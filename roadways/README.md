# Roadways

The Roadways view on a state page: the agency's own map line for every contract in the record, drawn on a road map
that turns to satellite imagery when zoomed in. Georgia was the first state (Build 10.2v, Nov 29, 2026); five more followed in Build 10.2x and Kentucky in Build 10.2y.

## Files
- `roadways.html` — the map page. It runs in a frame on the state page. `build.py` puts it into the main script as a string.
- `GA.json`, `TN.json`, `NC.json`, `SC.json`, `AR.json`, `AL.json`, `KY.json` — each state's lines, outlines and route network, as encoded polylines. `build.py` injects them as `ROADWAYS.<ST>`.
- `tools/` — how the files were made.

Contract details (description, letting date, contractor, dollars, district) are not stored here. The page reads them
from the contract record at the moment the map opens, so the map can never disagree with the rest of the site.

## Rebuilding Georgia after new lettings are read
From an empty work folder:

    python3 -I <repo>/roadways/tools/pull_projects.py <repo>/template.html
    python3 -I <repo>/roadways/tools/pull_layers.py
    python3 -I <repo>/roadways/tools/process.py . <repo>/roadways/GA.json

Then `npm run build`. The build checks that every contract has a line or is one GDOT maps only as a box around the
state, that every lighting contract is drawn, and that lighting jobs fall inside the district the record gives.

## Sources (all public, no account)
- Project lines: GDOT project map service, Projects layer (GeoPI). GDOT places each project from its route and milepoint references.
- Districts: GDOT Boundaries, GDOT Districts layer. Road map: GDOT State Route Network.
- District Engineers: GDOT organizational chart, effective August 1, 2026. Names live in `GEO.GA`; `ROADWAYS_META.GA.engineers` is the check copy.
- Imagery: USGS The National Map (cached tiles to level 16; USGS and USDA aerial photography on request closer in). Loaded by the reader's browser.
- Map library: Leaflet 1.9.4 from jsDelivr or unpkg, checked against its published hash.

## What a line is, and is not
A line is the project limit as GDOT maps it. The lighting sits somewhere within it. Twelve Georgia contracts are for
work at various locations statewide; GDOT maps those as a box around the state, and they are not drawn.

## The other states (Build 10.2x, Nov 29, 2026)
Tennessee, North Carolina, South Carolina, Arkansas and Alabama. Outside Georgia an agency's public map holds only part
of the record, so the map draws what the agency maps and counts the rest. Nothing is placed by name or description: a
contract matches on the number the agency itself prints, or it is not drawn.

| State | Agency layer | Matched on | Drawn | Lighting drawn |
|---|---|---|---|---|
| TN | TDOT Projects Public Viewer | contract number | 123 of 439 | 20 of 26 |
| NC | NCDOT STIP map | STIP number | 8 of 9 (the record lists lighting contracts only) | 8 of 9 |
| SC | SCDOT programmed projects (layers last updated June 12, 2025) | project ID | 60 of 312 | 11 of 13 |
| AR | ARDOT STIP 2025-2028 map | job number | 42 of 231 (21 as points) | 10 of 15 |
| AL | ALDOT GeoGIS projects | project number | 137 of 246 | 3 of 14 |

Every matched line or point falls in the county the record gives (checked for all five states).
Lighting contracts the agency's map does not hold are listed beside the map, greyed, and never placed on it.

District, division and region outlines are Census county boundaries grouped by the county lists the site already
holds (`TERRITORIES`, `NC_DIVISIONS`). The road network is the National Highway System from USDOT. Leaders are the
names already in `GEO`.

Rebuilding one of these states, from a work folder that holds `<ST>_YEAR.json` (the state's year record copied out of
`template.html`) and `territories.json` (the county lists):

    python3 -I <repo>/roadways/tools/pull_common.py <work> <ST>
    python3 -I <repo>/roadways/tools/pull_state_projects.py <work> <ST>
    python3 -I <repo>/roadways/tools/process_state.py <work> <ST> <repo>/roadways/<ST>.json <read date>

`process_state.py` needs the `shapely` package. Then update the state's expected counts in the Roadways gate in `verify.js`.

Not yet mapped: Mississippi (no public MDOT layer keyed by project number was found).

## Kentucky (Build 10.2y, Nov 29, 2026)
KYTC's public project map is keyed by Highway Plan item number and holds only part of what is let (86 of the 469
contracts). So Kentucky is placed from what KYTC prints in its Notice to Contractors, one project at a time. A notice
prints each project with its county, route and two milepoints, and where it has one, a Highway Plan item number and a
bridge number. Three KYTC layers turn those into geometry:

- **Milepoints** on KYTC's measured road network. The line is cut between the two printed milepoints and kept only when
  its length agrees with the distance the notice prints and the state project number names the same county, route and
  mile range.
- **Bridge number** in KYTC's bridge inventory, for bridge projects. The notices' milepoints are not used for bridges:
  in 2 of the 26 bridge projects that could be checked they sat miles from the bridge, and the inventory sided with
  KYTC's plan line both times.
- **Highway Plan item** on KYTC's plan map, where a project prints no usable milepoints or bridge number. The line is
  taken from the current plan, else the latest earlier one, and only when KYTC files it under the same county.

A road project uses its milepoints, else its plan line. A bridge project uses its bridge number, else its plan line.
Nothing is placed from a road name or a description.

Result: 412 of 469 contracts drawn (389 in full, 23 in part); 25 of 28 lighting contracts. Contracts use milepoints (334),
a bridge number (26) and a plan item (56). Checks: on road projects with both a plan line and printed milepoints, the plan
line lies on the milepoint cut in 15 of 16 (the other is 0.18 mile off); the drawn geometry falls in the record's county on
406 of 407 contracts (the exception is a two-county contract the record files under one county).

Rebuilding Kentucky, from a work folder that holds `KY_YEAR.json`, `territories.json` and the county table:

    python3 -I <repo>/roadways/tools/ky_fetch_notices.py <work> <letting dates>
    python3 -I <repo>/roadways/tools/ky_parse_notices.py <work> <work>/ky_ntc.json
    python3 -I <repo>/roadways/tools/ky_pull_plan.py <work>/ky_ntc.json <work>/KY_YEAR.json <work>/ky_plan.json
    python3 -I <repo>/roadways/tools/ky_build.py <work>/ky_ntc.json <work>/KY_YEAR.json <work>/ky_plan_raw.json <work>/ky_counties_tbl.json <work>/ky_projects.json
    python3 -I <repo>/roadways/tools/pull_common.py <work> KY
    python3 -I <repo>/roadways/tools/process_state.py <work> KY <repo>/roadways/KY.json <read date>

## Adding a state
Write `XX.json` in the same shape (`read`, `bounds`, `districts`, `routes`, `projects`; a project may carry `p`, a list
of points, where the agency maps a job as a point) and add an entry to `ROADWAYS_META` in `template.html`. The Roadways
pill appears on that state's page by itself.
