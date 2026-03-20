"""
browser_actions.py — All Playwright page interactions.
No business logic. Receives `page` and `logger` as arguments.
Selectors and timeouts come from config.py only.
"""

import logging

from typing import Any, List
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

import config


# ---------------------------------------------------------------------------
# Custom Exceptions
# ---------------------------------------------------------------------------

class PlaywrightLoginError(RuntimeError):
    """Raised when authentication fails."""


class PlaywrightNavError(RuntimeError):
    """Raised when navigation to the target form page fails."""


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

def login(page: Page, logger: logging.Logger, profile: Any) -> None:
    """Navigate to login, fill credentials, and verify success."""
    login_url = profile.login_url or profile.url
    logger.info(f"Navigating to login page: {login_url}")
    
    try:
        page.goto(login_url, wait_until="domcontentloaded")

        # Dynamic Selectors from Profile
        sel_user = profile.selectors.get("username")
        sel_pass = profile.selectors.get("password")
        sel_btn  = profile.selectors.get("login_btn")
        sel_dash = profile.selectors.get("dashboard_check")

        if sel_user:
            page.wait_for_selector(sel_user, timeout=config.TIMEOUT_MS)
            page.fill(sel_user, config.LOGIN_USERNAME) # Or profile.credentials

        if sel_pass:
            page.wait_for_selector(sel_pass, timeout=config.TIMEOUT_MS)
            page.fill(sel_pass, config.LOGIN_PASSWORD)

        if sel_btn:
            page.click(sel_btn)

        if sel_dash:
            page.wait_for_selector(sel_dash, timeout=config.TIMEOUT_MS)
            logger.info("Login successful.")
    except Exception as exc:
        raise PlaywrightLoginError(f"Login failed: {exc}")


def navigate_to_form(page: Page, logger: logging.Logger, profile: Any) -> None:
    """Dynamic navigation based on profile selectors."""
    logger.info("Navigating to target form.")
    try:
        # Some sites might use a direct URL instead of menu clicks
        if "form_url" in profile.selectors:
            page.goto(profile.selectors["form_url"])
        
        # Legacy menu support
        sel_a = profile.selectors.get("menu_a")
        if sel_a:
            page.wait_for_selector(sel_a, timeout=config.TIMEOUT_MS)
            page.click(sel_a)

        sel_form = profile.selectors.get("form_container")
        if sel_form:
            page.wait_for_selector(sel_form, timeout=config.TIMEOUT_MS)
            logger.info("Form page visible.")
    except Exception as exc:
        raise PlaywrightNavError(f"Navigation failed: {exc}")


def search_record(page: Page, record_id: str, logger: logging.Logger, profile: Any) -> bool:
    """Enter record_id in profile-defined search box."""
    sel_box = profile.selectors.get("search_input")
    sel_btn = profile.selectors.get("search_btn")
    sel_res = profile.selectors.get("result_row")
    sel_none = profile.selectors.get("no_result")

    if not sel_box: 
        logger.info("No search input defined; skipping search step.")
        return True

    logger.info(f"Searching for record ID: {record_id}")
    try:
        page.wait_for_selector(sel_box, timeout=config.TIMEOUT_MS)
        page.fill(sel_box, record_id)

        if sel_btn:
            page.click(sel_btn)

        # Detect Success/Failure
        if sel_res and sel_none:
            result = page.wait_for_selector(f"{sel_res}, {sel_none}", timeout=config.TIMEOUT_MS)
            if result:
                # Fuzzy match for 'no result' message or ID
                return sel_none.lstrip("#") not in result.evaluate("el => el.id + el.innerText")
        
        return True
    except Exception as e:
        logger.warning(f"Search timed out/failed: {e}")
        return False


def fill_form(page: Page, record: dict, logger: logging.Logger, profile: Any) -> None:
    """Iterate over profile.field_mapping and fill visible fields."""
    logger.info(f"Filling form fields from mapping...")

    for field_key, selector in profile.field_mapping.items():
        if field_key not in record or field_key == "id": # Skip ID if used for search
            continue

        value = record[field_key]
        try:
            page.wait_for_selector(selector, state="visible", timeout=config.TIMEOUT_MS)
            page.fill(selector, str(value))
        except Exception as e:
            logger.warning(f"  Field {field_key} ({selector}) skip: {e}")


def submit_form(page: Page, logger: logging.Logger, profile: Any, dry_run: bool = False) -> None:
    """Submit using profile selector. Supports dry_run."""
    sel_submit = profile.selectors.get("submit_btn")
    sel_success = profile.selectors.get("success_indicator")

    if dry_run:
        logger.info("[DRY RUN] Skipping actual submission.")
        return

    if not sel_submit:
        logger.warning("No submit button defined in profile.")
        return

    try:
        page.click(sel_submit)
        if sel_success:
            page.wait_for_selector(sel_success, timeout=config.TIMEOUT_MS)
            logger.info("Submission confirmed.")
    except Exception as e:
        raise RuntimeError(f"Submission failed: {e}")


def ensure_logged_in(page: Page, logger: logging.Logger, profile: Any) -> None:
    """Check session using profile selectors."""
    sel_user = profile.selectors.get("username")
    if not sel_user: return

    try:
        if page.query_selector(sel_user):
            logger.warning("Session expired; re-logging...")
            login(page, logger, profile)
    except:
        login(page, logger, profile)


def recover_navigation(page: Page, logger: logging.Logger, profile: Any) -> None:
    """Attempt recovery using profile-aware navigation."""
    try:
        navigate_to_form(page, logger, profile)
    except:
        login(page, logger, profile)
        navigate_to_form(page, logger, profile)

