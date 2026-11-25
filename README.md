# PEA Meter Audit & PDF Matcher (`MeterAuditAndPDF`)

[ภาษาไทย](README_TH.md)

Streamlit dashboard for auditing PEA meter reading spreadsheets (`CSV`, `XLSX`, `XLS`) and matching records to local `.pdf` files.

## Requirements

- Python 3.10+ (with `tkinter` optional for the local folder picker dialog)
- Dependencies listed in `requirements.txt` (`streamlit`, `pandas`, `openpyxl`)

## Setup and run

Create a virtual environment, install dependencies, and start the Streamlit app:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run run_app.py
```

## Features

### Data Audit
- Checks rows that have a non-empty `หมายเหตุ` column while `ผมต จดหน่วย` is not set to `ผมต จด`.
- Downloads flagged rows as `anomalies.csv` (UTF-8 with BOM).

### Smart PDF Match
- Scans a chosen folder recursively for `.pdf` files and matches each `หมายเลข PEA` against PDF filenames using numeric-boundary matching.
- Groups results by Thai month (`แยกตามชื่อโฟลเดอร์ย่อย`, `แยกตามคอลัมน์ใน Excel`, or `ไม่แยก (รวมทั้งหมด)`).
- Downloads the full match table as `สรุปสถานะไฟล์_PDF_ล่าสุด.csv` (UTF-8 with BOM).

## Security & configuration

- **CSV formula injection protection:** Exported CSV cells and headers starting with `=`, `+`, `-`, `@`, `\t`, or `\r` are prefixed with `'` to prevent spreadsheet formula execution.
- **Folder validation:** Rejects UNC/network paths (`\\server\share`), filesystem roots (`C:\`, `/`), and symlinks (`followlinks=False`), with a 50,000-file scan cap.
- **Upload size limit:** Configured to 50 MB in `.streamlit/config.toml` and enforced in `load_data()`.
- **Optional environment variables (for shared/server deployments):**
  - `PEA_ALLOWED_PDF_ROOT`: Restricts PDF folder scanning to subdirectories under the specified root path.
  - `PEA_DISABLE_LOCAL_PICKER=1`: Disables the local `tkinter` folder picker button (auto-disabled on headless Linux).

## Testing

```bash
pytest -q
```

## Project layout

| Path | Purpose |
|---|---|
| `run_app.py` | Streamlit application entry point |
| `audit_helpers.py` | Security validation, CSV sanitization, and PDF matching helpers |
| `.streamlit/config.toml` | Streamlit server configuration (50 MB upload limit) |
| `requirements.txt` | Python package requirements |
| `tests/test_audit_helpers.py` | Unit tests for security and matching helpers |
