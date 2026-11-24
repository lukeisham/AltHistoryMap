---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# The app is fully static and published as a public site

## Context

Luke wants it online. It is free to host, needs nothing to run, holds no one else's data, and stays within the vibe-coding rules (SR-2). A map is one self-contained file.

## Decision

The app is fully static, with no server and no accounts, and is published as a public site. Save downloads a map file and Open loads one.

## Consequences

Maps travel as files, not links.

## Rejected alternatives

Shareable links (needs a hosted map store and a new dependency); accounts and cloud saves (heaviest, far outside the rules).
