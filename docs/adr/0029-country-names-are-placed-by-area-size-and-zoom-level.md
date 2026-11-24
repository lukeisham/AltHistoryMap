---
status: accepted
kind: decision
date: 2026-11-17
supersedes: 0028
superseded_by:
---
# Country names are placed by area size and zoom level

## Context

Approved 2026-10-26, narrowing the 2026-10-23 rule. Amended 2026-10-27: the island rule of 2026-10-26 is reversed, so no name is curved; every painted Political colour gets a name at the highest zoom. Far-out maps stop repeating a name, and every area still gets one when zoomed in.

## Decision

A colour's largest area is named from the names level (zoom 2.0 to 2.6). Its other areas are named only from the capitals level (zoom 3.0 to 3.6). No name is curved: an island is an ordinary smaller area, named straight from the capitals level. Names are re-found once after a paint stroke settles, not every frame. Every painted Political colour has a name at the highest zoom; a colour whose areas are all too small for a sampled region is named at 10 pixels from single-pixel zoom. Palette colours that look the same share one name.

## Consequences

Names do not change every frame; they update when a stroke settles.

## Rejected alternatives

A curved name along an island's shore (the 2026-10-26 island rule, reversed); leaving tiny countries nameless at every zoom.
