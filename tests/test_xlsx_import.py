import io
import json
import zipfile

import pytest
from openpyxl import Workbook

from app.xlsx_import import XlsxImportError, convert_xlsx_to_xlsl
from app.xlsl import validate_xlsl


def make_xlsx():
    workbook = Workbook()
    overview = workbook.active
    overview.title = "Overview"
    overview.append(["Section", "Details"])
    overview.append(["Purpose", "Aura workbook"])
    overview["B3"] = "=1+2"
    data = workbook.create_sheet("Data")
    data.append(["ID", "Name", "Value"])
    data.append([1, "Light", 100])
    stream = io.BytesIO()
    workbook.save(stream)
    return stream.getvalue()


def test_converts_xlsx_to_valid_xlsl_and_preserves_formula_as_text():
    package = convert_xlsx_to_xlsl(make_xlsx(), workbook_id="test-aura")
    result = validate_xlsl(package)
    assert result["valid"] is True
    assert result["sheet_count"] == 2

    with zipfile.ZipFile(io.BytesIO(package)) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        overview = json.loads(archive.read(manifest["sheets"][0]["path"]))
    assert manifest["workbook_id"] == "test-aura"
    assert overview["rows"][2][1] == "=1+2"


def test_rejects_empty_input():
    with pytest.raises(XlsxImportError, match="empty"):
        convert_xlsx_to_xlsl(b"")


def test_rejects_non_xlsx_zip():
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("not-workbook.txt", "no")
    with pytest.raises(XlsxImportError, match="valid XLSX"):
        convert_xlsx_to_xlsl(stream.getvalue())
