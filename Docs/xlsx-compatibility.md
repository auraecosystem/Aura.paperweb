# XLSX compatibility adapter

`app/xlsx_import.py` provides a read-only XLSX-to-XLSL v0.1 conversion function:
`convert_xlsx_to_xlsl(data: bytes) -> bytes`.

## Conversion contract

- Reads `.xlsx` packages with `openpyxl` in read-only mode.
- Preserves worksheet order, names, rectangular cell values, and formula expressions.
- Formula expressions are stored as strings; they are never evaluated.
- Emits a ZIP package with `manifest.json` and JSON sheet payloads.
- Uses size, entry-count, sheet-count, and cell-count limits before conversion.
- Rejects macro-enabled workbooks.

## Not preserved in v0.1

Cell formatting, charts, images, macros, external links, pivot tables, data validation, conditional formatting, named ranges, and other advanced Excel metadata are not represented. The adapter is a data migration path, not a lossless Excel round-trip implementation. Export back to XLSX is not implemented.

## Usage

```bash
python -m pip install -e .
```

```python
from pathlib import Path
from app.xlsx_import import convert_xlsx_to_xlsl

source = Path("Aura.xlsx").read_bytes()
package = convert_xlsx_to_xlsl(source, source_name="Aura.xlsx")
Path("Aura.xlsl").write_bytes(package)
```

All workbook content remains inert data. Formula evaluation and execution are out of scope.
