from app.catalog import CATALOG, search_catalog

def test_catalog_has_unique_paths():
    paths = [item["path"] for item in CATALOG]
    assert len(paths) == len(set(paths))

def test_search_is_case_insensitive():
    results = search_catalog("XLSL")
    assert any(item["title"] == "XLSL format" for item in results)

def test_empty_search_returns_catalog():
    assert search_catalog("") == CATALOG

def test_catalog_does_not_claim_execution():
    assert all(item["status"] != "implemented" for item in CATALOG)
