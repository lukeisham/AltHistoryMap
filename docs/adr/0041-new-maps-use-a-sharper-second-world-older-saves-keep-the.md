---
status: accepted
kind: decision
date: 2026-12-23
supersedes:
superseded_by:
---
# New maps use a sharper second world; older saves keep the first

## Context

Luke asked for a more detailed and accurate world, with updated scenarios, while older saved games can still be played.

## Decision

basemap2.bin (Natural Earth 1:10m) is used by new maps and every scenario. basemap.bin stays, and a save that names no world opens on it. New saves name world 2 in their header. The grid stays 4096.

## Consequences

The app loads both base maps. An older copy of the app would open a world-2 save over the first world.

## Rejected alternatives

None.
