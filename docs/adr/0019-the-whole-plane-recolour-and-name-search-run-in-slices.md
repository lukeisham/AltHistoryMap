---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# The whole-plane recolour and name search run in slices

## Context

Recolouring 4096 x 4096 pixels costs about 95 ms and the name search about 30 ms, so no single frame can hold them inside 16 ms. A slice never leaves a half-drawn state, because each band is uploaded whole.

## Decision

A whole-plane recolour and the name search run in slices across frames, 6 ms of each, so a map appears band by band from the top and its names a little after.

## Consequences

A recolour takes several frames to appear.

## Rejected alternatives

A Web Worker (the planes would have to be copied or shared, and the app is vanilla modules with no build step); one frame that overruns.
