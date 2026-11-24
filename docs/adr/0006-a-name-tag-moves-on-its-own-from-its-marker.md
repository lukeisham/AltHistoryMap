---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A name tag moves on its own from its marker

## Context

Luke wants symbols and cities placed with or without a name tag, and wants tags dragged apart from their markers. Screen pixels keep a tag beside its marker at every zoom; a name that cannot be empty would force a tag.

## Decision

A name tag is part of a marker but moves on its own: `tagDx` and `tagDy` are screen-pixel offsets from the default spot. An empty name means no tag.

## Consequences

A tag keeps the same screen distance from its marker at every zoom.

## Rejected alternatives

A tag offset in grid pixels (drifts away when zoomed); a separate 'show name' flag (a hidden name nobody can see).
