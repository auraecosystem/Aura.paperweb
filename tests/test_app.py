from starlette.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_reports_capability_boundary():
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["capabilities"]["catalogue_search"] is True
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


def test_stylesheet_source_contains_theme_and_accessibility_rules():
    from pathlib import Path

    css_path = Path(__file__).resolve().parents[1] / "static" / "css" / "style.css"
    css = css_path.read_text(encoding="utf-8")
    assert ".theme-toggle" in css
    assert '[data-theme="light"]' in css
    assert "prefers-reduced-motion" in css
    assert "forced-colors" in css
