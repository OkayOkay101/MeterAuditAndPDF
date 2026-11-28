# ระบบตรวจสอบข้อมูลจดหน่วยมิเตอร์ & PDF (`MeterAuditAndPDF`)

[English](README.md) | [ภาษาไทย](README_TH.md)

## ภาพรวม

แดชบอร์ด Streamlit สำหรับตรวจสอบไฟล์ข้อมูลจดหน่วยมิเตอร์ PEA (`CSV`, `XLSX`, `XLS`) และจับคู่รายการกับไฟล์ `.pdf` ในเครื่อง รองรับการสลับภาษาหน้าจอ (`ไทย` / `English`) และมี Demo Mode สำหรับทดลองใช้งาน

## เทคโนโลยีที่ใช้

- Python 3.10+ (`tkinter` สำหรับหน้าต่างเลือกโฟลเดอร์ในเครื่อง หากไม่มีสามารถพิมพ์ Path ได้)
- `streamlit>=1.37.0`, `pandas>=2.2.0`, `openpyxl>=3.1.2` (ตามไฟล์ `requirements.txt`)

## การติดตั้งและใช้งาน

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run run_app.py
```

กดปุ่ม `🧪 โหลดข้อมูลจำลอง (Demo Mode)` ที่แถบด้านซ้าย (สลับภาษา UI ระหว่าง `ไทย` และ `English` ได้ที่ด้านบนแถบซ้าย) หรืออัปโหลด `sample_data/meter_readings_sample.csv` คู่กับโฟลเดอร์ `sample_data/pdfs` เพื่อทดลองใช้งานด้วยข้อมูลสมมติ

## ความสามารถหลัก

### ตรวจสอบความถูกต้องของข้อมูล (Data Audit)
- ตรวจหาแถวที่กรอก `หมายเหตุ` แต่คอลัมน์ `ผมต จดหน่วย` ไม่ได้ระบุเป็น `ผมต จด` แล้วดาวน์โหลดเป็น `anomalies.csv` (UTF-8 with BOM)

![หน้าจอตรวจสอบความถูกต้องของข้อมูล](docs/images/data_audit_th.png)

### สแกนจับคู่ PDF (Smart PDF Match)
- สแกนไฟล์ `.pdf` ในโฟลเดอร์ที่เลือก จับคู่ `หมายเลข PEA` แบบตรวจขอบเขตตัวเลข จัดกลุ่มตามเดือนภาษาไทย และดาวน์โหลดตารางสรุปเป็น `สรุปสถานะไฟล์_PDF_ล่าสุด.csv` (UTF-8 with BOM)

![หน้าจอสแกนจับคู่ PDF](docs/images/pdf_match_th.png)

## การตั้งค่า

- `maxUploadSize`: `50` MB ใน `.streamlit/config.toml` (`DEFAULT_MAX_UPLOAD_BYTES` ใน `audit_helpers.py`)
- `DEFAULT_MAX_PDF_FILES`: `50000` ไฟล์ต่อการสแกน ใน `audit_helpers.py`
- `PEA_ALLOWED_PDF_ROOT`: ตัวแปรสภาพแวดล้อมสำหรับจำกัดขอบเขตโฟลเดอร์สแกน PDF
- `PEA_DISABLE_LOCAL_PICKER`: ตั้งเป็น `1` เพื่อปิดปุ่มเลือกโฟลเดอร์ผ่าน `tkinter`
- ดูรายละเอียดการป้องกัน CSV Injection และการตรวจ Path ที่ [คู่มือความปลอดภัยและการตั้งค่า](docs/security_th.md)

## การทดสอบ

```bash
pytest -q
```

## โครงสร้างโปรเจกต์

| เส้นทาง | หน้าที่ |
|---|---|
| `run_app.py` | ไฟล์หลักของแอปพลิเคชัน Streamlit |
| `audit_helpers.py` | ฟังก์ชันตรวจสอบความปลอดภัย, ล้างค่า CSV และจับคู่ PDF |
| `ui_texts.py` | ข้อความหน้าจอ UI สองภาษา (`th` และ `en`) |
| `.streamlit/config.toml` | ค่าคอนฟิกเซิร์ฟเวอร์ Streamlit (`maxUploadSize = 50`) |
| `requirements.txt` | รายการแพ็กเกจ Python |
| `sample_data/` | ไฟล์ CSV และ PDF สมมติสำหรับ Demo Mode |
| `tests/test_audit_helpers.py` | Unit tests สำหรับความปลอดภัย, การจับคู่ และข้อมูลจำลอง |
| `docs/security_th.md` | รายละเอียดความปลอดภัยและการตั้งค่า |

## สัญญาอนุญาต

ยังไม่มีไฟล์ใบอนุญาต (`LICENSE`) ในโปรเจกต์
