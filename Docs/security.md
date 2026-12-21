# Security baseline

## Current boundary

The portal is read-only. Search queries are length-limited and treated as data. The application does not evaluate user-supplied code, execute workbook formulas, load plugins dynamically, or call model providers.

## Requirements before enabling execution

- Authenticate users and use role-based authorization.
- Require explicit capability grants for every extension.
- Run untrusted code in disposable, resource-limited sandboxes with no ambient credentials.
- Deny network access by default; allowlist destinations when required.
- Keep secrets in environment-backed secret stores, never in workbook cells or source files.
- Validate file type, size, archive paths, and content before parsing.
- Record actor, input digest, engine version, permissions, timestamps, and output digest.
- Apply request limits, timeouts, quotas, and cancellation.
- Preserve research provenance and distinguish simulation from experimental evidence.
- Add dependency scanning, secret scanning, and security regression tests to CI.

## Threat model

Treat uploaded workbooks, datasets, notebooks, extension packages, formulas, and retrieved documents as untrusted input. Treat every extension runtime as a potential compromise boundary.
