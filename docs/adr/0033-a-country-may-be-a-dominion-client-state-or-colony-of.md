---
status: superseded
kind: decision
date: 2026-11-17
supersedes:
superseded_by: 0034
---
# A country may be a Dominion, Client State or Colony of another colour

## Context

Approved 2026-10-26. Reversed on 2026-10-31 (ADR 0034) for how the relation is chosen and how it is shown.

## Decision

A country may be a Dominion, Client State or Colony of another colour. It is stored as optional `relation` and `overlord` keys on its record, and is shown on the Political and Province looks as its colour mixed 25%, 45% or 65% toward the overlord's colour. The palette and the paint are never changed, so None restores the colour. Old maps hold neither key and open unchanged.

## Consequences

Old maps open unchanged.

## Rejected alternatives

None recorded.
