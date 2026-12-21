# AURA.PAPERWEB architecture

Status: current implementation map and target architecture boundary.

Aura.paperweb is the research, documentation, discovery, and developer interface for the Aura file ecosystem. It is not proof that a workbook engine, quantum simulator, or model-serving system exists.

## Current system map

The diagram below describes the routes and components implemented in this repository. Green nodes represent implemented paths; red nodes are explicit capability boundaries that are not implemented in this release.

```mermaid
flowchart TD
    Visitor["Visitor / Browser"] --> Portal["FastHTML application<br/>app/main.py"]

    Portal --> Home["GET /<br/>Portal shell + theme switcher"]
    Portal --> Health["GET /api/health<br/>Runtime capability status"]
    Portal --> CatalogRoute["GET /api/catalog<br/>Read-only catalogue"]
    Portal --> SearchRoute["GET /api/search?q=...<br/>Deterministic substring search"]
    Portal --> ImportRoute["POST /api/workbooks/import<br/>XLSX upload"]

    CatalogRoute --> Catalog["app/catalog.py<br/>Curated documentation metadata"]
    SearchRoute --> Catalog
    Catalog --> Docs["Research, extension,<br/>workbook and developer docs"]

    ImportRoute --> UploadGuard["Upload validation<br/>.xlsx only · size and ZIP limits"]
    UploadGuard --> XLSXReader["app/xlsx_import.py<br/>Read-only openpyxl reader"]
    XLSXReader --> WorkbookData["Worksheet values +<br/>inert formula strings"]
    WorkbookData --> XLSL["Aura XLSL v0.1 ZIP package<br/>manifest.json + sheet JSON"]
    XLSL --> Download["Download response<br/>application/vnd.aura.xlsl"]

    subgraph BrowserAssets["Static browser assets"]
        CSS["static/css/style.css<br/>Responsive themes + accessibility"]
        Theme["Theme preference<br/>localStorage"]
    end
    Visitor --> CSS
    Home --> Theme

    subgraph ExplicitBoundaries["Not implemented in this release"]
        Execution["Workbook formula execution"]
        Quantum["Quantum simulation"]
        Inference["LMLM model inference"]
        Extensions["Arbitrary extension execution"]
    end

    Health -. "reports unavailable" .-> Execution
    Health -. "reports unavailable" .-> Quantum
    Health -. "reports unavailable" .-> Inference
    Health -. "not an executable registry" .-> Extensions

    classDef implemented fill:#123b32,stroke:#3da889,color:#f4fff9
    classDef boundary fill:#3c2930,stroke:#b86b7d,color:#fff5f6
    class Portal,Home,Health,CatalogRoute,SearchRoute,ImportRoute,Catalog,UploadGuard,XLSXReader,WorkbookData,XLSL,Download,CSS,Theme implemented
    class Execution,Quantum,Inference,Extensions boundary
```

The standalone Mermaid source is maintained at [static/images/chart.mermaid](../static/images/chart.mermaid). The fenced diagram above is intentionally embedded so GitHub can render it in this document without requiring a client-side diagram dependency.

## Layers

1. **Portal:** navigation, documentation access, catalogue search, and developer guides.
2. **Research library:** papers, datasets, notebooks, experiments, and provenance metadata.
3. **Workbook layer:** versioned XLSL specification, sheet registry, structural validation, and XLSX compatibility adapter.
4. **Extension layer:** manifests, compatibility declarations, permissions, and future isolated execution adapters.
5. **Intelligence integration:** versioned API boundary for LMLM model routing, retrieval, and agent workflows.
6. **Scientific engines:** separately testable mathematics, physics, and quantum computation services.
7. **Governance:** authentication, authorization, audit records, provenance, quotas, and sandboxing.

## Implemented request paths

| Path | Responsibility | Implementation |
| --- | --- | --- |
| `GET /` | Portal shell and theme control | `app/main.py` |
| `GET /api/health` | Service status and capability flags | `app/main.py` |
| `GET /api/catalog` | Read-only catalogue response | `app/catalog.py` |
| `GET /api/search?q=...` | Deterministic metadata search | `app/catalog.py` |
| `POST /api/workbooks/import` | Validate XLSX and return an XLSL package | `app/xlsx_import.py` |

The XLSX import path reads worksheet values and preserves formula expressions as inert strings. It does not calculate formulas, execute macros, or run embedded code. XLSL structural validation is a separate read-only capability.

## Integration contracts

Each future engine must expose a versioned interface, typed input/output schemas, capability declaration, health check, timeout policy, resource limits, and structured error model. The portal must not import heavy scientific runtimes directly.

## Data integrity and security

Documentation status must distinguish documented, proposed, experimental, and verified. A feature may be marked verified only after repeatable tests and implementation evidence exist.

Uploaded workbooks, datasets, notebooks, and extension packages are untrusted input. Parsing and validation must enforce resource limits and must never imply that uploaded content is safe to execute. See [Security](security.md) and the [XLSL container proposal](xlsl-container-v0.1.md).

## Target architecture versus current release

The layers above describe the intended system boundary, not a claim that every subsystem is available. The current release provides a FastHTML portal, read-only catalogue/search endpoints, XLSX-to-XLSL conversion, and read-only XLSL structural validation. No arbitrary code execution, workbook formula execution, LMLM model inference, or quantum simulation endpoint is exposed.
