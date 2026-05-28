import streamlit as st
import pandas as pd
import os
import re
import tkinter as tk
from tkinter import filedialog

# ----------------------------------------
# 1. การตั้งค่าหน้าเว็บ (Pro UI)
# ----------------------------------------
st.set_page_config(
    page_title="PEA Audit System | ระบบตรวจสอบมิเตอร์",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ปรับแต่ง CSS เล็กน้อยเพื่อความสวยงาม
st.markdown("""
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #6200EA; margin-bottom: 0px; }
    .sub-header { font-size: 1.1rem; color: #555; margin-bottom: 20px; }
    .metric-card { background-color: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 5px solid #6200EA; }
    </style>
""", unsafe_allow_html=True)

# ----------------------------------------
# 2. ระบบจัดการข้อมูล "เดือน" (แปลงชื่อ & เรียงลำดับ)
# ----------------------------------------
MONTH_MAPPING = {
    "1": "มกราคม", "01": "มกราคม", "ม.ค.": "มกราคม", "มกราคม": "มกราคม",
    "2": "กุมภาพันธ์", "02": "กุมภาพันธ์", "ก.พ.": "กุมภาพันธ์", "กุมภาพันธ์": "กุมภาพันธ์",
    "3": "มีนาคม", "03": "มีนาคม", "มี.ค.": "มีนาคม", "มีนาคม": "มีนาคม",
    "4": "เมษายน", "04": "เมษายน", "เม.ย.": "เมษายน", "เมษายน": "เมษายน",
    "5": "พฤษภาคม", "05": "พฤษภาคม", "พ.ค.": "พฤษภาคม", "พฤษภาคม": "พฤษภาคม",
    "6": "มิถุนายน", "06": "มิถุนายน", "มิ.ย.": "มิถุนายน", "มิถุนายน": "มิถุนายน",
    "7": "กรกฎาคม", "07": "กรกฎาคม", "ก.ค.": "กรกฎาคม", "กรกฎาคม": "กรกฎาคม",
    "8": "สิงหาคม", "08": "สิงหาคม", "ส.ค.": "สิงหาคม", "สิงหาคม": "สิงหาคม",
    "9": "กันยายน", "09": "กันยายน", "ก.ย.": "กันยายน", "กันยายน": "กันยายน",
    "10": "ตุลาคม", "ต.ค.": "ตุลาคม", "ตุลาคม": "ตุลาคม",
    "11": "พฤศจิกายน", "พ.ย.": "พฤศจิกายน", "พฤศจิกายน": "พฤศจิกายน",
    "12": "ธันวาคม", "ธ.ค.": "ธันวาคม", "ธันวาคม": "ธันวาคม",
}

# ลำดับปฏิทินสำหรับนำไป Sort
MONTH_ORDER = {
    "มกราคม": 1, "กุมภาพันธ์": 2, "มีนาคม": 3, "เมษายน": 4,
    "พฤษภาคม": 5, "มิถุนายน": 6, "กรกฎาคม": 7, "สิงหาคม": 8,
    "กันยายน": 9, "ตุลาคม": 10, "พฤศจิกายน": 11, "ธันวาคม": 12,
    "ทั้งหมด": 13, "ไม่ระบุเดือน": 99
}

def clean_month_name(text):
    text = str(text).strip()
    if text in ["nan", "", "None", "-"]: return "ไม่ระบุเดือน"
    match = re.search(r'[-/](\d{1,2})[-/]\d{4}', text)
    if match:
        m_num = str(int(match.group(1)))
        if m_num in MONTH_MAPPING: return MONTH_MAPPING[m_num]
    for key, full_name in MONTH_MAPPING.items():
        if not key.isnumeric() and key in text: return full_name
    if text.isnumeric() and str(int(text)) in MONTH_MAPPING:
        return MONTH_MAPPING[str(int(text))]
    return text

def sort_months_chronologically(month_list):
    """ฟังก์ชันเรียงเดือนตามปฏิทิน"""
    return sorted(month_list, key=lambda x: MONTH_ORDER.get(x, 100))

# ----------------------------------------
# 3. ฟังก์ชันระบบ (เลือกโฟลเดอร์ & โหลดไฟล์)
# ----------------------------------------
def select_folder():
    root = tk.Tk()
    root.withdraw()
    root.wm_attributes('-topmost', 1)
    folder_path = filedialog.askdirectory(master=root, title="เลือกโฟลเดอร์ที่เก็บไฟล์ PDF")
    root.destroy()
    return folder_path

@st.cache_data
def load_data(uploaded_file):
    file_extension = uploaded_file.name.split('.')[-1].lower()
    df = None
    if file_extension == 'csv':
        for enc in ["utf-8-sig", "cp874", "tis-620", "utf-8"]:
            try:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding=enc)
                break
            except Exception: continue
    elif file_extension in ['xlsx', 'xls']:
        uploaded_file.seek(0)
        df = pd.read_excel(uploaded_file)
    if df is not None: df.columns = df.columns.str.strip()
    return df

def convert_df_to_csv(df):
    return df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')

# ----------------------------------------
# 4. ส่วนหน้าจอและเมนูด้านซ้าย (Sidebar)
# ----------------------------------------
if 'pdf_folder_path' not in st.session_state:
    st.session_state.pdf_folder_path = ""

with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/th/thumb/a/a2/Provincial_Electricity_Authority_Logo.svg/1200px-Provincial_Electricity_Authority_Logo.svg.png", width=100)
    st.markdown("### ⚙️ แผงควบคุม (Control Panel)")
    
    st.markdown("#### 1. อัปโหลดข้อมูล")
    uploaded_file = st.file_uploader("ไฟล์ CSV หรือ Excel", type=["csv", "xlsx", "xls"], label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("#### 2. เลือกโฟลเดอร์ PDF")
    if st.button("📁 คลิกเบราว์โฟลเดอร์", use_container_width=True):
        selected = select_folder()
        if selected: st.session_state.pdf_folder_path = selected
    folder_path = st.text_input("Path:", value=st.session_state.pdf_folder_path, placeholder="C:/Users/.../PDFs")
    
    st.markdown("---")
    st.markdown("#### 3. ตั้งค่าการจัดกลุ่มเดือน")
    group_method = st.selectbox("เลือกรูปแบบ:", [
        "แยกตามชื่อโฟลเดอร์ย่อย",
        "แยกตามคอลัมน์ใน Excel",
        "ไม่แยก (รวมทั้งหมด)"
    ])
    
    month_col = None
    if uploaded_file is not None and group_method == "แยกตามคอลัมน์ใน Excel":
        temp_df = load_data(uploaded_file)
        if temp_df is not None:
            month_col = st.selectbox("เลือกคอลัมน์เดือน/วันที่:", temp_df.columns)

# ----------------------------------------
# 5. ส่วนแสดงผลหลัก (Main Dashboard)
# ----------------------------------------
st.markdown('<p class="main-header">⚡ ระบบตรวจสอบข้อมูลจดหน่วยมิเตอร์ & PDF</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">โปรแกรมตรวจสอบความสอดคล้องของข้อมูล และสแกนจับคู่ไฟล์อัตโนมัติ</p>', unsafe_allow_html=True)

if uploaded_file is None:
    st.info("👈 กรุณาอัปโหลดไฟล์ข้อมูล (CSV หรือ Excel) จากเมนูด้านซ้ายเพื่อเริ่มต้นใช้งาน")
else:
    df = load_data(uploaded_file)
    if df is None:
        st.error("❌ ไม่สามารถอ่านไฟล์ได้ โปรดตรวจสอบรูปแบบไฟล์")
    else:
        # สรุปภาพรวมบนสุด
        col1, col2 = st.columns(2)
        col1.metric("📄 จำนวนข้อมูลทั้งหมด", f"{len(df):,} รายการ")
        if folder_path and os.path.isdir(folder_path):
            pdf_count = sum(len(files) for r, d, files in os.walk(folder_path) for f in files if f.lower().endswith('.pdf'))
            col2.metric("📁 ไฟล์ PDF ในโฟลเดอร์ที่เลือก", f"{pdf_count:,} ไฟล์")

        # แยกแท็บการทำงาน
        tab_audit, tab_pdf = st.tabs(["📊 ตรวจสอบความถูกต้อง (Data Audit)", "🔍 สแกนจับคู่ PDF (Smart Match)"])
        
        # ==========================================
        # TAB 1: Data Audit
        # ==========================================
        with tab_audit:
            st.markdown("#### ตรวจสอบคอลัมน์ 'หมายเหตุ' และ 'ผมต จดหน่วย'")
            if "ผมต จดหน่วย" in df.columns and "หมายเหตุ" in df.columns:
                df['หมายเหตุ_clean'] = df['หมายเหตุ'].fillna('').astype(str).str.strip()
                df['ผมต_จดหน่วย_clean'] = df['ผมต จดหน่วย'].fillna('').astype(str).str.strip()
                
                anomaly_cond = ((df['หมายเหตุ_clean'] != '') & (df['ผมต_จดหน่วย_clean'] != 'ผมต จด') & 
                               (df['ผมต_จดหน่วย_clean'] != '') & (df['ผมต_จดหน่วย_clean'] != 'nan'))
                anomalies_df = df[anomaly_cond]
                
                if anomalies_df.empty:
                    st.success("✅ สมบูรณ์แบบ! ไม่พบความผิดปกติ ข้อมูลสอดคล้องกันดีมาก")
                else:
                    st.error(f"⚠️ พบข้อสังเกต {len(anomalies_df):,} รายการ: มีการระบุหมายเหตุอุปสรรค แต่ไม่ได้ตั้งสถานะเป็น 'ผมต จด'")
                    show_cols = ["ลำดับ", "หมายเลข PEA", "ชื่อ-นามสกุล", "หมายเหตุ", "ผมต จดหน่วย"]
                    av_cols = [c for c in show_cols if c in anomalies_df.columns]
                    st.dataframe(anomalies_df[av_cols], use_container_width=True, hide_index=True)
                    st.download_button("📥 ดาวน์โหลดรายการผิดปกติ (CSV)", convert_df_to_csv(anomalies_df[av_cols]), "anomalies.csv", "text/csv")
            else:
                st.warning("ไม่พบคอลัมน์ 'ผมต จดหน่วย' หรือ 'หมายเหตุ' ในไฟล์นี้ ข้ามการตรวจสอบ")

        # ==========================================
        # TAB 2: PDF Matching
        # ==========================================
        with tab_pdf:
            st.markdown("#### จับคู่ 'หมายเลข PEA' กับชื่อไฟล์ PDF ในโฟลเดอร์")
            if "หมายเลข PEA" not in df.columns:
                st.error("❌ ไม่พบคอลัมน์ 'หมายเลข PEA' ในไฟล์ข้อมูล ไม่สามารถสแกนได้")
            elif not folder_path or not os.path.isdir(folder_path):
                st.warning("👈 กรุณาเลือกโฟลเดอร์ที่เก็บไฟล์ PDF จากเมนูด้านซ้ายก่อนครับ")
            else:
                if st.button("🚀 เริ่มต้นสแกนและจับคู่ข้อมูล", type="primary", use_container_width=True):
                    
                    with st.status("กำลังประมวลผลข้อมูล...", expanded=True) as status:
                        st.write("1. กำลังกวาดสายตาหาไฟล์ PDF ในโฟลเดอร์ทั้งหมด...")
                        pdf_dict = {f: r for r, d, files in os.walk(folder_path) for f in files if f.lower().endswith('.pdf')}
                        
                        st.write("2. กำลังจับคู่หมายเลข PEA และแปลงชื่อเดือน...")
                        def check_pdf(pea):
                            pea_str = str(pea).strip().replace(".0", "")
                            if pea_str in ['nan', '', 'None']: return pd.Series(["ไม่มีข้อมูล PEA", "-", "-", "ไม่ระบุเดือน"])
                            for pdf_name, pdf_folder in pdf_dict.items():
                                if pea_str in pdf_name:
                                    folder_name = os.path.basename(pdf_folder)
                                    return pd.Series(["✅ พบไฟล์", pdf_name, folder_name, clean_month_name(folder_name)])
                            return pd.Series(["❌ ไม่พบไฟล์", "-", "-", "ไม่ระบุเดือน"])

                        df_result = df.copy()
                        df_result[['สถานะ PDF', 'ชื่อไฟล์ PDF ที่พบ', 'ชื่อโฟลเดอร์เดิม', 'เดือน(จัดกลุ่ม)']] = df_result["หมายเลข PEA"].apply(check_pdf)
                        
                        # นำการตั้งค่าการจัดกลุ่มมาปรับใช้
                        if group_method == "แยกตามคอลัมน์ใน Excel" and month_col:
                            df_result['เดือน(จัดกลุ่ม)'] = df_result[month_col].apply(clean_month_name)
                        elif group_method == "ไม่แยก (รวมทั้งหมด)":
                            df_result['เดือน(จัดกลุ่ม)'] = "ทั้งหมด"
                            
                        status.update(label="ประมวลผลเสร็จสิ้น!", state="complete", expanded=False)

                    # สรุป Metrics หลังรันเสร็จ
                    found = len(df_result[df_result['สถานะ PDF'] == '✅ พบไฟล์'])
                    missing = len(df_result[df_result['สถานะ PDF'] == '❌ ไม่พบไฟล์'])
                    c1, c2, c3 = st.columns(3)
                    c1.metric("🟢 จับคู่สำเร็จ (พบไฟล์)", f"{found:,} รายการ")
                    c2.metric("🔴 ขาดหาย (ไม่พบไฟล์)", f"{missing:,} รายการ")
                    
                    st.markdown("---")
                    res_tab1, res_tab2 = st.tabs(["🔴 รายชื่อที่ไม่พบไฟล์ (ต้องตามงาน)", "🟢 รายการที่จับคู่สำเร็จ"])
                    
                    # ----------------------------------------
                    # แสดงผลรายการ "ไม่พบไฟล์" (พร้อมจัดเรียงเดือน)
                    # ----------------------------------------
                    with res_tab1:
                        missing_df = df_result[df_result['สถานะ PDF'] == '❌ ไม่พบไฟล์']
                        if missing_df.empty:
                            st.success("🎉 ยินดีด้วย! มีไฟล์ PDF ครบทุกรายการ")
                        else:
                            cols = ["ลำดับ", "หมายเลข PEA", "ชื่อ-นามสกุล", "สถานะ PDF"]
                            if group_method == "แยกตามคอลัมน์ใน Excel" and month_col: cols.append(month_col)
                            av_cols = [c for c in cols if c in missing_df.columns]
                            
                            if group_method == "แยกตามคอลัมน์ใน Excel":
                                sorted_months = sort_months_chronologically(missing_df['เดือน(จัดกลุ่ม)'].unique())
                                for m in sorted_months:
                                    m_data = missing_df[missing_df['เดือน(จัดกลุ่ม)'] == m]
                                    with st.expander(f"📅 เดือน: {m} (ไม่เจอไฟล์ {len(m_data)} รายการ)", expanded=True):
                                        st.dataframe(m_data[av_cols], use_container_width=True, hide_index=True)
                            else:
                                st.dataframe(missing_df[av_cols], use_container_width=True, hide_index=True)

                    # ----------------------------------------
                    # แสดงผลรายการ "พบไฟล์" (พร้อมจัดเรียงเดือน)
                    # ----------------------------------------
                    with res_tab2:
                        found_df = df_result[df_result['สถานะ PDF'] == '✅ พบไฟล์']
                        if found_df.empty:
                            st.warning("ไม่มีรายการไหนที่จับคู่ไฟล์ตรงกันเลย")
                        else:
                            cols = ["ลำดับ", "หมายเลข PEA", "ชื่อ-นามสกุล", "ชื่อไฟล์ PDF ที่พบ", "เดือน(จัดกลุ่ม)", "ชื่อโฟลเดอร์เดิม"]
                            av_cols = [c for c in cols if c in found_df.columns]
                            
                            if group_method != "ไม่แยก (รวมทั้งหมด)":
                                sorted_months = sort_months_chronologically(found_df['เดือน(จัดกลุ่ม)'].unique())
                                for m in sorted_months:
                                    m_data = found_df[found_df['เดือน(จัดกลุ่ม)'] == m]
                                    with st.expander(f"📅 เดือน: {m} (พบไฟล์ {len(m_data)} รายการ)", expanded=True):
                                        st.dataframe(m_data[av_cols], use_container_width=True, hide_index=True)
                            else:
                                st.dataframe(found_df[av_cols], use_container_width=True, hide_index=True)

                    # ปุ่มดาวน์โหลด
                    st.download_button(
                        label="📥 ดาวน์โหลดสรุปผลการจับคู่ทั้งหมด (นำไปกรองใน Excel ต่อได้)",
                        data=convert_df_to_csv(df_result),
                        file_name='สรุปสถานะไฟล์_PDF_ล่าสุด.csv',
                        mime='text/csv',
                        use_container_width=True
                    )