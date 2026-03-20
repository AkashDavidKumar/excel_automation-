"""
utils.py — Pure utility functions.
No Playwright imports. No side effects beyond filesystem (ensure_dir).
"""

import os
import re
import time
import logging
from typing import Any, Callable

import config


# ---------------------------------------------------------------------------
# retry
# ---------------------------------------------------------------------------

def retry(
    func: Callable,
    attempts: int,
    logger: logging.Logger,
    *args: Any,
    **kwargs: Any,
) -> Any:
    """
    Call `func(*args, **kwargs)` up to `attempts` times.
    Logs the attempt number and exception message on each failure.
    Raises the last exception if every attempt fails.
    """
    last_exc: Exception | None = None

    for attempt in range(1, attempts + 1):
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            last_exc = exc
            logger.warning(
                f"retry: attempt {attempt}/{attempts} failed — {type(exc).__name__}: {exc}"
            )

    raise last_exc  # type: ignore[misc]


# ---------------------------------------------------------------------------
# validate_email
# ---------------------------------------------------------------------------

_EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}$")


def validate_email(email: str) -> bool:
    """
    Return True if `email` matches the RFC-5322 simplified pattern.
    Pattern: r'^[\\w.+-]+@[\\w-]+\\.[a-zA-Z]{2,}$'
    """
    return bool(_EMAIL_RE.match(email.strip()))


# ---------------------------------------------------------------------------
# elapsed_time
# ---------------------------------------------------------------------------

def elapsed_time(start: float) -> str:
    """
    Given a `time.time()` start value, return elapsed duration as:
      • "Xs"     if < 60 seconds
      • "Xm Ys"  if >= 60 seconds
    """
    total = int(time.time() - start)
    if total < 60:
        return f"{total}s"
    minutes, seconds = divmod(total, 60)
    return f"{minutes}m {seconds}s"


# ---------------------------------------------------------------------------
# ensure_dir
# ---------------------------------------------------------------------------

def ensure_dir(path: str) -> None:
    """
    Create `path` (and any intermediate directories) if it does not exist.
    Silently no-ops if the directory already exists.
    """
    os.makedirs(path, exist_ok=True)


# ---------------------------------------------------------------------------
# normalize_header
# ---------------------------------------------------------------------------

_NONALPHA_RE = re.compile(r"[^a-z0-9]")


def normalize_header(raw: str) -> str:
    """
    Normalize an Excel column header to a canonical lowercase key.

    Steps:
      1. Strip leading/trailing whitespace.
      2. Lowercase.
      3. Remove all non-alphanumeric characters (spaces, underscores, hyphens, etc.).
      4. Look up the result in config.HEADER_ALIASES; if found, substitute the alias.

    Examples:
      "ID"            → "id"
      "Full Name"     → "fullname"  → alias → "name"
      "Email Address" → "emailaddress" → alias → "email"
      "Student ID"    → "studentid"   → alias → "id"
      "phone"         → "phone"
    """
    stripped = raw.strip().lower()
    compact  = _NONALPHA_RE.sub("", stripped)
    return config.HEADER_ALIASES.get(compact, compact)

