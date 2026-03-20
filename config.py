"""
config.py — Single source of truth for all automation settings.
No logic. No imports except stdlib typing.
Update selectors, credentials, and URLs before running.
"""

from typing import Dict, List

# ---------------------------------------------------------------------------
# Excel  (file path is now set at runtime via CLI --file or interactive input)
# ---------------------------------------------------------------------------
EXCEL_FILE: str = "data.xlsx"   # Default; overridden at runtime if --file is passed
SHEET_NAME: str = "Sheet1"

# ---------------------------------------------------------------------------
# Smart Field Mapping
# Normalized (lowercase, no spaces) field name → CSS selector on the form.
# These keys must match the normalized header produced by normalize_header().
# ---------------------------------------------------------------------------
FIELD_MAPPING: Dict[str, str] = {
    "id":    "#search-input",          # ID field / search box
    "name":  "#css_selector_field_1",  # Full name field
    "email": "#css_selector_field_2",  # Email field
    "phone": "#css_selector_field_3",  # Phone field
}

# ---------------------------------------------------------------------------
# Header Alias Table
# Maps common multi-word or synonymous Excel headers → normalized field key.
# The normalize_header() function checks this table after basic normalization.
# Add your own aliases for non-standard spreadsheets.
# ---------------------------------------------------------------------------
HEADER_ALIASES: Dict[str, str] = {
    # ID variants
    "studentid":   "id",
    "rollno":      "id",
    "rollnumber":  "id",
    "empid":       "id",
    "employeeid":  "id",
    "recordid":    "id",
    "participantid": "id",
    "regno":       "id",

    # Name variants
    "fullname":    "name",
    "studentname": "name",
    "employeename":"name",
    "firstname":   "name",
    # Email variants
    "emailaddress":"email",
    "emailid":     "email",
    "mail":        "email",
    # Phone variants
    "phonenumber": "phone",
    "mobile":      "phone",
    "mobileno":    "phone",
    "contact":     "phone",
    "contactno":   "phone",
}

# Normalized key used to identify the record for searching (must exist in FIELD_MAPPING)
ID_FIELD: str = "id"

# ---------------------------------------------------------------------------
# Interactive mapping — if True, prompt user for selector when header is unknown
# ---------------------------------------------------------------------------
INTERACTIVE_MAPPING: bool = False

# ---------------------------------------------------------------------------
# Portal credentials & URL
# ---------------------------------------------------------------------------
LOGIN_URL: str      = "https://your-site.com/login"
LOGIN_USERNAME: str = "your_username"
LOGIN_PASSWORD: str = "your_password"

# ---------------------------------------------------------------------------
# CSS / XPath selectors
# ---------------------------------------------------------------------------
SEL_USERNAME: str   = "#username"
SEL_PASSWORD: str   = "#password"
SEL_LOGIN_BTN: str  = "button[type='submit']"

# Post-login dashboard indicator (visible after successful login)
SEL_DASHBOARD: str  = "#dashboard"

# Navigation menu
SEL_MENU_A: str     = "#menu-option-a"
SEL_MENU_B: str     = "#menu-option-b"

# Form page indicator (visible once the target form has loaded)
SEL_FORM_PAGE: str  = "#form-container"

# Search
SEL_SEARCH_BOX: str = "#search-input"
SEL_SEARCH_BTN: str = "#search-btn"

# Search result indicators
SEL_RESULT_ROW: str   = "#search-result-row"      # visible when a match is found
SEL_NO_RESULT: str    = "#no-results-indicator"   # visible when no match found

# Form submission
SEL_SUBMIT_BTN: str     = "#submit-btn"
SEL_SUCCESS_MSG: str    = "#success-message"       # visible after successful submit

# ---------------------------------------------------------------------------
# V3 Master Upgrade — Advanced Settings
# ---------------------------------------------------------------------------
REQUIRED_FIELDS: List[str] = ["id"]      # Critical fields that MUST exist in Excel
MAX_WORKERS: int           = 3           # Threads for parallel processing
FAILED_RECORDS_FILE: str   = "failed_records.xlsx"

# ---------------------------------------------------------------------------
# Behavior flags
# ---------------------------------------------------------------------------
TIMEOUT_MS: int        = 10_000   # Milliseconds — used in all wait_for_selector calls
HEADLESS: bool         = False    # True for CI / server environments
DRY_RUN: bool          = False    # If True: log actions only, skip actual form submit
MAX_RETRIES: int       = 2        # Retry attempts per record before marking failed
RATE_LIMIT_DELAY: float = 0.5    # Seconds between records (the ONLY permitted sleep)

