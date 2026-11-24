---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# A crest is stored as its choices, not its cells

## Context

Choices keep a crest editable and small. A file with no `crests` key, or a crest with no supporter keys, still opens, so older maps need no conversion. The map format number and magic stay as they were.

## Decision

A crest is stored as its choices (shield, division, ordinary, charge, a supporter animal and colour on each side, and five more palette colours) in the optional header key `crests`. Its 58 x 40 cells are worked out when needed. Stamping a crest into a flag copies the cells, and the flag no longer follows the crest. Colour 0 is white, as in a flag. A crest saved without supporters opens with none.

## Consequences

Cells are not stored, so a crest can be edited again; a stamped flag does not change when its crest does.

## Rejected alternatives

Storing the crest's cells (cannot be edited again); a crest that stays linked to the flag it was stamped into.
