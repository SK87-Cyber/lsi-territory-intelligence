# Roadways

The Roadways view on a state page: the agency's own map line for every contract in the record, drawn on a road map
that turns to satellite imagery when zoomed in. Georgia is the first state (Build 10.2v, Nov 29, 2026).

## Files
- `roadways.html` — the map page. It runs in a frame on the state page. `build.py` puts it into the main script as a string.
- `GA.json` — Georgia's lines, district boundaries and route network, as encoded polylines. `build.py` injects it as `ROADWAYS.GA`.
- `tools/` — how `GA.json` was made.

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

## Adding a state
Write `XX.json` in the same shape (`read`, `bounds`, `districts`, `routes`, `projects`) and add an entry to
`ROADWAYS_META` in `template.html`. The Roadways pill appears on that state's page by itself.
