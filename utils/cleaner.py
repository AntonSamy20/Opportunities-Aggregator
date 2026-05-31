"""
utils/cleaner.py
Centralised cleaning and deduplication logic applied after all scrapers run.
"""

import logging
import re
from typing import Optional
from urllib.parse import urlparse

import pandas as pd

logger = logging.getLogger(__name__)

CANONICAL_COLUMNS = [
    "Title",
    "Organization",
    "Type",
    "Category",
    "Location",
    "Deadline",
    "Description",
    "Application Link",
    "Source",
    "Date Scraped",
]

VALID_TYPES = {
    "Internship",
    "Scholarship",
    "Competition",
    "Hackathon",
    "Training Program",
    "Other",
}

TYPE_KEYWORDS: dict[str, list[str]] = {
    "Internship":       ["intern"],
    "Scholarship":      ["scholar", "fellowship", "fellow", "grant", "award"],
    "Competition":      ["competit", "challenge", "contest", "prize"],
    "Hackathon":        ["hackathon", "hack"],
    "Training Program": ["train", "program", "workshop", "bootcamp", "course", "learn", "certif"],
}


# ------------------------------------------------------------------ #
#  Public API                                                          #
# ------------------------------------------------------------------ #

def clean_all(records: list[dict]) -> pd.DataFrame:
    """
    Full cleaning pipeline:
      1. Convert to DataFrame and enforce schema.
      2. Normalise whitespace and fill missing values.
      3. Validate / normalise URLs.
      4. Normalise opportunity types.
      5. Drop duplicates.
    Returns a clean DataFrame ready for export.
    """
    if not records:
        return pd.DataFrame(columns=CANONICAL_COLUMNS)

    df = pd.DataFrame(records)
    df = _enforce_schema(df)
    df = _clean_text_fields(df)
    df = _validate_urls(df)
    df = _normalize_types(df)
    before = len(df)
    df = _drop_duplicates(df)
    after = len(df)
    removed = before - after
    if removed:
        logger.info("Removed %d duplicate opportunities.", removed)
    return df.reset_index(drop=True)


# ------------------------------------------------------------------ #
#  Internal steps                                                      #
# ------------------------------------------------------------------ #

def _enforce_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Add missing columns with empty strings; drop unexpected extras."""
    for col in CANONICAL_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[CANONICAL_COLUMNS].copy()


def _clean_text_fields(df: pd.DataFrame) -> pd.DataFrame:
    text_cols = [c for c in CANONICAL_COLUMNS if c != "Application Link"]
    for col in text_cols:
        df[col] = (
            df[col]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )
    # Sensible defaults for required fields
    df["Location"] = df["Location"].replace("", "Not Specified")
    df["Deadline"] = df["Deadline"].replace("", "Not Specified")
    df["Organization"] = df["Organization"].replace("", "Unknown")
    df["Category"] = df["Category"].replace("", "General")
    return df


def _validate_urls(df: pd.DataFrame) -> pd.DataFrame:
    df["Application Link"] = df["Application Link"].apply(_fix_url)
    return df


def _fix_url(url: str) -> str:
    url = str(url).strip()
    if not url:
        return ""
    if not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            return ""
    except Exception:
        return ""
    return url


def _normalize_types(df: pd.DataFrame) -> pd.DataFrame:
    df["Type"] = df["Type"].apply(_infer_type)
    return df


def _infer_type(raw: str) -> str:
    if raw in VALID_TYPES:
        return raw
    raw_lower = str(raw).lower()
    for canonical, keywords in TYPE_KEYWORDS.items():
        if any(kw in raw_lower for kw in keywords):
            return canonical
    return "Other"


def _drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Deduplicate on (Title, Organization, Application Link).
    Uses a case-insensitive, stripped composite key.
    """
    key = (
        df["Title"].str.lower().str.strip()
        + "|"
        + df["Organization"].str.lower().str.strip()
        + "|"
        + df["Application Link"].str.lower().str.strip()
    )
    mask = ~key.duplicated(keep="first")
    return df[mask]
