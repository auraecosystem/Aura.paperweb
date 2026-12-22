# Paperweb ecosystem integration

This document defines how the two Aura Paperweb repositories fit together without duplicating or overwriting their existing applications.

## Repositories and responsibilities

- [auraecosystem/Aura.paperweb](https://github.com/auraecosystem/Aura.paperweb) is the standalone FastHTML service and API. It owns the XLSL structural validator, bounded XLSX-to-XLSL import adapter, read-only XLSL inspection endpoint, catalogue/search endpoints, and service health endpoint.
- [auraecosystem/Paperweb](https://github.com/auraecosystem/Paperweb) is the broader Paperweb repository. Its `aura-paperweb/` subproject contains the scientific discovery portal, paper/workbook/format catalogues, documentation pages, and educational quantum-circuit prototype. The repository root also contains the existing M5Cardputer PaperWeb browser and must remain independent.

The portal implementation was merged to the Paperweb repository's `main` through PR #4. Its own PR description records that the quantum workbench is a browser-side educational prototype, external datasets have not been ingested or independently validated, and the canonical workbook source remains unconfirmed.

## Integration boundary

The portal is a discovery and documentation surface. The FastHTML service is the API and read-only workbook utility. Integrations must use explicit HTTP contracts and must not import files across repositories at runtime.

Current service endpoints:

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Service status and implemented-capability flags |
| `/api/catalog` | GET | Documentation catalogue |
| `/api/search?q=...` | GET | Bounded deterministic catalogue search |
| `/api/workbooks/import` | POST | Convert a bounded XLSX upload into an XLSL v0.1 package |
| `/api/workbooks/inspect` | POST | Validate an XLSL package and return bounded read-only previews |

The workbook endpoints accept a multipart field named `workbook`. Import accepts XLSX only. Inspection accepts the documented XLSL package only. Neither endpoint executes formulas, macros, scripts, or extension code.

## Recommended portal integration

1. Read the service base URL from deployment configuration; do not hard-code an assumed production hostname.
2. On portal startup, request `/api/health` and show a service-availability state. Do not infer availability from a static badge.
3. Load catalogue entries from `/api/catalog` and use `/api/search` for discovery. Preserve each entry's maturity/status label.
4. Send XLSX files to `/api/workbooks/import`; retain the returned file as an XLSL download.
5. Send XLSL files to `/api/workbooks/inspect`; render returned cell values as text, never as HTML.
6. Handle non-2xx responses, network timeouts, unsupported formats, and size-limit errors explicitly.
7. Keep the educational quantum workbench clearly labelled as a local prototype. Do not present it as quantum hardware access or a validated scientific simulator.

## Format and maturity rules

- `.xlsl` is an Aura application-level format proposal with a versioned ZIP package validator. It is not a native Microsoft Excel format.
- XLSX import is a bounded compatibility adapter; it is not a lossless round trip. Formatting, charts, images, external links, and advanced Excel features may not be preserved.
- `.xqsl`, `.xsim`, `.xrls`, `.xai`, and `.xdim` remain documented format concepts unless a versioned parser, writer, and tests establish implementation.
- Extension catalogue records are documentation metadata, not executable plugins.
- Workbook sheet descriptions remain provisional until reconciled against a verified canonical workbook artifact.
- External datasets must be pinned to a revision and independently checked before being described as ingested or validated.

Use the labels **implemented**, **prototype**, **documented design**, **proposed**, **provisional**, and **external source not ingested** consistently. A catalogue entry is not proof of an executable engine.

## Security and privacy

Treat uploaded workbooks, notebooks, datasets, papers, and extension packages as untrusted input. Keep inspection read-only. Enforce archive and request limits, validate package structure, avoid formula or macro execution, and escape all rendered cell content. Do not place credentials in workbook files or repository content.

Healthcare, genomic, lifespan, and other person-linked research data require appropriate privacy, consent, access-control, retention, and ethics review before ingestion or publication.

## Ownership and change policy

Keep the existing Paperweb root firmware/browser and the Aura.paperweb service intact. Changes should be made in focused branches and reviewed with pull requests. Do not merge automatically. Cross-repository changes should be coordinated through explicit versioned API contracts rather than copied runtime code.
