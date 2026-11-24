---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# Territory is a 4096 x 4096 pixel grid in Mercator

## Context

Luke wants pixel-by-pixel painting at the closest zoom, so territory cannot follow country shapes. 4096 gives about 80 pixels from Rome to Carthage; 2048 is too coarse for cities and 8192 is too heavy.

## Decision

Territory is a 4096 x 4096 pixel grid in Mercator. The base map has coastlines, main rivers and major lakes only, with no country outlines.

## Consequences

Painting is by pixel, so a country's shape is whatever its painted pixels make.

## Rejected alternatives

Equirectangular grid (even pixel area, less familiar look); 8192 x 8192; painting by country or region.
