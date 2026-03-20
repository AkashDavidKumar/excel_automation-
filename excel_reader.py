"""
excel_reader.py — Excel ingestion, dynamic header detection, and row → dict mapping.

New in v2:
  • Accepts a runtime `file_path` argument (no longer reads config.EXCEL_FILE directly).
  • Normalizes all headers via utils.normalize_header().
  • Auto-maps normalized headers → FIELD_MAPPING keys; warns on ignored columns.
  • Returns records with normalized-key dicts, e.g. {"id": "ID001", "name": "Alice"}.
  • Supports interactive mapping prompt for unknown headers (config.INTERACTIVE_MAPPING).
"""

import sys
import logging
from typing import Any

import openpyxl


import config
from utils import validate_email, normalize_header


import interactive_mapper


# ---------------------------------------------------------------------------
# Column discovery & reporting
# ---------------------------------------------------------------------------

def _resolve_column_mapping(
    raw_headers: list[str],
    logger: logging.Logger,
    profile: Any = None
) -> dict[str, int]:
    """
    Build a mapping from normalized field key → column index.
    Uses SiteProfile aliases and field_mapping.
    """
    col_mapping: dict[str, int] = {}
    ignored_raw: list[str] = []
    
    # Use dynamic profile or fallback to legacy config
    field_mapping = profile.field_mapping if profile else config.FIELD_MAPPING
    aliases = profile.aliases if profile else config.HEADER_ALIASES

    for idx, raw in enumerate(raw_headers):
        if not raw: continue
        norm = normalize_header(raw)
        
        # Check aliases first
        mapped_key = aliases.get(norm, norm)
        
        if mapped_key in field_mapping:
            col_mapping[mapped_key] = idx
            logger.info(f"  Mapping : {raw!r} → '{mapped_key}'")
        else:
            ignored_raw.append(raw)
            logger.warning(f"  Unknown column : {raw!r}")

    # Validation
    required = profile.required_fields if profile else config.REQUIRED_FIELDS
    missing = [f for f in required if f not in col_mapping]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    return col_mapping


def load_records(
    logger: logging.Logger,
    file_path: str | None = None,
    profile: Any = None
) -> tuple[list[dict], list[dict], dict]:
    """
    Returns: (valid_records, skipped_records, mapping_info)
    """
    resolved_path = file_path or config.EXCEL_FILE
    try:
        wb = openpyxl.load_workbook(resolved_path, read_only=True, data_only=True)
    except Exception as exc:
        raise ValueError(f"Failed to open '{resolved_path}': {exc}")

    sheet_name = config.SHEET_NAME
    if sheet_name not in wb.sheetnames:
        sheet_name = wb.sheetnames[0]
    
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        raise ValueError("Sheet is empty.")

    raw_headers = [str(cell).strip() if cell is not None else "" for cell in rows[0]]
    col_mapping = _resolve_column_mapping(raw_headers, logger, profile)

    valid_records = []
    skipped_records = []
    
    id_field = config.ID_FIELD # or profile.id_field
    
    for row_num, row in enumerate(rows[1:], start=2):
        row_dict = {
            field: (str(row[idx]).strip() if row[idx] is not None else "")
            for field, idx in col_mapping.items()
        }
        row_dict['_raw_row'] = {raw_headers[i]: row[i] for i in range(len(raw_headers)) if i < len(row)}
        row_dict['_row_num'] = row_num

        is_valid, reason = _validate_record(row_dict, id_field)
        if is_valid:
            valid_records.append(row_dict)
        else:
            row_dict['status'] = "Skipped"
            row_dict['msg'] = reason
            skipped_records.append(row_dict)
            logger.warning(f"Row {row_num}: Skipped - {reason}")

    wb.close()
    mapping_info = {
        "file": resolved_path,
        "mapped": list(col_mapping.keys()),
        "ignored": [h for h in raw_headers if h and normalize_header(h) not in col_mapping],
    }
    return valid_records, skipped_records, mapping_info


def _validate_record(row: dict, id_field: str) -> tuple[bool, str]:
    """Returns (is_valid, reason)"""
    record_id = row.get(id_field, "").strip()
    if not record_id:
        return False, f"Missing required ID field '{id_field}'"
    
    if "email" in row and row["email"]:
        if not validate_email(row["email"]):
            return False, f"Invalid email format: {row['email']}"
            
    return True, ""


