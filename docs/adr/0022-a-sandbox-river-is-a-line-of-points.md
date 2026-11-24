---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A Sandbox river is a line of points

## Context

A river painted as cells would be 16 plane pixels wide at Broad detail and 4 at Fine, so its width would follow the detail setting. A line stays thin at either. Land plus river is what the standard base map holds, so painting and fills treat a drawn river as they treat a real one.

## Decision

A Sandbox river is a line of points in cell coordinates, kept apart from the painted cells. toBase stamps it onto the N x N plane at a fixed width (narrow 2, wide 4 pixels) and sets the river bit only on land pixels, which stay land. The eraser drops the points under it, so a river splits in two.

## Consequences

River width does not depend on the detail setting.

## Rejected alternatives

Painting rivers as cells; a river that also runs over the sea; an eraser that removes a whole river at a touch.
