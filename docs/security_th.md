# ความปลอดภัยและการตั้งค่าสำหรับใช้งานจริง

[English](security.md)

## มาตรการความปลอดภัยที่ใช้งานอยู่

1. **ป้องกัน CSV / Excel Formula Injection (`audit_helpers.py`)**
   - `sanitize_csv_cell()` เติมเครื่องหมาย `'` นำหน้าค่าข้อความและชื่อคอลัมน์ที่ขึ้นต้นด้วย `=`, `+`, `-`, `@`, tab หรือ carriage return ก่อนส่งออกผ่าน `convert_df_to_csv()`
2. **ตรวจสอบเส้นทางโฟลเดอร์ (`validate_pdf_folder` และ `collect_pdf_files`)**
   - ปฏิเสธ Network/UNC Path (`_is_unc_or_network_path`) เพื่อป้องกันการเชื่อม SMB/NTLM ออกนอกเครื่องบน Windows
   - แปลง Path เป็นรูปแบบจริงด้วย `Path.resolve(strict=True)` และปฏิเสธ Root Directory
   - สแกนแบบไม่ตาม symlink (`followlinks=False`) และจำกัดสูงสุด `DEFAULT_MAX_PDF_FILES` (`50000` ไฟล์)
3. **จำกัดขนาดอัปโหลดและจัดการ Error (`run_app.py` และ `.streamlit/config.toml`)**
   - จำกัดขนาดไฟล์ที่ 50 MB (`maxUploadSize = 50` และ `DEFAULT_MAX_UPLOAD_BYTES`) และจัดการข้อผิดพลาดของไฟล์ Excel โดยไม่แสดง traceback
4. **รองรับการรันบนเซิร์ฟเวอร์แบบ Headless (`_can_use_tk_picker`)**
   - ครอบการ import `tkinter` และปิดปุ่มเลือกโฟลเดอร์อัตโนมัติบน Linux ที่ไม่มีหน้าจอ หรือเมื่อตั้งค่า `PEA_DISABLE_LOCAL_PICKER=1`
5. **จับคู่หมายเลข PEA แบบตรวจขอบเขตตัวเลข (`normalize_pea_id` และ `find_matching_pdf`)**
   - ตัดเฉพาะ `.0` ท้ายสตริง (`re.sub(r"\.0+$", "", ...)`) และจับคู่ด้วยขอบเขตตัวเลข (`(?<!\d)...(?!\d)`)
