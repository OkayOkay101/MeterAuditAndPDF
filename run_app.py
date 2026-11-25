import os
import re
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

try:
    import tkinter as tk
    from tkinter import filedialog
    TK_AVAILABLE = True
except ImportError:
    tk = None  # type: ignore[assignment]
    filedialog = None  # type: ignore[assignment]
    TK_AVAILABLE = False

from audit_helpers import (
    DEFAULT_MAX_UPLOAD_BYTES,
    collect_pdf_files,
    convert_df_to_csv,
    find_matching_pdf,
    normalize_pea_id,
    validate_pdf_folder,
)
from ui_texts import get_text

# ----------------------------------------
# 1. การตั้งค่าหน้าเว็บ (Pro UI)
# ----------------------------------------
st.set_page_config(
    page_title="PEA Audit System | ระบบตรวจสอบมิเตอร์",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #6200EA; margin-bottom: 0px; }
    .sub-header { font-size: 1.1rem; color: #555; margin-bottom: 20px; }
    .metric-card { background-color: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 5px solid #6200EA; }
    </style>
    """,
    unsafe_allow_html=True,
)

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

MONTH_ORDER = {
    "มกราคม": 1, "กุมภาพันธ์": 2, "มีนาคม": 3, "เมษายน": 4,
    "พฤษภาคม": 5, "มิถุนายน": 6, "กรกฎาคม": 7, "สิงหาคม": 8,
    "กันยายน": 9, "ตุลาคม": 10, "พฤศจิกายน": 11, "ธันวาคม": 12,
    "ทั้งหมด": 13, "ไม่ระบุเดือน": 99,
}


def clean_month_name(text):
    text = str(text).strip()
    if text in ["nan", "", "None", "-"]:
        return "ไม่ระบุเดือน"
    match = re.search(r"[-/](\d{1,2})[-/]\d{4}", text)
    if match:
        m_num = str(int(match.group(1)))
        if m_num in MONTH_MAPPING:
            return MONTH_MAPPING[m_num]
    for key, full_name in MONTH_MAPPING.items():
        if not key.isnumeric() and key in text:
            return full_name
    if text.isnumeric() and str(int(text)) in MONTH_MAPPING:
        return MONTH_MAPPING[str(int(text))]
    return text


def sort_months_chronologically(month_list):
    """ฟังก์ชันเรียงเดือนตามปฏิทิน"""
    return sorted(month_list, key=lambda x: MONTH_ORDER.get(x, 100))


# ----------------------------------------
# 3. ฟังก์ชันระบบ (เลือกโฟลเดอร์ & โหลดไฟล์)
# ----------------------------------------
def _can_use_tk_picker() -> bool:
    if not TK_AVAILABLE:
        return False
    if os.environ.get("PEA_DISABLE_LOCAL_PICKER", "").strip() == "1":
        return False
    if sys.platform.startswith("linux") and not (
        os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    ):
        return False
    return True


def select_folder():
    if not _can_use_tk_picker():
        return None
    try:
        root = tk.Tk()
        root.withdraw()
        root.wm_attributes("-topmost", 1)
        folder_path = filedialog.askdirectory(master=root, title="เลือกโฟลเดอร์ที่เก็บไฟล์ PDF")
        root.destroy()
        return folder_path
    except Exception:
        return None


@st.cache_data
def load_data(uploaded_file):
    file_size = getattr(uploaded_file, "size", None)
    if file_size is not None and file_size > DEFAULT_MAX_UPLOAD_BYTES:
        return None

    file_extension = uploaded_file.name.rsplit(".", 1)[-1].lower() if "." in uploaded_file.name else ""
    df = None
    if file_extension == "csv":
        for enc in ["utf-8-sig", "cp874", "tis-620", "utf-8"]:
            try:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding=enc)
                break
            except Exception:
                continue
    elif file_extension in ["xlsx", "xls"]:
        try:
            uploaded_file.seek(0)
            df = pd.read_excel(uploaded_file)
        except Exception:
            return None
    if df is not None:
        df.columns = df.columns.str.strip()
    return df


# ----------------------------------------
# 4. ส่วนหน้าจอและเมนูด้านซ้าย (Sidebar)
# ----------------------------------------
if "pdf_folder_path" not in st.session_state:
    st.session_state.pdf_folder_path = ""
if "demo_df" not in st.session_state:
    st.session_state.demo_df = None

SAMPLE_DIR = Path(__file__).resolve().parent / "sample_data"
SAMPLE_CSV = SAMPLE_DIR / "meter_readings_sample.csv"
SAMPLE_PDF_DIR = SAMPLE_DIR / "pdfs"

with st.sidebar:
    lang_choice = st.radio("🌐 ภาษา / Language", ["ไทย", "English"], horizontal=True)
    lang = "en" if lang_choice == "English" else "th"

    st.markdown(get_text(lang, "sidebar_title"))

    if SAMPLE_CSV.is_file() and SAMPLE_PDF_DIR.is_dir():
        if st.button(get_text(lang, "demo_load"), use_container_width=True):
            demo_loaded = pd.read_csv(SAMPLE_CSV, encoding="utf-8-sig")
            demo_loaded.columns = demo_loaded.columns.str.strip()
            st.session_state.demo_df = demo_loaded
            st.session_state.pdf_folder_path = str(SAMPLE_PDF_DIR)
        if st.session_state.demo_df is not None:
            if st.button(get_text(lang, "demo_clear"), use_container_width=True):
                st.session_state.demo_df = None
                st.session_state.pdf_folder_path = ""

    st.markdown(get_text(lang, "upload_header"))
    uploaded_file = st.file_uploader(
        get_text(lang, "upload_label"),
        type=["csv", "xlsx", "xls"],
        label_visibility="collapsed",
    )
    if uploaded_file is not None and st.session_state.demo_df is not None:
        st.session_state.demo_df = None

    st.markdown("---")
    st.markdown(get_text(lang, "folder_header"))
    if _can_use_tk_picker():
        if st.button(get_text(lang, "browse_btn"), use_container_width=True):
            selected = select_folder()
            if selected:
                st.session_state.pdf_folder_path = selected
            elif selected is None:
                st.warning(get_text(lang, "browse_warn"))
    folder_path = st.text_input(
        get_text(lang, "path_label"),
        value=st.session_state.pdf_folder_path,
        placeholder="C:/Users/.../PDFs",
    )

    folder_valid, resolved_folder, folder_err = (False, None, "")
    if folder_path:
        folder_valid, resolved_folder, folder_err = validate_pdf_folder(folder_path)
        if not folder_valid:
            st.error(f"⚠️ {folder_err}")

    st.markdown("---")
    st.markdown(get_text(lang, "group_header"))
    group_options = {
        "folder": get_text(lang, "group_folder"),
        "column": get_text(lang, "group_column"),
        "none": get_text(lang, "group_none"),
    }
    group_key = st.selectbox(
        get_text(lang, "group_label"),
        list(group_options.keys()),
        format_func=lambda k: group_options[k],
    )

    month_col = None
    active_preview_df = load_data(uploaded_file) if uploaded_file is not None else st.session_state.demo_df
    if active_preview_df is not None and group_key == "column":
        month_col = st.selectbox(get_text(lang, "month_col_label"), active_preview_df.columns)

# ----------------------------------------
# 5. ส่วนแสดงผลหลัก (Main Dashboard)
# ----------------------------------------
st.markdown(f'<p class="main-header">{get_text(lang, "main_header")}</p>', unsafe_allow_html=True)
st.markdown(f'<p class="sub-header">{get_text(lang, "sub_header")}</p>', unsafe_allow_html=True)

if uploaded_file is None and st.session_state.demo_df is None:
    st.info(get_text(lang, "need_upload"))
else:
    df = load_data(uploaded_file) if uploaded_file is not None else st.session_state.demo_df.copy()
    if df is None:
        st.error(get_text(lang, "read_error"))
    else:
        if st.session_state.demo_df is not None and uploaded_file is None:
            st.caption(get_text(lang, "demo_caption"))

        col1, col2 = st.columns(2)
        col1.metric(get_text(lang, "metric_rows"), f"{len(df):,} {get_text(lang, 'metric_rows_unit')}")
        if folder_valid and resolved_folder is not None:
            pdf_entries, truncated = collect_pdf_files(resolved_folder)
            label_suffix = "+" if truncated else ""
            col2.metric(get_text(lang, "metric_pdfs"), f"{len(pdf_entries):,}{label_suffix} {get_text(lang, 'metric_pdfs_unit')}")

        tab_audit, tab_pdf = st.tabs([get_text(lang, "tab_audit"), get_text(lang, "tab_pdf")])

        # ==========================================
        # TAB 1: Data Audit
        # ==========================================
        with tab_audit:
            st.markdown(get_text(lang, "audit_header"))
            if "ผมต จดหน่วย" in df.columns and "หมายเหตุ" in df.columns:
                df["หมายเหตุ_clean"] = df["หมายเหตุ"].fillna("").astype(str).str.strip()
                df["ผมต_จดหน่วย_clean"] = df["ผมต จดหน่วย"].fillna("").astype(str).str.strip()

                anomaly_cond = (
                    (df["หมายเหตุ_clean"] != "")
                    & (df["ผมต_จดหน่วย_clean"] != "ผมต จด")
                    & (df["ผมต_จดหน่วย_clean"] != "")
                    & (df["ผมต_จดหน่วย_clean"] != "nan")
                )
                anomalies_df = df[anomaly_cond]

                if anomalies_df.empty:
                    st.success(get_text(lang, "audit_ok"))
                else:
                    msg = (
                        f"⚠️ Found {len(anomalies_df):,} anomalies: 'หมายเหตุ' is filled while status is not 'ผมต จด'"
                        if lang == "en"
                        else f"⚠️ พบข้อสังเกต {len(anomalies_df):,} รายการ: มีการระบุหมายเหตุอุปสรรค แต่ไม่ได้ตั้งสถานะเป็น 'ผมต จด'"
                    )
                    st.error(msg)
                    show_cols = ["ลำดับ", "หมายเลข PEA", "ชื่อ-นามสกุล", "หมายเหตุ", "ผมต จดหน่วย"]
                    av_cols = [c for c in show_cols if c in anomalies_df.columns]
                    st.dataframe(anomalies_df[av_cols], use_container_width=True, hide_index=True)
                    st.download_button(
                        get_text(lang, "audit_download"),
                        convert_df_to_csv(anomalies_df[av_cols]),
                        "anomalies.csv",
                        "text/csv",
                    )
            else:
                st.warning(get_text(lang, "audit_warn"))

        # ==========================================
        # TAB 2: PDF Matching
        # ==========================================
        with tab_pdf:
            st.markdown(get_text(lang, "pdf_header"))
            if "หมายเลข PEA" not in df.columns:
                st.error(get_text(lang, "pdf_no_col"))
            elif not folder_valid or resolved_folder is None:
                st.warning(get_text(lang, "pdf_no_folder"))
            else:
                if st.button(get_text(lang, "scan_btn"), type="primary", use_container_width=True):
                    with st.status(get_text(lang, "scan_running"), expanded=True) as status:
                        st.write(get_text(lang, "scan_step1"))
                        pdf_entries, truncated = collect_pdf_files(resolved_folder)
                        if truncated:
                            st.warning(get_text(lang, "scan_truncated"))

                        st.write(get_text(lang, "scan_step2"))

                        def check_pdf(pea):
                            if not normalize_pea_id(pea):
                                return pd.Series(["ไม่มีข้อมูล PEA", "-", "-", "ไม่ระบุเดือน"])
                            matched = find_matching_pdf(pea, pdf_entries)
                            if matched is not None:
                                pdf_name, pdf_folder = matched
                                folder_name = os.path.basename(pdf_folder)
                                return pd.Series(["✅ พบไฟล์", pdf_name, folder_name, clean_month_name(folder_name)])
                            return pd.Series(["❌ ไม่พบไฟล์", "-", "-", "ไม่ระบุเดือน"])

                        df_result = df.copy()
                        df_result[["สถานะ PDF", "ชื่อไฟล์ PDF ที่พบ", "ชื่อโฟลเดอร์เดิม", "เดือน(จัดกลุ่ม)"]] = df_result[
                            "หมายเลข PEA"
                        ].apply(check_pdf)

                        if group_key == "column" and month_col:
                            df_result["เดือน(จัดกลุ่ม)"] = df_result[month_col].apply(clean_month_name)
                        elif group_key == "none":
                            df_result["เดือน(จัดกลุ่ม)"] = "ทั้งหมด"

                        status.update(label=get_text(lang, "scan_done"), state="complete", expanded=False)

                    found = len(df_result[df_result["สถานะ PDF"] == "✅ พบไฟล์"])
                    missing = len(df_result[df_result["สถานะ PDF"] == "❌ ไม่พบไฟล์"])
                    c1, c2, _c3 = st.columns(3)
                    unit_rows = get_text(lang, "metric_rows_unit")
                    c1.metric(get_text(lang, "metric_found"), f"{found:,} {unit_rows}")
                    c2.metric(get_text(lang, "metric_missing"), f"{missing:,} {unit_rows}")

                    st.markdown("---")
                    res_tab1, res_tab2 = st.tabs([get_text(lang, "res_missing_tab"), get_text(lang, "res_found_tab")])

                    with res_tab1:
                        missing_df = df_result[df_result["สถานะ PDF"] == "❌ ไม่พบไฟล์"]
                        if missing_df.empty:
                            st.success(get_text(lang, "res_all_found"))
                        else:
                            cols = ["ลำดับ", "หมายเลข PEA", "ชื่อ-นามสกุล", "สถานะ PDF"]
                            if group_key == "column" and month_col:
                                cols.append(month_col)
                            av_cols = [c for c in cols if c in missing_df.columns]

                            if group_key == "column":
                                sorted_months = sort_months_chronologically(missing_df["เดือน(จัดกลุ่ม)"].unique())
                                for m in sorted_months:
                                    m_data = missing_df[missing_df["เดือน(จัดกลุ่ม)"] == m]
                                    with st.expander(f"📅 {m} ({len(m_data)})", expanded=True):
                                        st.dataframe(m_data[av_cols], use_container_width=True, hide_index=True)
                            else:
                                st.dataframe(missing_df[av_cols], use_container_width=True, hide_index=True)

                    with res_tab2:
                        found_df = df_result[df_result["สถานะ PDF"] == "✅ พบไฟล์"]
                        if found_df.empty:
                            st.warning(get_text(lang, "res_none_found"))
                        else:
                            cols = ["ลำดับ", "หมายเลข PEA", "ชื่อ-นามสกุล", "ชื่อไฟล์ PDF ที่พบ", "เดือน(จัดกลุ่ม)", "ชื่อโฟลเดอร์เดิม"]
                            av_cols = [c for c in cols if c in found_df.columns]

                            if group_key != "none":
                                sorted_months = sort_months_chronologically(found_df["เดือน(จัดกลุ่ม)"].unique())
                                for m in sorted_months:
                                    m_data = found_df[found_df["เดือน(จัดกลุ่ม)"] == m]
                                    with st.expander(f"📅 {m} ({len(m_data)})", expanded=True):
                                        st.dataframe(m_data[av_cols], use_container_width=True, hide_index=True)
                            else:
                                st.dataframe(found_df[av_cols], use_container_width=True, hide_index=True)

                    st.download_button(
                        label=get_text(lang, "download_all"),
                        data=convert_df_to_csv(df_result),
                        file_name="สรุปสถานะไฟล์_PDF_ล่าสุด.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )
