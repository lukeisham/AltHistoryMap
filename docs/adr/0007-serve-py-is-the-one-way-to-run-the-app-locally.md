---
status: accepted
kind: decision
date: 2026-11-17
supersedes:
superseded_by:
---
# serve.py is the one way to run the app locally

## Context

The app cannot run from file:// because it uses module scripts, so a local copy needs a server; Python 3 is on Luke's Macs. The supervisor and Home tile depend on port 8801, so only an interactive run may move. Visitors use the live site, so there is no Windows launcher and no download route.

## Decision

serve.py is the one way to run the app locally, for Luke only. The public site is the app/ folder on GitHub Pages and needs no server. In a terminal serve.py opens the browser and steps to the next free port; with no terminal (supervisor) it opens nothing and keeps port 8801. It sends a strict Content-Security-Policy and refuses foreign Host headers.

## Consequences

A local run needs Python 3. Port 8801 stays fixed for the supervisor and the Home tile.

## Rejected alternatives

An Electron or Node wrapper (a dependency); a Windows launcher and download instructions for visitors.
