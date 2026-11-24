---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# The Sandbox paints cells and smooths them into a base plane

## Context

Smoothing rounds coasts, so Broad is quick yet not blocky, and painting 16 million pixels directly would be too heavy to paint and undo. Luke's wording for the two starts and the toggle left their exact behaviour open; this reading is the simplest that matches it.

## Decision

The Sandbox paints a coarse square of cells (256 a side at Broad, 1024 at Fine), fills any blank area a painted stroke closes in, and makes the base plane by smoothing the cells and thresholding at one half. Detail means that resolution. A saved base map holds only the finished plane, so it is not re-edited in the Sandbox.

## Consequences

A saved Sandbox base map cannot be painted again in the Sandbox.

## Rejected alternatives

Painting the 4096 plane directly; a fractal coast generator; storing the cells in the file to allow re-editing.
