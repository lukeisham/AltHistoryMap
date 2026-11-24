---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# The flag grid is 120 x 80 cells

## Context

Luke wants room for a whole coat of arms on a flag. A whole-number scale lets every old flag open exactly, each old cell becoming a 5 x 5 square, so no map or scenario needs converting by hand. The map format number stays 1.

## Decision

The flag grid is 120 x 80 cells, five times the old 24 x 16 in each direction. A flag saved at 24 x 16 is scaled up when the file opens; the app always saves the new size. Scenario sources still draw flags on 24 x 16 rows, and the builder scales them.

## Consequences

Saved flags are always written at 120 x 80.

## Rejected alternatives

A format bump with a converter (every older copy of the app would refuse new maps); keeping 24 x 16 and shrinking crests.
