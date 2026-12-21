# AURA.PAPERWEB — The Intelligence Web

Aura.paperweb is the research, documentation, and developer interface for the Aura file ecosystem.

## Quick start

Requires Python 3.11 or newer.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
python -m app.main
~~~

Open the local address reported by the FastHTML development server.

Run checks:

~~~bash
python -m compileall -q app tests
pytest
~~~

## Current release boundary

This branch introduces a FastHTML portal shell, read-only catalogue endpoints, deterministic metadata search, a basic test suite, and a CI workflow. It does not implement workbook execution, quantum simulation, LMLM inference, or arbitrary extension execution. Those capabilities remain future integrations.

The extension catalogue is documentation metadata, not an executable plugin registry. Workbook sheet entries remain provisional until reconciled against an authoritative workbook artifact.

## XLSL

The .xlsl suffix is an Aura application-level format proposal, not a native Microsoft Excel extension. The proposed container specification is in Docs/xlsl-container-v0.1.md. XLSX compatibility requires an independently tested adapter.

## Security

Uploaded workbooks, datasets, notebooks, and extension packages must be treated as untrusted. See Docs/security.md before implementing execution features.

## Project map

- app/ — web application and catalogue.
- static/ — application styles and browser assets.
- extensions/ — existing extension documentation and source artifacts.
- paperweb/ — research and workbook documentation.
- developers/ — existing developer guides.
- Docs/ — architecture, security, and format proposals.
- tests/ — automated regression tests.

Experimental project. Author: Seriki Walter Yakub.
