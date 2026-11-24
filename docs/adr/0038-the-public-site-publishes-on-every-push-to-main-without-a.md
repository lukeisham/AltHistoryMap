---
status: accepted
kind: exception
date: 2026-11-17
supersedes:
superseded_by:
rule: !AppDevelopment Phase 5 second confirmation (!Checkpoint publish gate)
limit: .github/workflows/publish-althistorymap.yml: each push to main that changes this app, to the one public repo, after both test suites pass; issues.md never copied
---
# The public site publishes on every push to main without a second confirmation

## Context

Granted 2026-10-19. Luke wants the live sites to follow every push.

## Decision

Every push to main that changes AltHistoryMap publishes the app to the public repo lukeisham/AltHistoryMap without a further yes, once both test suites pass. issues.md is never copied.

## Consequences

The live sites follow each push; only that one repo is affected.

## Rejected alternatives

A second confirmation before each publish.
