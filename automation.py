"""
automation.py — V3 Master Upgrade
Orchestrates parallel processing and failed records export.
"""

import sys
import time
import argparse
import threading
from concurrent.futures import ThreadPoolExecutor

import openpyxl
from playwright.sync_api import sync_playwright
from profile_loader import SiteProfile
import browser_actions
import config
from logger_setup import get_logger
from excel_reader import load_records
from utils import ensure_dir, elapsed_time

# Thread-safe storage for results
_results_lock = threading.Lock()
_success_count = 0
_skipped_count = 0
_failed_records = []
_processed_records = []

def reset_counts():
    global _success_count, _skipped_count, _failed_records, _processed_records
    with _results_lock:
        _success_count = 0
        _skipped_count = 0
        _failed_records = []
        _processed_records = []

def process_record(record: dict, index: int, total: int, logger, profile: SiteProfile, state_callback=None, current_step_callback=None):
    """Worker function with profile-aware logic and retries."""
    global _success_count, _skipped_count, _failed_records, _processed_records
    
    record_id = record.get("id", "?")
    
    # Handle already skipped records (from reader)
    if record.get('status') == "Skipped":
        with _results_lock:
            _skipped_count += 1
            _processed_records.append({"id": record_id, "status": "Skipped", "msg": record.get('msg', 'Validation failed')})
        if state_callback: state_callback()
        return

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=config.HEADLESS)
        context = browser.new_context()
        page = context.new_page()
        page.set_default_timeout(config.TIMEOUT_MS)
        
        try:
            for attempt in range(1, config.MAX_RETRIES + 1):
                try:
                    if current_step_callback: current_step_callback(f"[{record_id}] Attempt {attempt}...")
                    
                    # 1. Ensure Login
                    browser_actions.ensure_logged_in(page, logger, profile)
                    
                    # 2. Search
                    if current_step_callback: current_step_callback(f"[{record_id}] Searching...")
                    if not browser_actions.search_record(page, record_id, logger, profile):
                        with _results_lock:
                            _skipped_count += 1
                            _processed_records.append({"id": record_id, "status": "Skipped", "msg": "Record not found in portal"})
                        if state_callback: state_callback()
                        return

                    # 3. Fill & Submit
                    if current_step_callback: current_step_callback(f"[{record_id}] Filling form...")
                    browser_actions.fill_form(page, record, logger, profile)
                    
                    if current_step_callback: current_step_callback(f"[{record_id}] Submitting...")
                    browser_actions.submit_form(page, logger, profile, dry_run=config.DRY_RUN)
                    
                    with _results_lock:
                        _success_count += 1
                        _processed_records.append({"id": record_id, "status": "Success", "msg": "Completed"})
                    if state_callback: state_callback()
                    return # Success exit

                except Exception as e:
                    logger.warning(f"[{record_id}] Attempt {attempt} failed: {e}")
                    page.screenshot(path=f"errors/{record_id}_retry_{attempt}.png")
                    if attempt == config.MAX_RETRIES:
                        raise e
                    time.sleep(1) # Backoff
            
        except Exception as e:
            logger.error(f"[{record_id}] Critical Error: {e}")
            with _results_lock:
                _failed_records.append(record)
                _processed_records.append({"id": record_id, "status": "Failed", "msg": str(e)})
            if state_callback: state_callback()
        finally:
            browser.close()


def export_failed_records(failed_list: list[dict], logger):
    """Save failed records to Excel."""
    if not failed_list: return
    logger.info(f"Exporting {len(failed_list)} failures to {config.FAILED_RECORDS_FILE}")
    wb = openpyxl.Workbook()
    ws = wb.active
    headers = list(failed_list[0]['_raw_row'].keys())
    ws.append(headers)
    for rec in failed_list:
        raw = rec['_raw_row']
        ws.append([raw.get(h) for h in headers])
    wb.save(config.FAILED_RECORDS_FILE)


def _print_summary(total: int, logger):
    """Console summary for CLI users."""
    lines = [
        "╔══════════════════════════════════════════╗",
        "║         V6 ENTERPRISE SUMMARY            ║",
        "╠══════════════════════════════════════════╣",
        f"║  Succeeded      :  {_success_count:<23}║",
        f"║  Skipped        :  {_skipped_count:<23}║",
        f"║  Failed         :  {len(_failed_records):<23}║",
        "╚══════════════════════════════════════════╝",
    ]
    summary_text = "\n".join(lines)
    print(summary_text)
    logger.info("\n" + summary_text)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", help="Excel file")
    parser.add_argument("--profile", help="JSON Profile", default="configs/registration_site.json")
    args = parser.parse_args()

    logger = get_logger("automation_v6")
    profile = SiteProfile(args.profile)
    ensure_dir("errors")
    
    logger.info(f"=== START V6 ENTERPRISE: {profile.site_name} ===")
    
    excel_path = args.file or config.EXCEL_FILE
    valid_records, skipped_records, mapping = load_records(logger, excel_path, profile)
    all_to_process = valid_records + skipped_records
    
    reset_counts()
    with ThreadPoolExecutor(max_workers=config.MAX_WORKERS) as executor:
        for i, rec in enumerate(all_to_process):
            executor.submit(process_record, rec, i, len(all_to_process), logger, profile)
    
    # Final Summary for CLI
    _print_summary(len(all_to_process), logger)


if __name__ == "__main__":
    main()

