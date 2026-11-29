# Roadways

The Roadways view on a state page: the agency's own map line for every contract in the record, drawn on a road map
that turns to satellite imagery when zoomed in. Georgia was the first state (Build 10.2v, Nov 29, 2026); five more followed in Build 10.2x.

## Files
- `roadways.html` — the map page. It runs in a frame on the state page. `build.py` puts it into the main script as a string.
- `GA.json`, `TN.json`, `NC.json`, `SC.json`, `AR.json`, `AL.json` — each state's lines, outlines and route network, as encoded polylines. `build.py` injects them as `ROADWAYS.<ST>`.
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

Not yet mapped: Kentucky (KYTC's public map is keyed by Highway Plan item number, which the bid tabulations do not print)
and Mississippi (no public MDOT layer keyed by project number was found).

## Adding a state
Write `XX.json` in the same shape (`read`, `bounds`, `districts`, `routes`, `projects`; a project may carry `p`, a list
of points, where the agency maps a job as a point) and add an entry to `ROADWAYS_META` in `template.html`. The Roadways
pill appears on that state's page by itself.
