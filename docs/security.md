# Security & Deployment Configuration

[ภาษาไทย](security_th.md)

## Implemented Controls

1. **CSV / Excel Formula Injection Protection (`audit_helpers.py`)**
   - `sanitize_csv_cell()` prefixes string values and column headers starting with `=`, `+`, `-`, `@`, tab, or carriage return with a single quote (`'`) before `convert_df_to_csv()` writes the output.
2. **Folder Path Validation (`validate_pdf_folder` & `collect_pdf_files`)**
   - Rejects UNC/network paths (`_is_unc_or_network_path`) to avoid outbound SMB/NTLM connections on Windows.
   - Canonicalizes paths via `Path.resolve(strict=True)` and rejects filesystem roots.
   - Walks directories with `followlinks=False` and stops at `DEFAULT_MAX_PDF_FILES` (`50000`).
3. **Upload Limits & Error Handling (`run_app.py` & `.streamlit/config.toml`)**
   - Enforces a 50 MB limit (`maxUploadSize = 50` and `DEFAULT_MAX_UPLOAD_BYTES`) and handles malformed Excel files without exposing tracebacks.
4. **Headless Server Safety (`_can_use_tk_picker`)**
   - Guards `tkinter` imports and disables the GUI picker when running headless on Linux or when `PEA_DISABLE_LOCAL_PICKER=1` is set.
5. **Boundary-Aware PEA Matching (`normalize_pea_id` & `find_matching_pdf`)**
   - Strips only trailing `.0` decimals (`re.sub(r"\.0+$", "", ...)`) and matches PEA IDs on numeric boundaries (`(?<!\d)...(?!\d)`).
