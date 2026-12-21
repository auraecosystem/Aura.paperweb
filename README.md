# AURA.PAPERWEB — The Intelligence Web

A responsive, static-first documentation portal for the Aura file ecosystem. It indexes extensions, workbook sheets, core functions, system architecture, and developer workflows.

## Run locally

```bash
python -m http.server 8000
```
Open http://localhost:8000. No build step or dependency installation is required.

## Important source-of-truth notes

This first implementation is generated from the supplied Aura specification. The source describes a claimed 26-sheet workbook, but its combined sheet inventories name more than 26 distinct sheets. The registry therefore preserves the distinct names found in the specification and labels them as documentation entries pending inspection of the authoritative workbook. It does not claim that every sheet exists in the current binary workbook.

The source also describes `.xlsl` as an Aura-specific extension while using `.xlsx` as the compatibility backend. `.xlsl` is not a native Microsoft Excel file extension. Treat it as an application-level format/branding convention until a formal container and validation specification is implemented.

The quantum simulator, AI pipelines, workbook execution, and model integrations are described as planned/integration capabilities unless a working backend is connected and tested. Do not store plaintext API keys in workbook sheets; use a secret manager or environment variables.

## Structure

- `index.html` — searchable portal landing page
- `extensions/` — extension reference pages
- `sheets/` — workbook sheet reference pages
- `functions/` — core function references
- `system/` — architecture, format, and pipeline documentation
- `developers/` — contribution and extension authoring guides
- `data/` — navigation registries

## Next integration steps

1. Inspect the actual `Aura_Full_Project.xlsl` workbook and reconcile its sheet inventory.
2. Define a versioned `.xlsl` container specification and validation rules.
3. Implement read/write adapters with round-trip tests against `.xlsx`.
4. Connect extension engines through a permissioned execution API.
5. Add authentication, audit logging, provenance, and sandboxing before enabling execution.
