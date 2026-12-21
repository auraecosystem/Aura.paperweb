"""Curated, documentation-only catalogue for Aura.paperweb."""
from __future__ import annotations

CATALOG: list[dict[str, str]] = [
 {"title":".xlmath","kind":"extension","description":"Mathematical expressions and numerical-method concepts.","path":"/extensions/xlmath.html","status":"documented"},
 {"title":".xlcode","kind":"extension","description":"Code analysis and language tooling concepts.","path":"/extensions/xlcode.html","status":"documented"},
 {"title":".xldata","kind":"extension","description":"Structured data ingestion and transformation concepts.","path":"/extensions/xldata.html","status":"documented"},
 {"title":".xlflow","kind":"extension","description":"Workflow orchestration and dependency concepts.","path":"/extensions/xlflow.html","status":"documented"},
 {"title":".xlviz","kind":"extension","description":"Charts and scientific visualization concepts.","path":"/extensions/xlviz.html","status":"documented"},
 {"title":".xlweb","kind":"extension","description":"Web retrieval and knowledge integration concepts.","path":"/extensions/xlweb.html","status":"documented"},
 {"title":".xlaudio","kind":"extension","description":"Audio processing and multimodal concepts.","path":"/extensions/xlaudio.html","status":"documented"},
 {"title":".xlai","kind":"extension","description":"AI context, retrieval, and model-routing concepts.","path":"/extensions/xlai.html","status":"documented"},
 {"title":"XLSL format","kind":"specification","description":"Aura application-level intelligent workbook format proposal.","path":"/paperweb/system/xlsl.md","status":"proposal"},
 {"title":"Workbook sheet index","kind":"reference","description":"Provisional sheet names collected from Aura documentation.","path":"/paperweb/sheets/index.html","status":"provisional"},
 {"title":"Research index","kind":"research","description":"Research topics and ecosystem documentation.","path":"/paperweb/index.md","status":"documented"},
 {"title":"Extension authoring","kind":"developer","description":"How to document and register an Aura extension.","path":"/developers/adding-extensions.html","status":"documented"},
 {"title":"Sheet authoring","kind":"developer","description":"How to document workbook sheet metadata.","path":"/developers/adding-sheets.html","status":"documented"},
 {"title":"Namespace conventions","kind":"developer","description":"Stable extension namespace and compatibility conventions.","path":"/developers/namespaces.html","status":"documented"},
]

def search_catalog(query: str) -> list[dict[str, str]]:
    """Return deterministic substring matches; an empty query returns all items."""
    needle = query.casefold()
    if not needle:
        return list(CATALOG)
    fields = ("title", "kind", "description", "path", "status")
    return [item for item in CATALOG if any(needle in item[field].casefold() for field in fields)]
