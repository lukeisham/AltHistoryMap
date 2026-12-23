---
type: refactor
app: AltHistoryMap
theme: detailed-world-map
created: 2026-12-23
rows: []
queue_week: ""
---
# AltHistoryMap — detailed-world-map
Purpose: a more detailed and accurate world, with rebuilt scenarios, while every older save opens on the world it was painted on.
Resume here: built and tested, not committed. Scenarios are rebuilt; only Blank world and Rome were looked at, and no polygon was tightened. Commit (layout first) once no other session is working in this repository.

## Notes
- A save holds paint and markers on a 4096 x 4096 grid and no base map, unless it was made in the Sandbox. A replaced `basemap.bin` would move the coast under old paint.
- So the old `basemap.bin` stays for good, and new saves name the newer world in their header.
- The grid stays at 4096 (about 10 km a pixel at the equator). Doubling it means about 336 MB of planes and breaks the save format.

## Tasks
- [x] 1. Save which world a map uses: optional header key for the world version; absent means the old world. Covers recovery copies too — files: app/mapfile.js, app/model.js, app/actions.js, app/recovery.js, app/api.js, app/main.js, guides — done-check: `node --test tests/*.test.js` passes, and compat fixtures open on the old world
- [x] 2. Download the Natural Earth 1:10m land, minor islands, lakes and rivers into build/source/ — files: build/source/ — done-check: SOURCES.md lists them
  - Pre-decision: Luke said yes on 2026-12-23
- [x] 3. Build `basemap2.bin` beside the old file, and choose river and lake ranks from a preview — files: build/build_basemap.py, app/data/ — done-check: Luke approves the preview; `basemap.bin` is unchanged
- [ ] 4. Rebuild the scenarios on the new world and tighten their polygons where the new coast shows gaps — files: build/build_scenarios.py, build/scenarios/, app/data/scenarios/ — done-check: each preview checked; tests pass
- [ ] 5. Run the app: open an old save and each scenario — files: none — done-check: old save looks as before; new map and scenarios look right
