# Pemi Loop conditions dashboard

Static dashboard of recent trail reports, weather and route coverage for the Pemigewasset Loop
(White Mountains, NH). Served by GitHub Pages from `site/` (`index.html` + `data.json`).

Trip-report text comes from [New England Trail Conditions](https://www.newenglandtrailconditions.com/nh/);
each report links to its original post. Weather from [Open-Meteo](https://open-meteo.com/).
Trail geometry from OpenStreetMap contributors.

## How it updates

`.github/workflows/refresh.yml` runs daily (and on demand from the Actions tab):

1. `src/scrape_listing.py` refreshes the report index (`raw/listing.json`), used for the nearby-reports list.
2. `src/refresh.py build` fetches weather, re-routes annotated reports, drops reports older than 30 days,
   and writes `site/data.json`.
3. The result is committed and deployed to Pages.

New on-loop reports are **not** added automatically: each needs a detailed scrape
(`src/scrape_snippet.js`, run in a browser) and a hand annotation in `src/annotations.py`
(route waypoints, traction, water, etc.). Reports without an annotation are left out of the build.

```
python3 -I src/refresh.py known        # stored report ids, for scrape_snippet.js
python3 -I src/refresh.py ingest FILE  # merge browser output into raw/reports.json
python3 -I src/refresh.py todo         # in-window reports lacking an annotation
python3 -I src/refresh.py build        # weather + routing + assemble -> site/data.json
```

Requires Python 3.10+ and `curl`; no third-party packages.
