---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A colour from the flag designer or crest maker joins the map palette

## Context

Flags, crests and the map then share one palette, so every colour in a saved file already resolves, and an undo of the colour stays in the one history.

## Decision

A colour picked in the flag designer or the crest maker is added to the map's palette through `editor.addColour`. There is no colour list of their own.

## Consequences

All the designers share the map palette and its undo history.

## Rejected alternatives

A separate flag-only colour list.
