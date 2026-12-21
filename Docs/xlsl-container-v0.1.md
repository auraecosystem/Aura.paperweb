# Aura XLSL container proposal v0.1

Status: proposed specification; not a claim of an existing interoperable binary format.

## Design goals

- Preserve workbook sheets, typed data, metadata, and relationships.
- Support deterministic validation and reproducible serialization.
- Keep extension declarations separate from executable code.
- Permit an explicit compatibility adapter for XLSX.
- Make integrity and provenance verifiable.

## Proposed container

An XLSL v0.1 file is a ZIP-based package with a required UTF-8 manifest.json and a workbook/ directory. This proposal must be ratified before production files are emitted.

~~~text
example.xlsl
├── manifest.json
├── workbook/
│   ├── sheets/
│   └── relationships.json
├── metadata/
│   └── provenance.json
├── extensions/
│   └── manifests/
└── assets/
~~~

## Manifest fields

- format: aura-xlsl
- format_version: semantic version
- workbook_id: stable identifier
- created_at: RFC 3339 timestamp
- sheets: ordered list of sheet IDs, names, paths, and schema references
- extensions: declared extension IDs and compatible versions
- integrity: digest algorithm and package entry digests

## Validation

Reject duplicate paths, absolute paths, parent-directory traversal, symbolic links, oversized entries, invalid UTF-8 manifests, unsupported versions, duplicate sheet IDs, and digest mismatches. Apply compressed and uncompressed size limits to mitigate archive bombs.

## Compatibility

XLSX import/export must be a separate adapter. Round-trip tests must document unsupported formulas, formatting, charts, macros, external links, and metadata. A filename suffix alone does not establish XLSX compatibility.

## Execution

The container stores data and declarations only. It must not execute formulas, scripts, or extension code during parsing. Execution requires a separate permissioned runtime.
