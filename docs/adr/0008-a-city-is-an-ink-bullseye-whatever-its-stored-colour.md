---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A city is an ink bullseye whatever its stored colour

## Context

Luke wants cities distinctly cities, not colour-coded to the political layer by default. Symbols and flags stay palette-coloured, so a neutral ring-and-dot mark tells them apart at a glance. Paint never covers rivers, so a river city looks to its neighbours for its colour.

## Decision

A city is drawn as an ink bullseye whatever its stored colour. Its centre dot takes the political colour under it only when the viewer turns on 'Cities by nation'. That setting is a remembered viewer preference and is never saved in the map file.

## Consequences

The map file holds no nation for a city.

## Rejected alternatives

A coloured disc per city (looks like a symbol); storing the nation on each city (goes stale when territory is repainted).
