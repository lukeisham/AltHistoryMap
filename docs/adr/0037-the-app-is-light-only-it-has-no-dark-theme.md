---
status: accepted
kind: exception
date: 2026-11-17
supersedes:
superseded_by:
rule: !HouseStyle ground contract (dark override)
limit: app/tokens.css: light only, with no prefers-color-scheme or data-theme dark blocks
---
# The app is light only; it has no dark theme

## Context

Granted 2026-10-15. Luke does not want dark mode on this app.

## Decision

The app is light only. app/tokens.css has no dark override block (no prefers-color-scheme or data-theme dark block).

## Consequences

The ground contract's dark override does not apply to this app.

## Rejected alternatives

None recorded.
