---
status: superseded
kind: decision
date: 2026-11-17
supersedes:
superseded_by: 0024
---
# View mode has three views: Political, Province and Culture

## Context

Political fills every pixel it covers, so culture and provinces could only show as a pattern that hides part of the fill and averages into noise at world view. Fading Political under Culture keeps both readable; Province adds only thin lines, so Political stays at full strength.

## Decision

View mode offers three views: Political, Province and Culture. Culture in Edit mode draws the political colours faded beneath it. Province draws the Political look with a black line wherever its own paint changes.

## Consequences

Political stays at full strength; Province and Culture add only lines and fades.

## Rejected alternatives

Speckle, dot lattice, grid, pinstripe, tint, seam, studs and rim patterns over full-strength Political; combined views.
