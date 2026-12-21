"""Safe, read-only structural validation for proposed Aura XLSL packages."""
from __future__ import annotations

import json
import stat
import zipfile
from io import BytesIO
from pathlib import PurePosixPath
from typing import Any

MAX_ARCHIVE_BYTES = 25 * 1024 * 1024
MAX_MANIFEST_BYTES = 1024 * 1024
MAX_ENTRIES = 256
SUPPORTED_FORMAT = "aura-xlsl"
SUPPORTED_VERSION = "0.1.0"


def validate_xlsl(data: bytes) -> dict[str, Any]:
    """Validate package structure and manifest without executing package content."""
    errors: list[str] = []
    if not isinstance(data, bytes) or not data:
        return {"valid": False, "errors": ["Package is empty."]}
    if len(data) > MAX_ARCHIVE_BYTES:
        return {"valid": False, "errors": ["Package exceeds the compressed size limit."]}
    try:
        archive = zipfile.ZipFile(BytesIO(data))
    except (zipfile.BadZipFile, OSError):
        return {"valid": False, "errors": ["Input is not a valid ZIP container."]}

    with archive:
        infos = archive.infolist()
        if len(infos) > MAX_ENTRIES:
            return {"valid": False, "errors": ["Package contains too many entries."]}
        names = [item.filename for item in infos]
        if len(names) != len(set(names)):
            errors.append("Package contains duplicate entry paths.")
        total_size = sum(item.file_size for item in infos)
        if total_size > MAX_ARCHIVE_BYTES:
            errors.append("Package exceeds the uncompressed size limit.")

        for item in infos:
            path = PurePosixPath(item.filename)
            mode = item.external_attr >> 16
            if path.is_absolute() or ".." in path.parts or "\\" in item.filename:
                errors.append(f"Unsafe package path: {item.filename}")
            if stat.S_ISLNK(mode):
                errors.append(f"Symbolic links are not allowed: {item.filename}")

        if "manifest.json" not in names:
            errors.append("Required manifest.json is missing.")
            return {"valid": False, "errors": errors}
        manifest_info = archive.getinfo("manifest.json")
        if manifest_info.file_size > MAX_MANIFEST_BYTES:
            errors.append("manifest.json exceeds the size limit.")
            return {"valid": False, "errors": errors}
        try:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError, RuntimeError):
            errors.append("manifest.json must contain valid UTF-8 JSON.")
            return {"valid": False, "errors": errors}

        if not isinstance(manifest, dict):
            errors.append("Manifest root must be a JSON object.")
            return {"valid": False, "errors": errors}
        if manifest.get("format") != SUPPORTED_FORMAT:
            errors.append("Unsupported or missing format identifier.")
        if manifest.get("format_version") != SUPPORTED_VERSION:
            errors.append("Unsupported or missing format_version.")
        if not isinstance(manifest.get("workbook_id"), str) or not manifest["workbook_id"].strip():
            errors.append("workbook_id must be a non-empty string.")

        sheets = manifest.get("sheets")
        if not isinstance(sheets, list):
            errors.append("sheets must be an array.")
        else:
            sheet_ids: set[str] = set()
            for index, sheet in enumerate(sheets):
                if not isinstance(sheet, dict):
                    errors.append(f"sheets[{index}] must be an object.")
                    continue
                sheet_id, name, path_value = sheet.get("id"), sheet.get("name"), sheet.get("path")
                if not isinstance(sheet_id, str) or not sheet_id:
                    errors.append(f"sheets[{index}].id must be a non-empty string.")
                elif sheet_id in sheet_ids:
                    errors.append(f"Duplicate sheet id: {sheet_id}")
                else:
                    sheet_ids.add(sheet_id)
                if not isinstance(name, str) or not name.strip():
                    errors.append(f"sheets[{index}].name must be a non-empty string.")
                if not isinstance(path_value, str) or not path_value:
                    errors.append(f"sheets[{index}].path must be a non-empty string.")
                elif path_value not in names:
                    errors.append(f"Sheet payload is missing: {path_value}")
                else:
                    path = PurePosixPath(path_value)
                    if path.is_absolute() or ".." in path.parts or "\\" in path_value:
                        errors.append(f"Unsafe sheet path: {path_value}")

        return {
            "valid": not errors,
            "errors": errors,
            "format": manifest.get("format"),
            "format_version": manifest.get("format_version"),
            "workbook_id": manifest.get("workbook_id"),
            "sheet_count": len(sheets) if isinstance(sheets, list) else 0,
        }
