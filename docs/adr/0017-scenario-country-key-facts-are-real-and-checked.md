---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# Scenario country key facts are real and checked

## Context

Luke wants the scenarios based on real content, not invented content.

## Decision

The bundled scenarios' country key facts (ruler, government, motto, currency, demonym) are real, historical content, checked against a primary or scholarly source. The alignment tool never generates them.

## Consequences

Key facts in the scenarios are sourced.

## Rejected alternatives

Names and mottos from `namegen.js` (invented); leaving key facts blank.
