# ระบบตรวจสอบข้อมูลจดหน่วยมิเตอร์ & PDF (`MeterAuditAndPDF`)

[English](README.md)

แดชบอร์ด Streamlit สำหรับตรวจสอบไฟล์ข้อมูลจดหน่วยมิเตอร์ PEA (`CSV`, `XLSX`, `XLS`) และจับคู่รายการกับไฟล์ `.pdf` ในเครื่อง

## ข้อกำหนดระบบ

- Python 3.10+ (`tkinter` สำหรับหน้าต่างเลือกโฟลเดอร์ในเครื่อง หากไม่มีสามารถพิมพ์ Path ได้)
- `streamlit>=1.37.0`, `pandas>=2.2.0`, `openpyxl>=3.1.2` (ตามไฟล์ `requirements.txt`)

## ติดตั้งและใช้งาน

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run run_app.py
```

## การใช้งาน

### ตรวจสอบความถูกต้องของข้อมูล (Data Audit)
- ตรวจหาแถวที่กรอก `หมายเหตุ` แต่คอลัมน์ `ผมต จดหน่วย` ไม่ได้ระบุเป็น `ผมต จด`
- ดาวน์โหลดรายการผิดปกติเป็นไฟล์ `anomalies.csv` (UTF-8 with BOM)

### สแกนจับคู่ PDF (Smart PDF Match)
- สแกนไฟล์ `.pdf` ในโฟลเดอร์ที่เลือกแบบรวมโฟลเดอร์ย่อย แล้วจับคู่ `หมายเลข PEA` โดยตรวจขอบเขตตัวเลข
- จัดกลุ่มผลลัพธ์ตามเดือนภาษาไทย และดาวน์โหลดตารางสรุปเป็นไฟล์ `สรุปสถานะไฟล์_PDF_ล่าสุด.csv`

## การตั้งค่า

- `maxUploadSize`: `50` MB ใน `.streamlit/config.toml` (`DEFAULT_MAX_UPLOAD_BYTES` ใน `audit_helpers.py`)
- `DEFAULT_MAX_PDF_FILES`: `50000` ไฟล์ต่อการสแกน ใน `audit_helpers.py`
- `PEA_ALLOWED_PDF_ROOT`: ตัวแปรสภาพแวดล้อมสำหรับจำกัดขอบเขตโฟลเดอร์สแกน PDF
- `PEA_DISABLE_LOCAL_PICKER`: ตั้งเป็น `1` เพื่อปิดปุ่มเลือกโฟลเดอร์ผ่าน `tkinter`
- ดูรายละเอียดการป้องกัน CSV Injection และการตรวจ Path ที่ [คู่มือความปลอดภัยและการตั้งค่า](docs/security.md)

## การทดสอบ

```bash
pytest -q
```

## โครงสร้างโปรเจกต์

| เส้นทาง | หน้าที่ |
|---|---|
| `run_app.py` | ไฟล์หลักของแอปพลิเคชัน Streamlit |
| `audit_helpers.py` | ฟังก์ชันตรวจสอบความปลอดภัย, ล้างค่า CSV และจับคู่ PDF |
| `.streamlit/config.toml` | ค่าคอนฟิกเซิร์ฟเวอร์ Streamlit (`maxUploadSize = 50`) |
| `requirements.txt` | รายการแพ็กเกจ Python |
| `tests/test_audit_helpers.py` | Unit tests สำหรับฟังก์ชันความปลอดภัยและการจับคู่ |
| `docs/security.md` | รายละเอียดความปลอดภัยและการตั้งค่า (มีลิงก์ภาษาไทยในหน้า) |
