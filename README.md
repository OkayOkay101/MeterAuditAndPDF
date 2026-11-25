# PEA Meter Audit & PDF Matcher (`MeterAuditAndPDF`)

[ภาษาไทย](README_TH.md)

Streamlit dashboard for auditing PEA meter reading spreadsheets (`CSV`, `XLSX`, `XLS`) and matching records to local `.pdf` files.

## Requirements

- Python 3.10+ (`tkinter` optional for the local folder picker)
- `streamlit>=1.37.0`, `pandas>=2.2.0`, `openpyxl>=3.1.2` (in `requirements.txt`)

## Setup and run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run run_app.py
```

## Usage

### Data Audit
- Checks rows where `หมายเหตุ` is non-empty while `ผมต จดหน่วย` is not `ผมต จด`.
- Downloads flagged rows as `anomalies.csv` (UTF-8 with BOM).

### Smart PDF Match
- Recursively scans a chosen folder for `.pdf` files and matches `หมายเลข PEA` on numeric boundaries.
- Groups results by Thai month and downloads the match table as `สรุปสถานะไฟล์_PDF_ล่าสุด.csv`.

## Configuration

- `maxUploadSize`: `50` MB in `.streamlit/config.toml` (`DEFAULT_MAX_UPLOAD_BYTES` in `audit_helpers.py`).
- `DEFAULT_MAX_PDF_FILES`: `50000` files per scan in `audit_helpers.py`.
- `PEA_ALLOWED_PDF_ROOT`: optional environment variable to restrict PDF folder scanning to one root directory.
- `PEA_DISABLE_LOCAL_PICKER`: set to `1` to disable the `tkinter` folder picker.
- See [Security & configuration details](docs/security.md) for CSV formula neutralization and path checks.

## Tests

```bash
pytest -q
```

## Project layout

| Path | Purpose |
|---|---|
| `run_app.py` | Streamlit application entry point |
| `audit_helpers.py` | Validation, CSV sanitization, and PDF matching helpers |
| `.streamlit/config.toml` | Streamlit server configuration (`maxUploadSize = 50`) |
| `requirements.txt` | Python dependencies |
| `tests/test_audit_helpers.py` | Unit tests for security and matching helpers |
| `docs/security.md` | Security controls and deployment configuration |
