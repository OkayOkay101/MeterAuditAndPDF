"""Security and data-processing helpers for MeterAuditAndPDF."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Iterable

import pandas as pd

FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
DEFAULT_MAX_PDF_FILES = 50_000
DEFAULT_MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB


def sanitize_csv_cell(value: object) -> object:
    """Neutralize CSV/Excel formula injection (CWE-1236) on string values."""
    if not isinstance(value, str) or not value:
        return value
    stripped = value.lstrip(" ")
    if value.startswith(FORMULA_PREFIXES) or stripped.startswith(FORMULA_PREFIXES):
        return f"'{value}"
    return value


def convert_df_to_csv(df: pd.DataFrame) -> bytes:
    """Export a DataFrame to UTF-8-BOM CSV with formula-injection protection."""
    safe_df = df.copy()
    safe_df.columns = [sanitize_csv_cell(str(col)) for col in safe_df.columns]
    for col in safe_df.columns:
        if safe_df[col].dtype == object or pd.api.types.is_string_dtype(safe_df[col]):
            safe_df[col] = safe_df[col].map(sanitize_csv_cell)
    return safe_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")


def _is_unc_or_network_path(raw_path: str) -> bool:
    """Reject UNC/network paths (e.g. \\\\server\\share) to prevent SMB/NTLM leaks."""
    normalized = raw_path.strip()
    return normalized.startswith("\\\\") or normalized.startswith("//")


def validate_pdf_folder(
    raw_path: str,
    allowed_root: str | None = None,
) -> tuple[bool, Path | None, str]:
    """Validate and canonicalize a local PDF folder path.

    Returns (is_valid, resolved_path, error_message).
    """
    if not raw_path or not raw_path.strip():
        return False, None, "กรุณาระบุโฟลเดอร์ที่เก็บไฟล์ PDF"

    if _is_unc_or_network_path(raw_path):
        return False, None, "ไม่อนุญาตให้ใช้ Network/UNC Path (\\\\server\\share) เพื่อความปลอดภัย"

    try:
        resolved = Path(raw_path.strip()).resolve(strict=True)
    except (OSError, RuntimeError):
        return False, None, "ไม่พบโฟลเดอร์ที่ระบุ หรือไม่สามารถเข้าถึงได้"

    if not resolved.is_dir():
        return False, None, "เส้นทางที่ระบุไม่ใช่โฟลเดอร์"

    # Reject filesystem roots (e.g. '/' or 'C:\\') to prevent full-disk enumeration / DoS
    if resolved == resolved.parent:
        return False, None, "ไม่อนุญาตให้สแกน Root Directory ของระบบ"

    env_root = allowed_root if allowed_root is not None else os.environ.get("PEA_ALLOWED_PDF_ROOT", "").strip()
    if env_root:
        try:
            root_resolved = Path(env_root).resolve(strict=True)
        except (OSError, RuntimeError):
            return False, None, "ค่า PEA_ALLOWED_PDF_ROOT ไม่ถูกต้อง"
        if not resolved.is_relative_to(root_resolved):
            return False, None, "โฟลเดอร์อยู่นอกขอบเขตที่อนุญาต (PEA_ALLOWED_PDF_ROOT)"

    return True, resolved, ""


def collect_pdf_files(
    folder_path: Path,
    max_files: int = DEFAULT_MAX_PDF_FILES,
) -> tuple[list[tuple[str, str]], bool]:
    """Recursively collect (filename, parent_dir) for .pdf files without following symlinks.

    Returns (pdf_entries, truncated).
    """
    entries: list[tuple[str, str]] = []
    for root, _dirs, files in os.walk(folder_path, followlinks=False):
        for fname in files:
            if fname.lower().endswith(".pdf"):
                entries.append((fname, root))
                if len(entries) >= max_files:
                    return entries, True
    return entries, False


def normalize_pea_id(pea: object) -> str:
    """Normalize a PEA identifier without corrupting internal '.0' sequences."""
    pea_str = str(pea).strip()
    if pea_str in ("nan", "", "None"):
        return ""
    return re.sub(r"\.0+$", "", pea_str)


def find_matching_pdf(
    pea: object,
    pdf_entries: Iterable[tuple[str, str]],
) -> tuple[str, str] | None:
    """Find the first PDF entry matching the PEA ID on numeric boundaries."""
    pea_str = normalize_pea_id(pea)
    if not pea_str:
        return None
    pattern = re.compile(rf"(?<!\d){re.escape(pea_str)}(?!\d)")
    for pdf_name, pdf_folder in pdf_entries:
        if pattern.search(pdf_name):
            return pdf_name, pdf_folder
    return None
