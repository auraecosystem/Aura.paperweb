"""AURA.PAPERWEB application entry point."""
from __future__ import annotations

from pathlib import PurePath

from fasthtml.common import A, Button, Div, Footer, H1, H2, Header, Input, Link, Main, P, Script, Section, Titled, fast_app, serve
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.catalog import CATALOG, search_catalog
from app.xlsx_import import MAX_XLSX_BYTES, XlsxImportError, convert_xlsx_to_xlsl

app, rt = fast_app(static_path="static")

@rt("/")
def home():
    return Titled(
        "AURA.PAPERWEB — The Intelligence Web",
        Header(Div(Div("AURA.PAPERWEB", cls="brand"), P("Scientific knowledge · workbooks · computational research", cls="tagline"), cls="header-brand"), Button("Use light theme", id="theme-toggle", type="button", aria_label="Switch to light theme", aria_pressed="false", cls="theme-toggle"), cls="site-header"),
        Main(
            Section(
                P("AURA ECOSYSTEM / RESEARCH INTERFACE", cls="eyebrow"),
                H1("A connected workspace for scientific knowledge."),
                P("Explore Aura research documentation, workbook concepts, extension specifications, and developer resources.", cls="lead"),
                Div(Input(id="catalog-search", type="search", placeholder="Search sheets, extensions, and documentation", aria_label="Search the Aura documentation catalogue"), cls="search-wrap"),
                Div(id="search-results", cls="search-results", aria_live="polite"),
                cls="hero",
            ),
            Section(
                H2("Explore the ecosystem"),
                Div(
                    A(H2("Research library"), P("Papers, datasets, notebooks, and research notes."), href="/paperweb/index.md", cls="feature-card"),
                    A(H2("Workbook system"), P("XLSL format concepts, sheet inventory, and validation."), href="/paperweb/system/xlsl.md", cls="feature-card"),
                    A(H2("Extensions"), P("Documented extension namespaces and intended responsibilities."), href="/extensions/README.md", cls="feature-card"),
                    A(H2("Developer guides"), P("Conventions for extending and maintaining Aura.paperweb."), href="/developers/adding-extensions.html", cls="feature-card"),
                    cls="feature-grid",
                ),
            ),
            Section(H2("Implementation status"), P("This portal distinguishes documented concepts from verified runtime features. Workbook execution, quantum simulation, and LMLM inference are not exposed as working services by this release.", cls="notice")),
            cls="page-content",
        ),
        Footer(P("AURA.PAPERWEB · Aura Ecosystem · Experimental research software"), cls="site-footer"),
        Script("""
        const themeButton = document.getElementById('theme-toggle');
        const root = document.documentElement;
        let savedTheme = 'dark';
        try { savedTheme = localStorage.getItem('aura-paperweb-theme') || 'dark'; } catch (_) {}
        const applyTheme = (theme) => {
          const light = theme === 'light';
          root.dataset.theme = light ? 'light' : 'dark';
          themeButton.textContent = light ? 'Use dark theme' : 'Use light theme';
          themeButton.setAttribute('aria-label', light ? 'Switch to dark theme' : 'Switch to light theme');
          themeButton.setAttribute('aria-pressed', String(light));
        };
        applyTheme(savedTheme);
        themeButton.addEventListener('click', () => {
          const next = root.dataset.theme === 'light' ? 'dark' : 'light';
          applyTheme(next);
          try { localStorage.setItem('aura-paperweb-theme', next); } catch (_) {}
        });

        const input = document.getElementById('catalog-search');
        const results = document.getElementById('search-results');
        let requestId = 0;
        input.addEventListener('input', async () => {
          const q = input.value.trim();
          const current = ++requestId;
          if (!q) { results.replaceChildren(); return; }
          try {
            const response = await fetch('/api/search?q=' + encodeURIComponent(q));
            if (!response.ok) throw new Error('Search unavailable');
            const payload = await response.json();
            if (current !== requestId) return;
            results.replaceChildren();
            if (!payload.results.length) { results.textContent = 'No matching documentation entries.'; return; }
            for (const item of payload.results) {
              const link = document.createElement('a');
              link.href = item.path;
              link.className = 'result-item';
              const title = document.createElement('strong');
              title.textContent = item.title;
              const detail = document.createElement('span');
              detail.textContent = item.kind + ' · ' + item.description;
              link.append(title, detail);
              results.append(link);
            }
          } catch (_) { results.textContent = 'Search is temporarily unavailable.'; }
        });
        """),
        Link(rel="stylesheet", href="/static/css/style.css"),
    )

@rt("/api/health")
def health():
    return JSONResponse({"status":"ok","service":"aura-paperweb","capabilities":{"documentation_catalogue":True,"catalogue_search":True,"xlsx_import":True,"workbook_execution":False,"quantum_simulation":False,"model_inference":False}})

@rt("/api/catalog")
def catalog():
    return JSONResponse({"count":len(CATALOG),"items":CATALOG})

@rt("/api/search")
def search(q: str = ""):
    query = q.strip()
    if len(query) > 200:
        return JSONResponse({"error":"Query must be 200 characters or fewer."}, status_code=400)
    results = search_catalog(query)
    return JSONResponse({"query":query,"count":len(results),"results":results})

@rt("/api/workbooks/import", methods=["POST"])
async def import_workbook(request: Request):
    """Accept one XLSX upload and return a downloadable XLSL package."""
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > MAX_XLSX_BYTES + 1_048_576:
                return JSONResponse({"error": "Upload exceeds the request size limit."}, status_code=413)
        except ValueError:
            return JSONResponse({"error": "Invalid Content-Length header."}, status_code=400)

    try:
        form = await request.form()
    except Exception:
        return JSONResponse({"error": "Expected a multipart/form-data upload."}, status_code=400)

    upload = form.get("workbook")
    if upload is None or not hasattr(upload, "read") or not hasattr(upload, "filename"):
        return JSONResponse({"error": "Provide an XLSX file in the 'workbook' field."}, status_code=400)

    filename = PurePath(str(upload.filename).replace("\\\\", "/")).name
    if not filename.lower().endswith(".xlsx"):
        await upload.close()
        return JSONResponse({"error": "Only .xlsx workbooks are supported."}, status_code=415)

    try:
        data = await upload.read(MAX_XLSX_BYTES + 1)
        if len(data) > MAX_XLSX_BYTES:
            return JSONResponse({"error": "XLSX input exceeds the compressed size limit."}, status_code=413)
        package = convert_xlsx_to_xlsl(data, source_name=filename)
    except XlsxImportError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    finally:
        await upload.close()

    return Response(
        content=package,
        media_type="application/vnd.aura.xlsl",
        headers={"Content-Disposition": 'attachment; filename="aura-workbook.xlsl"'},
    )

if __name__ == "__main__":
    serve()
