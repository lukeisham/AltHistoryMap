---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A capital is a city that stands for its nation

## Context

Luke wants a capital to belong to its nation: repainting the land around it ends the claim without a separate step. Reading the colour once means repainting a neighbour does not matter, only losing the whole surround.

## Decision

A capital is a city with `capital` and `nation` set. `nation` is the political colour it stands for, read when it was made a capital. It turns back into a city when its own pixel and all four sides have lost that colour. The change is part of the edit that caused it, so undo restores it.

## Consequences

A capital's claim ends when its surround is repainted, with no separate step.

## Rejected alternatives

A capital that never reverts; a check against the whole nation's area.
