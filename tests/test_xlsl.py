import io
import json
import zipfile

from app.xlsl import validate_xlsl


def package(manifest, payloads=None):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest))
        for path, content in (payloads or {}).items():
            archive.writestr(path, content)
    return stream.getvalue()


def valid_manifest():
    return {
        "format": "aura-xlsl",
        "format_version": "0.1.0",
        "workbook_id": "test-workbook",
        "sheets": [{"id": "sheet-1", "name": "Overview", "path": "workbook/sheets/overview.json"}],
    }


def test_valid_package():
    result = validate_xlsl(package(valid_manifest(), {"workbook/sheets/overview.json": "{}"}))
    assert result["valid"] is True
    assert result["sheet_count"] == 1


def test_rejects_non_zip_input():
    assert validate_xlsl(b"not a zip")["valid"] is False


def test_rejects_missing_sheet_payload():
    result = validate_xlsl(package(valid_manifest()))
    assert result["valid"] is False
    assert any("payload is missing" in error for error in result["errors"])


def test_rejects_duplicate_sheet_ids():
    manifest = valid_manifest()
    manifest["sheets"].append({"id": "sheet-1", "name": "Second", "path": "workbook/sheets/second.json"})
    result = validate_xlsl(package(manifest, {"workbook/sheets/overview.json": "{}", "workbook/sheets/second.json": "{}"}))
    assert any("Duplicate sheet id" in error for error in result["errors"])


def test_rejects_unsupported_format_version():
    manifest = valid_manifest()
    manifest["format_version"] = "9.9.9"
    result = validate_xlsl(package(manifest, {"workbook/sheets/overview.json": "{}"}))
    assert result["valid"] is False
