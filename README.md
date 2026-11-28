# PEA Meter Audit & PDF Matcher (`MeterAuditAndPDF`)

[English](README.md) | [ภาษาไทย](README_TH.md)

## Overview

Streamlit dashboard for auditing PEA meter reading spreadsheets (`CSV`, `XLSX`, `XLS`) and matching records to local `.pdf` files, with a bilingual (`ไทย` / `English`) UI toggle and built-in Demo Mode.

## Tech Stack

- Python 3.10+ (`tkinter` optional for the local folder picker)
- `streamlit>=1.37.0`, `pandas>=2.2.0`, `openpyxl>=3.1.2` (in `requirements.txt`)

## Setup and Usage

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run run_app.py
```

Click `🧪 โหลดข้อมูลจำลอง (Demo Mode)` in the sidebar (switch UI language between `ไทย` and `English` at the top of the sidebar) or upload `sample_data/meter_readings_sample.csv` with `sample_data/pdfs`.

## Features

### Data Audit
- Checks rows where `หมายเหตุ` is non-empty while `ผมต จดหน่วย` is not `ผมต จด`, and downloads `anomalies.csv` (UTF-8 with BOM).

![Data Audit](docs/images/data_audit_en.png)

### Smart PDF Match
- Recursively scans a folder for `.pdf` files, matches `หมายเลข PEA` on numeric boundaries, groups by Thai month, and downloads `สรุปสถานะไฟล์_PDF_ล่าสุด.csv` (UTF-8 with BOM).

![Smart PDF Match](docs/images/pdf_match_en.png)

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

## Project Structure

| Path | Purpose |
|---|---|
| `run_app.py` | Streamlit application entry point |
| `audit_helpers.py` | Validation, CSV sanitization, and PDF matching helpers |
| `ui_texts.py` | Bilingual UI strings (`th` and `en`) |
| `.streamlit/config.toml` | Streamlit server configuration (`maxUploadSize = 50`) |
| `requirements.txt` | Python dependencies |
| `sample_data/` | Synthetic CSV and dummy PDFs for Demo Mode |
| `tests/test_audit_helpers.py` | Unit tests for security, matching, and demo data |
| `docs/security.md` | Security controls and deployment configuration |

## License

No license file is currently included in this repository.
