# Aura XLSL container proposal v0.1

Status: proposed specification. The structural validator in app/xlsl.py implements a conservative subset of this proposal; this is not yet a ratified interoperable binary format.

## Design goals

- Preserve workbook sheets, typed data, metadata, and relationships.
- Support deterministic validation and reproducible serialization.
- Keep extension declarations separate from executable code.
- Permit an explicit compatibility adapter for XLSX.
- Make integrity and provenance verifiable.

## Proposed container

An XLSL v0.1 file is a ZIP-based package with a required UTF-8 manifest.json and a workbook/ directory.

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

## Required manifest fields

- format: aura-xlsl
- format_version: 0.1.0
- workbook_id: non-empty stable identifier
- sheets: array of unique sheet IDs, names, and package-relative payload paths

## Validation rules

The initial validator rejects malformed ZIP input, duplicate entry paths, unsafe paths, symbolic links, oversized archives, oversized manifests, invalid UTF-8 JSON, unsupported format versions, duplicate sheet IDs, and missing sheet payloads. The validator never evaluates formulas or executes scripts.

Further ratification work is required for digest verification, sheet payload schemas, relationships, extension compatibility, and canonical serialization.

## Compatibility

XLSX import/export must be a separate adapter. Round-trip tests must document unsupported formulas, formatting, charts, macros, external links, and metadata. A filename suffix alone does not establish XLSX compatibility.

## Execution

The container stores data and declarations only. It must not execute formulas, scripts, or extension code during parsing. Execution requires a separate permissioned runtime.
