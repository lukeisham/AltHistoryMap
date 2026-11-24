---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A map may carry its own base map

## Context

Luke wants a Sandbox base map saved and reopened like any map. One shared array means the renderer and editor need no change beyond a river-overview reset, and a file without the key opens as before.

## Decision

A map may carry its own base map: the header key `customBase` and a sixth N x N plane after the five named planes. model.replace copies it in place into the one base array and restores the standard base for the next map without one. The format number stays 1.

## Consequences

A map with a custom base opens and saves through the same path as any other map.

## Rejected alternatives

A separate base-map file type (a second Open path); a second base array held by each module; bumping the format number.
