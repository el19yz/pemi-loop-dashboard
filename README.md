# Pemi Loop conditions dashboard

Static dashboard of recent trail reports, weather and route coverage for the Pemigewasset Loop
(White Mountains, NH). Live at https://el19yz.github.io/pemi-loop-dashboard/ (GitHub Pages, serving `site/`: `index.html` and `data.json`).

Trip-report text comes from [New England Trail Conditions](https://www.newenglandtrailconditions.com/nh/);
each report links to its original post. Weather from [Open-Meteo](https://open-meteo.com/).
Trail geometry from OpenStreetMap contributors.

## How it updates

`.github/workflows/refresh.yml` runs daily at 11:00 UTC, on every push, and on demand (the site's
**Refresh** button opens the workflow page; click **Run workflow**):

1. `src/scrape.py` fetches the report index and the full text of new loop-area reports
   (Python port of `src/scrape_snippet.js`; e-mail addresses are not stored).
2. `src/auto_annotate.py` annotates new reports. Keyword rules handle the clear cases (peaks and
   trailheads recognised, no negated or conflicting gear statements, route fits the trail graph).
   The rest get a rough keyword pass (unknown peaks skipped, trailhead guessed, gear read from the
   report's structured fields, shortest maintained-trail path if the listed trails don't route),
   shown with an "auto-annotated (rough)" tag; reports with no loop peaks are excluded. The workflow
   runs with `--no-llm`; the optional Claude Haiku step (see the comment in `refresh.yml`) is off. Results: `raw/annotations_auto.json`.
   Hand annotations in `src/annotations.py` always take precedence.
3. `src/refresh.py build` fetches weather, routes reports, drops reports older than 30 days, and
   writes `site/data.json`, which is committed and deployed to Pages.

Automatic annotations are marked "auto-annotated" in the map tooltip and are not reviewed.

Manual commands:

```
python3 -I src/scrape.py
python3 -I src/auto_annotate.py [--no-llm]
python3 -I src/refresh.py todo     # in-window reports with no annotation
python3 -I src/refresh.py build
```

Requires Python 3.10+ and `curl`; `anthropic` only for the Claude step.
