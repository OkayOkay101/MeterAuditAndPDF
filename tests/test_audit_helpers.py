import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from audit_helpers import (
    collect_pdf_files,
    convert_df_to_csv,
    find_matching_pdf,
    normalize_pea_id,
    sanitize_csv_cell,
    validate_pdf_folder,
)


def test_sanitize_csv_cell_blocks_formula_prefixes():
    assert sanitize_csv_cell("=CMD|'/C calc'!A0") == "'=CMD|'/C calc'!A0"
    assert sanitize_csv_cell("+1+1") == "'+1+1"
    assert sanitize_csv_cell("-2+3") == "'-2+3"
    assert sanitize_csv_cell("@SUM(1,1)") == "'@SUM(1,1)"
    assert sanitize_csv_cell("\t=1+1") == "'\t=1+1"
    assert sanitize_csv_cell("  =1+1") == "'  =1+1"
    assert sanitize_csv_cell("normal text") == "normal text"
    assert sanitize_csv_cell(12345) == 12345


def test_convert_df_to_csv_sanitizes_cells_and_headers():
    df = pd.DataFrame({"=header": ["=1+1", "safe"], "num": [10, 20]})
    csv_text = convert_df_to_csv(df).decode("utf-8-sig")
    assert "'=header" in csv_text
    assert "'=1+1" in csv_text
    assert "safe,20" in csv_text


def test_validate_pdf_folder_rejects_unc_and_root(tmp_path: Path):
    ok, _, err = validate_pdf_folder(r"\\attacker-server\share")
    assert not ok
    assert "UNC" in err

    root_dir = Path(tmp_path.anchor)
    ok_root, _, _ = validate_pdf_folder(str(root_dir))
    assert not ok_root


def test_validate_pdf_folder_enforces_allowed_root(tmp_path: Path):
    allowed = tmp_path / "allowed"
    sub = allowed / "jan"
    outside = tmp_path / "outside"
    sub.mkdir(parents=True)
    outside.mkdir(parents=True)

    ok_in, resolved, _ = validate_pdf_folder(str(sub), allowed_root=str(allowed))
    assert ok_in and resolved == sub.resolve()

    ok_out, _, _ = validate_pdf_folder(str(outside), allowed_root=str(allowed))
    assert not ok_out


def test_normalize_and_boundary_pdf_matching(tmp_path: Path):
    assert normalize_pea_id("123.0") == "123"
    assert normalize_pea_id("123.045") == "123.045"

    (tmp_path / "0123456.pdf").write_bytes(b"%PDF-1.4")
    (tmp_path / "PEA_123_bill.pdf").write_bytes(b"%PDF-1.4")
    entries, truncated = collect_pdf_files(tmp_path)
    assert not truncated
    assert len(entries) == 2

    match_123 = find_matching_pdf("123", entries)
    assert match_123 is not None
    assert match_123[0] == "PEA_123_bill.pdf"

    assert find_matching_pdf("999", entries) is None


def test_sample_data_demo_files_match():
    repo_root = Path(__file__).resolve().parent.parent
    sample_csv = repo_root / "sample_data" / "meter_readings_sample.csv"
    sample_pdfs = repo_root / "sample_data" / "pdfs"
    assert sample_csv.is_file()
    assert sample_pdfs.is_dir()

    df = pd.read_csv(sample_csv, encoding="utf-8-sig")
    entries, truncated = collect_pdf_files(sample_pdfs)
    assert not truncated
    assert len(entries) == 3
    assert find_matching_pdf(df.iloc[0]["หมายเลข PEA"], entries) is not None
    assert find_matching_pdf(df.iloc[3]["หมายเลข PEA"], entries) is None


def test_bilingual_ui_text_keys_match():
    from ui_texts import UI_TEXT, get_text

    assert set(UI_TEXT["th"].keys()) == set(UI_TEXT["en"].keys())
    assert get_text("en", "main_header") == "⚡ PEA Meter Audit & PDF Matcher"
