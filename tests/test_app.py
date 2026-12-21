from io import BytesIO
import json
import zipfile

from openpyxl import Workbook
from starlette.testclient import TestClient

from app.main import app
from app.xlsx_import import convert_xlsx_to_xlsl

client = TestClient(app)

def test_health_reports_capability_boundary():
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["capabilities"]["catalogue_search"] is True
    assert body["capabilities"]["xlsx_import"] is True
    assert body["capabilities"]["workbook_execution"] is False
    assert body["capabilities"]["quantum_simulation"] is False

def test_catalog_endpoint():
    response = client.get("/api/catalog")
    assert response.status_code == 200
    assert response.json()["count"] > 0

def test_search_endpoint():
    response = client.get("/api/search", params={"q":"quantum"})
    assert response.status_code == 200
    assert response.json()["query"] == "quantum"

def test_search_rejects_oversized_query():
    assert client.get("/api/search", params={"q":"x" * 201}).status_code == 400

def test_home_page_exposes_accessible_theme_switcher():
    response = client.get("/")
    assert response.status_code == 200
    assert 'id="theme-toggle"' in response.text
    assert 'aria-pressed="false"' in response.text
    assert "aura-paperweb-theme" in response.text
    assert "catalog-search" in response.text

def test_stylesheet_is_served_with_theme_and_accessibility_rules():
    response = client.get("/css/style.css")
    assert response.status_code == 200
    css = response.text

def test_stylesheet_source_contains_theme_and_accessibility_rules():
    from pathlib import Path

    css_path = Path(__file__).resolve().parents[1] / "static" / "css" / "style.css"
    css = css_path.read_text(encoding="utf-8")
    assert ".theme-toggle" in css
    assert '[data-theme="light"]' in css
    assert "prefers-reduced-motion" in css
    assert "forced-colors" in css

def _sample_xlsx():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Overview"
    sheet.append(["metric", "value"])
    sheet.append(["answer", 42])
    buffer = BytesIO()
    workbook.save(buffer)
    workbook.close()
    return buffer.getvalue()

def test_xlsx_import_returns_xlsl_download():
    response = client.post(
        "/api/workbooks/import",
        files={"workbook": ("sample.xlsx", _sample_xlsx(),
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/vnd.aura.xlsl"
    assert "attachment" in response.headers["content-disposition"]
    with zipfile.ZipFile(BytesIO(response.content)) as package:
        manifest = json.loads(package.read("manifest.json"))
        assert manifest["format"] == "aura-xlsl"
        assert manifest["sheets"][0]["name"] == "Overview"
        payload = json.loads(package.read(manifest["sheets"][0]["path"]))
        assert payload["rows"][1] == ["answer", 42]

def test_xlsx_import_rejects_non_xlsx_upload():
    response = client.post(
        "/api/workbooks/import",
        files={"workbook": ("macro.xlsm", b"not-a-workbook", "application/octet-stream")},
    )
    assert response.status_code == 415

def test_xlsx_import_requires_workbook_field():
    response = client.post("/api/workbooks/import", files={"other": ("x.xlsx", b"bad")})
    assert response.status_code == 400

def test_xlsl_inspection_returns_bounded_sheet_preview():
    package = convert_xlsx_to_xlsl(_sample_xlsx(), source_name="sample.xlsx")
    response = client.post(
        "/api/workbooks/inspect",
        files={"workbook": ("sample.xlsl", package, "application/vnd.aura.xlsl")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["valid"] is True
    assert body["sheet_count"] == 1
    assert body["sheets"][0]["name"] == "Overview"
    assert body["sheets"][0]["preview_rows"][1] == ["answer", 42]
    assert body["preview_limit"]["rows_per_sheet"] == 20

def test_xlsl_inspection_rejects_invalid_package():
    response = client.post(
        "/api/workbooks/inspect",
        files={"workbook": ("broken.xlsl", b"not a zip", "application/octet-stream")},
    )
    assert response.status_code == 400

def test_xlsl_inspection_rejects_wrong_extension():
    response = client.post(
        "/api/workbooks/inspect",
        files={"workbook": ("sample.xlsx", b"anything", "application/octet-stream")},
    )
    assert response.status_code == 415
