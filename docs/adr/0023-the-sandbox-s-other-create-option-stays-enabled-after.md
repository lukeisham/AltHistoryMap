---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# The Sandbox's other create option stays enabled after drawing

## Context

Luke could not switch create mode once anything was drawn. A pressed state needed a cue beyond tint, at no per-frame cost.

## Decision

In the Sandbox the other create option stays enabled after drawing. Its first click warns in the status line; the second starts a new sheet. Toggle buttons get an underline bar and a one-time scale pop (buttons.css).

## Consequences

Switching create mode after drawing takes two clicks.

## Rejected alternatives

A confirm dialog; keeping the option disabled.
