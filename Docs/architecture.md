# AURA.PAPERWEB architecture

Status: target architecture and implementation boundary.

Aura.paperweb is the research, documentation, discovery, and developer interface for the Aura file ecosystem. It is not proof that a workbook engine, quantum simulator, or model-serving system exists.

## Layers

1. Portal: navigation, documentation rendering, catalogue search, and developer guides.
2. Research library: papers, datasets, notebooks, experiments, and provenance metadata.
3. Workbook layer: versioned XLSL specification, sheet registry, validation, and XLSX compatibility adapter.
4. Extension layer: manifests, compatibility declarations, permissions, and isolated execution adapters.
5. Intelligence integration: versioned API boundary for LMLM model routing, retrieval, and agent workflows.
6. Scientific engines: separately testable mathematics, physics, and quantum computation services.
7. Governance: authentication, authorization, audit records, provenance, quotas, and sandboxing.

## Current implementation

The initial application provides a FastHTML portal shell and read-only catalogue APIs. Search is deterministic substring matching over curated metadata. No arbitrary code execution, workbook mutation, model inference, or quantum simulation endpoint is exposed.

## Integration contracts

Each future engine must expose a versioned interface, typed input/output schemas, capability declaration, health check, timeout policy, resource limits, and structured error model. The portal must not import heavy scientific runtimes directly.

## Data integrity

Documentation status must distinguish documented, proposed, experimental, and verified. A feature may be marked verified only after repeatable tests and implementation evidence exist.
