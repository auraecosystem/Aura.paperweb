[![AURA.PAPERWEB CI](https://github.com/auraecosystem/Aura.paperweb/actions/workflows/ci.yml/badge.svg)](https://github.com/auraecosystem/Aura.paperweb/actions/workflows/ci.yml)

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
![datasets](https://chutes.b-cdn.net/QUBUHUB/spaces)
## Current release boundary

This branch introduces a FastHTML portal shell, read-only catalogue endpoints, deterministic metadata search, a basic test suite, and a CI workflow. It does not implement workbook execution, quantum simulation, LMLM inference, or arbitrary extension execution. Those capabilities remain future integrations.

The extension catalogue is documentation metadata, not an executable plugin registry. Workbook sheet entries remain provisional until reconciled against an authoritative workbook artifact.

## Paperweb ecosystem

The wider scientific discovery portal lives in the `aura-paperweb/` subproject of [auraecosystem/Paperweb](https://github.com/auraecosystem/Paperweb). This repository provides the separate FastHTML API and bounded workbook utilities. Their responsibilities, HTTP endpoints, maturity labels, and security boundaries are documented in [Paperweb ecosystem integration](Docs/paperweb-ecosystem-integration.md).

## XLSL

The .xlsl suffix is an Aura application-level format proposal, not a native Microsoft Excel extension. The proposed container specification is in Docs/xlsl-container-v0.1.md. XLSX compatibility is provided by a bounded, read-only adapter and is not a lossless round trip.

## Security

Uploaded workbooks, datasets, notebooks, and extension packages must be treated as untrusted. See Docs/security.md and Docs/paperweb-ecosystem-integration.md before implementing execution or cross-repository integrations.

## Project map

- app/ — web application, catalogue, XLSL validation, and XLSX import.
- static/ — application styles and browser assets.
- extensions/ — existing extension documentation and source artifacts.
- paperweb/ — research and workbook documentation.
- developers/ — existing developer guides.
- Docs/ — architecture, security, format proposals, and integration contracts.
- tests/ — automated regression tests.

Experimental project. Author: Seriki Walter Yakub.

## XLSL structural validator

The experimental read-only validator in `app/xlsl.py` checks the proposed ZIP package envelope and manifest structure without executing workbook content. Its current supported proposal version is `0.1.0`. Run `pytest` to exercise malformed-package and manifest checks. This is not an XLSX adapter and does not evaluate formulas.

## XLSL workbook inspection

The portal accepts XLSL v0.1 packages at `POST /api/workbooks/inspect` using the multipart field `workbook`. It validates the package and returns bounded previews (up to 20 rows, 12 columns, and 50 sheets). The browser inspector renders cell values as text. Inspection is read-only: formulas, scripts, and extension code are not executed.
