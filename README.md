# PEA Meter Audit & PDF Matcher (`MeterAuditAndPDF`)

[ภาษาไทย](README_TH.md)

Streamlit dashboard for auditing PEA meter reading spreadsheets (`CSV`, `XLSX`, `XLS`) and matching records to local `.pdf` files.

## Requirements

- Python 3 with `tkinter` (used for the folder picker dialog)
- `streamlit`, `pandas`, `openpyxl`

## Setup and run

Create a virtual environment, install dependencies, and start the Streamlit app:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install streamlit pandas openpyxl
streamlit run run_app.py
```

## Features

### Data Audit
- Checks rows that have a non-empty `หมายเหตุ` column while `ผมต จดหน่วย` is not set to `ผมต จด`.
- Downloads flagged rows as `anomalies.csv` (UTF-8 with BOM).

### Smart PDF Match
- Scans a chosen folder recursively for `.pdf` files and matches each `หมายเลข PEA` against PDF filenames.
- Groups results by Thai month (`แยกตามชื่อโฟลเดอร์ย่อย`, `แยกตามคอลัมน์ใน Excel`, or `ไม่แยก (รวมทั้งหมด)`).
- Downloads the full match table as `สรุปสถานะไฟล์_PDF_ล่าสุด.csv` (UTF-8 with BOM).

## Project layout

| Path | Purpose |
|---|---|
| `run_app.py` | Streamlit application entry point |
