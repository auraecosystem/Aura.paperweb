"""AURA.PAPERWEB application entry point."""
from __future__ import annotations

from io import BytesIO
from pathlib import PurePath
import json
import zipfile

from fasthtml.common import (
    A, Button, Div, Footer, H1, H2, H3, Header, Input, Link, Main, P,
    Script, Section, Titled, fast_app, serve,
)
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.catalog import CATALOG, search_catalog
from app.xlsx_import import MAX_XLSX_BYTES, XlsxImportError, convert_xlsx_to_xlsl
from app.xlsl import MAX_ARCHIVE_BYTES, validate_xlsl

app, rt = fast_app(static_path="static")


@rt("/")
def home():
    return Titled(
        "XLSL Quantum Paper | Aura Paperweb",
        Header(
            Div(
                A(Div("A", cls="aura-mark"), Div(P("Aura", cls="brand-name"), P("ECOSYSTEM", cls="brand-sub")), href="/", cls="brand-lockup"),
                Div(cls="top-divider"),
                Div("⚛", cls="quantum-mark"),
                Div(H2("XLSL", cls="product-name"), P("QUANTUM", cls="product-sub")),
                NavLinks(),
                Div(Input(id="catalog-search", type="search", placeholder="Search in Paperweb…", aria_label="Search Paperweb"), cls="global-search"),
                Button("KY⌄", id="profile-button", cls="profile-button", type="button", aria_label="Profile menu"),
                Button("☼", "Use light theme", id="theme-toggle", cls="theme-toggle", type="button", aria_label="Switch to light theme", aria_pressed="false"),
                cls="topbar-inner",
            ),
            cls="topbar",
        ),
        Main(
            Div(
                Section(
                    Div("✧", cls="side-emblem"),
                    H2("XLSL Quantum"),
                    P("Intelligent Spreadsheet Language", cls="side-subtitle"),
                    cls="product-card",
                ),
                Div(
                    *[A(Div(icon, cls="nav-icon"), label, href=href, cls=("side-link active" if label == "Home" else "side-link")) for icon, label, href in [
                        ("⌂", "Home", "/"), ("▦", "Quantum Sheets", "/#sheets"),
                        ("▤", "Research Papers", "/#research"), ("✧", "AI Assistant", "/#assistant"),
                        ("▥", "Data Analytics", "/#analytics"), ("⚙", "Compute Engine", "/#compute"),
                        ("♧", "Collaborate", "/#collaborate"), ("⚙", "Settings", "/#settings"),
                        ("◫", "Help & Docs", "/#docs"),
                    ]],
                    cls="side-nav",
                ),
                A(Div("A", cls="promo-mark"), Div(P("Build the Future", cls="promo-title"), P("with Aura", cls="promo-copy")), href="https://github.com/auraecosystem", cls="promo-card"),
                cls="sidebar",
            ),
            Div(
                Section(
                    Div(
                        Div("⚛", cls="hero-file-icon"),
                        Div(P("XLSL Quantum Paper", cls="hero-title"), P("Advanced mathematical research. Powered by Aura.", cls="hero-copy")),
                        Div(Div("●  Online", cls="online-state"), P("Version 0.1.0 · XLSL proposal", cls="version-state"), cls="version-card"),
                        Div("⚛", cls="hero-atom"),
                        cls="hero-banner-inner",
                    ),
                    cls="hero-banner",
                ),
                Section(
                    Div(
                        Div("Normal Text⌄", cls="format-select"),
                        *[Button(label, type="button", data_command=command, cls="tool-button") for label, command in [
                            ("B", "bold"), ("I", "italic"), ("U", "underline"), ("S", "strikeThrough"),
                            ("≡", "justifyLeft"), ("☷", "insertUnorderedList"), ("1.", "insertOrderedList"),
                        ]],
                        Button("↗", id="insert-link", type="button", cls="tool-button", aria_label="Insert link"),
                        Button("▧", id="insert-table", type="button", cls="tool-button", aria_label="Insert table"),
                        Button("Export ↓", id="export-paper", type="button", cls="outline-button"),
                        Button("Share ↗", id="share-paper", type="button", cls="primary-button"),
                        cls="editor-toolbar",
                    ),
                    Div(
                        Div(
                            H2("Start writing your quantum paper", cls="empty-title"),
                            P("Use XLSL Quantum to create, analyse and publish your work.", cls="empty-copy"),
                            P("Try: insert a mathematical formula, add a table, or explore your workbook.", cls="hint-pill"),
                            cls="editor-empty-state",
                        ),
                        Div(id="paper-editor", contenteditable="true", role="textbox", aria_label="Quantum paper editor", aria_multiline="true", spellcheck="true", cls="paper-editor"),
                        cls="paper-canvas",
                    ),
                    cls="workspace-card",
                ),
                Section(
                    Div(H2("Explore the XLSL workspace"), P("Research, workbook tools and documented capabilities in one place."), cls="section-heading"),
                    Div(
                        A(H3("Quantum Sheets"), P("Explore workbook structures and XLSL format documentation."), id="sheets", href="/#sheets", cls="workspace-tile"),
                        A(H3("Research Papers"), P("Browse scientific papers, datasets and research notes."), id="research", href="/#research", cls="workspace-tile"),
                        A(H3("Data Analytics"), P("Inspect structured workbook data with bounded previews."), id="analytics", href="/#analytics", cls="workspace-tile"),
                        A(H3("Developer Docs"), P("Read the format proposal, API contracts and security boundaries."), id="docs", href="/#docs", cls="workspace-tile"),
                        cls="workspace-grid",
                    ),
                    cls="below-workspace",
                ),
                Section(
                    H2("Inspect an XLSL workbook"),
                    P("Validate an XLSL package and preview worksheet values. Inspection is read-only; formulas and embedded code are never executed."),
                    Input(id="xlsl-file", type="file", accept=".xlsl,application/vnd.aura.xlsl", aria_label="Choose an XLSL workbook"),
                    Button("Inspect workbook", id="inspect-workbook", type="button", cls="primary-button"),
                    Div(id="workbook-preview", cls="workbook-preview", aria_live="polite"),
                    cls="inspector-panel",
                ),
                Section(
                    H2("Convert an Excel workbook"),
                    P("Convert a supported .xlsx workbook into the proposed XLSL v0.1 package. This bounded adapter is not a lossless Excel round trip."),
                    Input(id="xlsx-file", type="file", accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", aria_label="Choose an XLSX workbook"),
                    Button("Convert to XLSL", id="convert-workbook", type="button", cls="primary-button"),
                    Div(id="conversion-status", cls="workbook-preview", aria_live="polite"),
                    cls="inspector-panel",
                ),
                Footer(
                    Div(P("AURA ECOSYSTEM  |  XLSL QUANTUM", cls="footer-brand"), P("Web4  ·  Paperweb  ·  Open Research  ·  Infinite Possibilities", cls="footer-meta"), cls="footer-inner"),
                    cls="site-footer",
                ),
                cls="main-column",
            ),
            cls="app-shell",
        ),
        Script("""
        const themeButton = document.getElementById('theme-toggle'), root = document.documentElement;
        let savedTheme = 'dark'; try { savedTheme = localStorage.getItem('aura-paperweb-theme') || 'dark'; } catch (_) {}
        const applyTheme = theme => { const light = theme === 'light'; root.dataset.theme = light ? 'light' : 'dark'; themeButton.textContent = light ? '☾' : '☼'; themeButton.setAttribute('aria-label', light ? 'Switch to dark theme' : 'Switch to light theme'); themeButton.setAttribute('aria-pressed', String(light)); };
        applyTheme(savedTheme); themeButton.addEventListener('click', () => { const next = root.dataset.theme === 'light' ? 'dark' : 'light'; applyTheme(next); try { localStorage.setItem('aura-paperweb-theme', next); } catch (_) {} });
        const editor = document.getElementById('paper-editor');
        const emptyState = document.querySelector('.editor-empty-state');
        const saved = (() => { try { return localStorage.getItem('aura-quantum-paper') || ''; } catch (_) { return ''; } })();
        if (saved) editor.innerHTML = saved;
        const syncEditor = () => { emptyState.hidden = editor.innerText.trim().length > 0; try { localStorage.setItem('aura-quantum-paper', editor.innerHTML); } catch (_) {} };
        editor.addEventListener('input', syncEditor); syncEditor();
        document.querySelectorAll('[data-command]').forEach(button => button.addEventListener('click', () => { editor.focus(); document.execCommand(button.dataset.command, false, null); syncEditor(); }));
        document.getElementById('insert-link').addEventListener('click', () => { const url = prompt('Enter a link URL'); if (url) { editor.focus(); document.execCommand('createLink', false, url); syncEditor(); } });
        document.getElementById('insert-table').addEventListener('click', () => { editor.focus(); document.execCommand('insertHTML', false, '<table><tbody><tr><td>Cell 1</td><td>Cell 2</td></tr><tr><td>Cell 3</td><td>Cell 4</td></tr></tbody></table><p></p>'); syncEditor(); });
        document.getElementById('export-paper').addEventListener('click', () => { const text = editor.innerText; const blob = new Blob([text], {type:'text/markdown;charset=utf-8'}); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = 'quantum-paper.md'; a.click(); URL.revokeObjectURL(url); });
        document.getElementById('share-paper').addEventListener('click', async () => { const text = editor.innerText; try { await navigator.clipboard.writeText(text); alert('Paper text copied. Share it with your collaborators.'); } catch (_) { alert('Clipboard access is unavailable in this browser.'); } });
        const search = document.getElementById('catalog-search'); let searchResults;
        search.addEventListener('input', async () => {
          const q = search.value.trim();
          if (!q) { if (searchResults) searchResults.remove(); return; }
          try { const response = await fetch('/api/search?q=' + encodeURIComponent(q)); const data = await response.json();
            if (!searchResults) { searchResults = document.createElement('div'); searchResults.className = 'search-popover'; search.parentElement.append(searchResults); }
            searchResults.replaceChildren();
            for (const item of data.results) { const a = document.createElement('a'); a.href = item.path; a.textContent = item.title + ' — ' + item.description; searchResults.append(a); }
            if (!data.results.length) searchResults.textContent = 'No matching entries.';
          } catch (_) {}
        });
        const inspectButton = document.getElementById('inspect-workbook'), fileInput = document.getElementById('xlsl-file'), preview = document.getElementById('workbook-preview');
        inspectButton.addEventListener('click', async () => {
          const file = fileInput.files && fileInput.files[0]; preview.replaceChildren();
          if (!file) { preview.textContent = 'Choose an .xlsl file first.'; return; }
          inspectButton.disabled = true; inspectButton.textContent = 'Inspecting…';
          try {
            const body = new FormData(); body.append('workbook', file);
            const response = await fetch('/api/workbooks/inspect', {method:'POST', body}); const result = await response.json();
            if (!response.ok) throw new Error(result.error || 'Inspection failed.');
            const status = document.createElement('p'); status.textContent = 'Valid XLSL ' + result.format_version + ' · ' + result.sheet_count + ' sheet(s)'; preview.append(status);
            for (const sheet of result.sheets) {
              const section = document.createElement('section'), heading = document.createElement('h3'), table = document.createElement('table');
              heading.textContent = sheet.name + ' (' + sheet.dimensions.rows + ' × ' + sheet.dimensions.columns + ')'; section.append(heading);
              for (const row of sheet.preview_rows) { const tr = document.createElement('tr'); for (const value of row) { const td = document.createElement('td'); td.textContent = value == null ? '' : String(value); tr.append(td); } table.append(tr); }
              section.append(table); preview.append(section);
            }
          } catch (error) { preview.textContent = error.message || 'Inspection failed.'; }
          finally { inspectButton.disabled = false; inspectButton.textContent = 'Inspect workbook'; }
        });
        const convertButton = document.getElementById('convert-workbook'), xlsxInput = document.getElementById('xlsx-file'), conversionStatus = document.getElementById('conversion-status');
        convertButton.addEventListener('click', async () => {
          const file = xlsxInput.files && xlsxInput.files[0]; conversionStatus.textContent = '';
          if (!file) { conversionStatus.textContent = 'Choose an .xlsx file first.'; return; }
          convertButton.disabled = true; convertButton.textContent = 'Converting…';
          try {
            const body = new FormData(); body.append('workbook', file);
            const response = await fetch('/api/workbooks/import', {method:'POST', body});
            if (!response.ok) { const error = await response.json(); throw new Error(error.error || 'Conversion failed.'); }
            const blob = await response.blob(), url = URL.createObjectURL(blob), link = document.createElement('a');
            link.href = url; link.download = file.name.replace(/\\.xlsx$/i, '') + '.xlsl'; link.click(); URL.revokeObjectURL(url);
            conversionStatus.textContent = 'XLSL package created and downloaded.';
          } catch (error) { conversionStatus.textContent = error.message || 'Conversion failed.'; }
          finally { convertButton.disabled = false; convertButton.textContent = 'Convert to XLSL'; }
        });
        """),
        Link(rel="stylesheet", href="/css/style.css"),
    )


def NavLinks():
    from fasthtml.common import Nav
    return Nav(
        A("▣  Paperweb", href="/", cls="top-link selected"),
        A("▦  Sheets", href="/#sheets", cls="top-link"),
        A("✦  AI Tools", href="/#assistant", cls="top-link"),
        A("⚗  Research", href="/#research", cls="top-link"),
        A("More⌄", href="/#docs", cls="top-link"),
        cls="top-nav",
    )


@rt("/api/health")
def health():
    return JSONResponse({"status": "ok", "service": "aura-paperweb", "capabilities": {
        "documentation_catalogue": True, "catalogue_search": True, "xlsx_import": True,
        "workbook_execution": False, "quantum_simulation": False, "model_inference": False,
    }})


@rt("/api/catalog")
def catalog():
    return JSONResponse({"count": len(CATALOG), "items": CATALOG})


@rt("/api/search")
def search(q: str = ""):
    query = q.strip()
    if len(query) > 200:
        return JSONResponse({"error": "Query must be 200 characters or fewer."}, status_code=400)
    results = search_catalog(query)
    return JSONResponse({"query": query, "count": len(results), "results": results})


@rt("/api/workbooks/import", methods=["POST"])
async def import_workbook(request: Request):
    """Convert a bounded XLSX upload into an XLSL v0.1 package."""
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
    return Response(content=package, media_type="application/vnd.aura.xlsl",
                    headers={"Content-Disposition": 'attachment; filename="aura-workbook.xlsl"'})


@rt("/api/workbooks/inspect", methods=["POST"])
async def inspect_workbook(request: Request):
    """Validate an XLSL package and return bounded, read-only previews."""
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > MAX_ARCHIVE_BYTES + 1_048_576:
                return JSONResponse({"error": "Upload exceeds the request size limit."}, status_code=413)
        except ValueError:
            return JSONResponse({"error": "Invalid Content-Length header."}, status_code=400)
    try:
        form = await request.form()
    except Exception:
        return JSONResponse({"error": "Expected a multipart/form-data upload."}, status_code=400)
    upload = form.get("workbook")
    if upload is None or not hasattr(upload, "read") or not hasattr(upload, "filename"):
        return JSONResponse({"error": "Provide an XLSL file in the 'workbook' field."}, status_code=400)
    filename = PurePath(str(upload.filename).replace("\\\\", "/")).name
    if not filename.lower().endswith(".xlsl"):
        await upload.close()
        return JSONResponse({"error": "Only .xlsl packages are supported."}, status_code=415)
    try:
        data = await upload.read(MAX_ARCHIVE_BYTES + 1)
        if len(data) > MAX_ARCHIVE_BYTES:
            return JSONResponse({"error": "XLSL input exceeds the size limit."}, status_code=413)
        validation = validate_xlsl(data)
        if not validation["valid"]:
            return JSONResponse({"error": "XLSL validation failed.", "details": validation["errors"]}, status_code=400)
        previews = []
        with zipfile.ZipFile(BytesIO(data)) as archive:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
            for sheet in manifest["sheets"][:50]:
                payload = json.loads(archive.read(sheet["path"]).decode("utf-8"))
                rows = payload.get("rows")
                if not isinstance(rows, list):
                    return JSONResponse({"error": f"Sheet payload for {sheet['name']} has no valid rows array."}, status_code=400)
                preview_rows = [row[:12] if isinstance(row, list) else [] for row in rows[:20]]
                dimensions = payload.get("dimensions", {})
                previews.append({
                    "id": sheet["id"], "name": sheet["name"],
                    "dimensions": {"rows": dimensions.get("rows", len(rows)),
                                   "columns": dimensions.get("columns", max((len(row) for row in rows if isinstance(row, list)), default=0))},
                    "preview_rows": preview_rows,
                    "truncated": len(rows) > 20 or any(isinstance(row, list) and len(row) > 12 for row in rows[:20]),
                })
    except (zipfile.BadZipFile, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return JSONResponse({"error": "XLSL package contains unreadable workbook data."}, status_code=400)
    finally:
        await upload.close()
    return JSONResponse({
        "valid": True, "format": validation["format"], "format_version": validation["format_version"],
        "workbook_id": validation["workbook_id"], "sheet_count": validation["sheet_count"],
        "sheets": previews, "preview_limit": {"rows_per_sheet": 20, "columns_per_row": 12, "sheets": 50},
    })


if __name__ == "__main__":
    serve()
