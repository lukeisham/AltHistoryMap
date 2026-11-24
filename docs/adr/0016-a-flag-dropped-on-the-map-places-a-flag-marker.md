---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A flag dropped on the map places a flag marker

## Context

Changing the map drop would break what dragging a flag already means. The 300 ms wait lets the first click of a double-click (zoom) pass without opening a pop-up.

## Decision

A flag dropped on the map still places a flag marker. A flag reaches a country from a colour swatch or the Key Facts pop-up. A click on land in View mode opens the pop-up only after 300 ms.

## Consequences

A flag dropped on land does not assign itself to the country.

## Rejected alternatives

A flag dropped on land assigning it; opening the pop-up on the first click.
