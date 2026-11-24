---
status: superseded
kind: decision
date: 2026-11-17
supersedes:
superseded_by: 0030
---
# A supporter is drawn from shapes in supporters.js

## Context

Bitmaps could not carry a recognisable lion or stag at this size, and shapes can be tuned numerically. Heads facing the shield would otherwise be hidden behind it.

## Decision

A supporter is drawn from shapes (tapered limbs, ellipses, polygons) in `supporters.js`, rasterised to a 20 x 40 mask facing right; the right-hand animal is its mirror. The shield sits low and central so that animals' heads show above it.

## Consequences

Supporters are tuned as numbers, not drawn by hand.

## Rejected alternatives

Hand-set bitmaps per animal; a separate left and right drawing.
