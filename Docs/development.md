# Development guide

## Environment

Use Python 3.11+. Install the project and test dependencies with:

~~~bash
python -m pip install -e ".[test]"
~~~

## Local commands

- Start the portal: `python -m app.main`
- Run tests: `pytest`
- Compile-check: `python -m compileall -q app tests`

## API

- `GET /api/health` — service status and explicit capability flags.
- `GET /api/catalog` — documentation catalogue.
- `GET /api/search?q=term` — case-insensitive metadata search.
- `POST /api/workbooks/import` — multipart XLSX upload; supply the file in the `workbook` field. Returns a downloadable proposed XLSL v0.1 package.

The import endpoint is read-only: formulas are serialized as inert expressions and never evaluated. Macro-enabled workbooks and non-`.xlsx` uploads are rejected. Upload size is bounded. The converter does not preserve formatting, charts, images, macros, external links, or advanced Excel metadata. Do not upload sensitive workbooks to an untrusted deployment.

Search returns documentation references only. It does not execute code or retrieve arbitrary files.

## Contribution rules

- Keep experimental and verified features clearly distinguished.
- Add tests for new routes and catalogue behavior.
- Never commit secrets or personal data.
- Do not enable extension execution without sandboxing and authorization.
- Keep workbook format changes versioned and documented.
