"""
Base scraper class that all scrapers inherit from.
Defines the interface and shared utilities for all opportunity scrapers.
"""

import logging
import re
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

VALID_TYPES = {
    "Internship", "Scholarship", "Competition", "Hackathon", "Training Program", "Other"
}


class BaseScraper(ABC):
    """
    Abstract base class for all opportunity scrapers.
    Subclasses must implement scrape() and may override clean().
    """

    source_name: str = "Unknown"
    base_url: str = ""

    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self._raw_records: list[dict] = []

    # ------------------------------------------------------------------ #
    #  Abstract interface                                                   #
    # ------------------------------------------------------------------ #

    @abstractmethod
    def scrape(self) -> list[dict]:
        """
        Fetch raw opportunity data from the source.
        Must return a list of dicts with at least the standard keys.
        """

    # ------------------------------------------------------------------ #
    #  Shared helpers                                                       #
    # ------------------------------------------------------------------ #

    def get_page(self, url: str, **kwargs) -> Optional[BeautifulSoup]:
        """GET a URL and return a BeautifulSoup object, or None on failure."""
        try:
            resp = self.session.get(url, timeout=self.timeout, **kwargs)
            resp.raise_for_status()
            return BeautifulSoup(resp.text, "html.parser")
        except requests.RequestException as exc:
            logger.warning("Failed to fetch %s: %s", url, exc)
            return None

    def get_json(self, url: str, **kwargs) -> Optional[dict | list]:
        """GET a URL and return parsed JSON, or None on failure."""
        try:
            resp = self.session.get(url, timeout=self.timeout, **kwargs)
            resp.raise_for_status()
            return resp.json()
        except (requests.RequestException, ValueError) as exc:
            logger.warning("Failed to fetch JSON from %s: %s", url, exc)
            return None

    # ------------------------------------------------------------------ #
    #  Cleaning / normalisation (shared logic, overridable)                #
    # ------------------------------------------------------------------ #

    def clean(self, records: list[dict]) -> list[dict]:
        """Apply standard cleaning to a list of raw record dicts."""
        cleaned = []
        for rec in records:
            cleaned.append(self._clean_record(rec))
        return cleaned

    def _clean_record(self, rec: dict) -> dict:
        """Normalise a single record to the canonical schema."""
        now = datetime.now().strftime("%Y-%m-%d")
        return {
            "Title":            self._strip(rec.get("Title", "")),
            "Organization":     self._strip(rec.get("Organization", "")),
            "Type":             self._normalize_type(rec.get("Type", "")),
            "Category":         self._strip(rec.get("Category", "")),
            "Location":         self._strip(rec.get("Location", "Not Specified")),
            "Deadline":         self._strip(rec.get("Deadline", "Not Specified")),
            "Description":      self._strip(rec.get("Description", "")),
            "Application Link": self._validate_url(rec.get("Application Link", "")),
            "Source":           rec.get("Source", self.source_name),
            "Date Scraped":     rec.get("Date Scraped", now),
        }

    @staticmethod
    def _strip(value) -> str:
        if not value:
            return ""
        return re.sub(r"\s+", " ", str(value)).strip()

    @staticmethod
    def _normalize_type(raw: str) -> str:
        raw_lower = raw.lower()
        mapping = {
            "intern":    "Internship",
            "scholar":   "Scholarship",
            "fellow":    "Scholarship",
            "grant":     "Scholarship",
            "competit":  "Competition",
            "hackathon": "Hackathon",
            "hack":      "Hackathon",
            "train":     "Training Program",
            "program":   "Training Program",
            "workshop":  "Training Program",
            "bootcamp":  "Training Program",
            "course":    "Training Program",
            "challenge": "Competition",
        }
        for keyword, canonical in mapping.items():
            if keyword in raw_lower:
                return canonical
        return raw if raw in VALID_TYPES else "Other"

    @staticmethod
    def _validate_url(url: str) -> str:
        url = str(url).strip()
        if url and not re.match(r"^https?://", url, re.IGNORECASE):
            url = "https://" + url
        return url

    def run(self) -> list[dict]:
        """
        Full pipeline: scrape → clean.
        Returns cleaned records ready for aggregation.
        """
        logger.info("Scraping %s …", self.source_name)
        raw = self.scrape()
        logger.info("  %d raw records from %s", len(raw), self.source_name)
        cleaned = self.clean(raw)
        return cleaned
