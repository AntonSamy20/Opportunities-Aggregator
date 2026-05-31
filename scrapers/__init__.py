"""
Scrapers package.
Import all scrapers here for convenient access in main.py.
"""

from scrapers.base_scraper import BaseScraper
from scrapers.wuzzuf_scraper import WuzzufScraper
from scrapers.for9a_scraper import For9aScraper
from scrapers.devpost_scraper import DevpostScraper
from scrapers.ieee_scraper import IEEEScraper
from scrapers.google_scraper import GoogleStudentsScraper
from scrapers.microsoft_scraper import MicrosoftScraper

__all__ = [
    "BaseScraper",
    "WuzzufScraper",
    "For9aScraper",
    "DevpostScraper",
    "IEEEScraper",
    "GoogleStudentsScraper",
    "MicrosoftScraper",
]
