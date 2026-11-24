---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A country is a Political palette colour with an optional record

## Context

Luke called a country 'aka colour', so no new plane or region is needed; the paint already says where each country is. A stored default name would go stale when the colour changes. Designs and crests are never removed, so an index stays valid.

## Decision

A country is a Political palette colour, stored as the optional header key `countries` (one record per described colour). Its crest and flag are indexes into the map's lists, so a country follows edits to its crest. A blank name shows the colour's own name and is never stored. Stamping a crest into a flag copies it; a country links to it.

## Consequences

A country record can point at a crest or flag, and the index stays valid because designs and crests are never removed.

## Rejected alternatives

A separate country list with its own ids; storing the default name; copying the crest into the country.
