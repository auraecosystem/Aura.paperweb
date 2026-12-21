"""Read-only XLSX to proposed Aura XLSL v0.1 conversion.

Formulas are preserved as inert formula strings. This module never evaluates
workbook formulas, macros, external links, or embedded code.
"""
from __future__ import annotations

import json
import math
import zipfile
from datetime import date, datetime, time, timedelta
from io import BytesIO
from typing import Any
from uuid import uuid4

from openpyxl import load_workbook

MAX_XLSX_BYTES = 25 * 1024 * 1024
MAX_XLSX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024
MAX_XLSX_ENTRIES = 512
MAX_SHEETS = 250
MAX_CELLS = 500_000


class XlsxImportError(ValueError):
    """Raised when an XLSX workbook exceeds limits or cannot be converted."""


def _json_value(value: Any) -> Any:
    """Convert openpyxl values into stable JSON-compatible values."""
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, timedelta):
        return value.total_seconds()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def convert_xlsx_to_xlsl(
    data: bytes,
    *,
    workbook_id: str | None = None,
    source_name: str = "workbook.xlsx",
) -> bytes:
    """Convert an XLSX byte stream to an XLSL v0.1 ZIP package.

    Values and formula expressions are serialized; formulas are not calculated.
    Styling, charts, macros, external links, images, and other Excel-only
    features are not represented by the v0.1 sheet JSON payload.
    """
    if not isinstance(data, bytes) or not data:
        raise XlsxImportError("XLSX input is empty.")
    if len(data) > MAX_XLSX_BYTES:
        raise XlsxImportError("XLSX input exceeds the compressed size limit.")

    try:
        with zipfile.ZipFile(BytesIO(data)) as archive:
            infos = archive.infolist()
            if len(infos) > MAX_XLSX_ENTRIES:
                raise XlsxImportError("XLSX package contains too many entries.")
            if sum(item.file_size for item in infos) > MAX_XLSX_UNCOMPRESSED_BYTES:
                raise XlsxImportError("XLSX package exceeds the uncompressed size limit.")
            names = set(archive.namelist())
            if "xl/workbook.xml" not in names or "[Content_Types].xml" not in names:
                raise XlsxImportError("Input is not a valid XLSX workbook package.")
            if any(name.startswith("xl/vbaProject") for name in names):
                raise XlsxImportError("Macro-enabled workbooks are not supported.")
    except (zipfile.BadZipFile, OSError) as exc:
        raise XlsxImportError("Input is not a valid XLSX ZIP package.") from exc

    try:
        workbook = load_workbook(BytesIO(data), read_only=True, data_only=False, keep_links=False)
    except Exception as exc:
        raise XlsxImportError("XLSX workbook could not be opened safely.") from exc

    try:
        if len(workbook.worksheets) > MAX_SHEETS:
            raise XlsxImportError("Workbook contains too many worksheets.")
        sheets: list[dict[str, str]] = []
        payloads: dict[str, bytes] = {}
        total_cells = 0

        for index, worksheet in enumerate(workbook.worksheets, start=1):
            rows_count = worksheet.max_row or 0
            columns_count = worksheet.max_column or 0
            total_cells += rows_count * columns_count
            if total_cells > MAX_CELLS:
                raise XlsxImportError("Workbook exceeds the cell limit.")

            sheet_id = f"sheet-{index:04d}"
            payload_path = f"workbook/sheets/{sheet_id}.json"
            rows = [
                [_json_value(value) for value in row]
                for row in worksheet.iter_rows(values_only=True)
            ]
            payload = {
                "sheet_id": sheet_id,
                "name": worksheet.title,
                "dimensions": {"rows": rows_count, "columns": columns_count},
                "rows": rows,
            }
            payloads[payload_path] = json.dumps(
                payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            ).encode("utf-8")
            sheets.append({"id": sheet_id, "name": worksheet.title, "path": payload_path})

        manifest = {
            "format": "aura-xlsl",
            "format_version": "0.1.0",
            "workbook_id": workbook_id or f"workbook-{uuid4().hex}",
            "source": {"name": source_name, "format": "xlsx"},
            "sheets": sheets,
        }
    finally:
        workbook.close()

    output = BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "manifest.json",
            json.dumps(manifest, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8"),
        )
        for path, payload in payloads.items():
            archive.writestr(path, payload)
    return output.getvalue()
