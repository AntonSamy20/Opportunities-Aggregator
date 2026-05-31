"""
main.py
Student Opportunities Aggregator — entry point.

Usage:
    python main.py [--output PATH] [--log-level LEVEL]

All scrapers run sequentially; results are cleaned, deduplicated, and
exported to an Excel file in the output/ directory.
"""

import argparse
import logging
import sys
import time
from pathlib import Path

from scrapers import (
    WuzzufScraper,
    For9aScraper,
    DevpostScraper,
    IEEEScraper,
    GoogleStudentsScraper,
    MicrosoftScraper,
)
from utils.cleaner import clean_all
from utils.exporter import export_to_excel

# ------------------------------------------------------------------ #
#  Registry — add new scrapers here                                    #
# ------------------------------------------------------------------ #
SCRAPER_CLASSES = [
    WuzzufScraper,
    For9aScraper,
    DevpostScraper,
    IEEEScraper,
    GoogleStudentsScraper,
    MicrosoftScraper,
]

DEFAULT_OUTPUT = Path("output") / "opportunities.xlsx"


# ------------------------------------------------------------------ #
#  Logging setup                                                       #
# ------------------------------------------------------------------ #

def setup_logging(level: str = "INFO") -> None:
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    numeric_level = getattr(logging, level.upper(), logging.INFO)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)

    # File handler
    file_handler = logging.FileHandler(log_dir / "scraper.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    root.addHandler(console_handler)
    root.addHandler(file_handler)


# ------------------------------------------------------------------ #
#  Core pipeline                                                       #
# ------------------------------------------------------------------ #

def run_all_scrapers() -> list[dict]:
    logger = logging.getLogger(__name__)
    all_records: list[dict] = []
    total_raw = 0

    for ScraperClass in SCRAPER_CLASSES:
        scraper = ScraperClass()
        try:
            records = scraper.run()
            count   = len(records)
            total_raw += count
            all_records.extend(records)
            logger.info("✓ %-22s → %d opportunities collected", scraper.source_name, count)
        except Exception as exc:
            logger.error("✗ %s failed: %s", ScraperClass.__name__, exc)

    logger.info("─" * 60)
    logger.info("Total raw records across all sources: %d", total_raw)
    return all_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Student Opportunities Aggregator")
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT),
        help="Output Excel file path (default: output/opportunities.xlsx)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )
    args = parser.parse_args()

    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("  Student Opportunities Aggregator  ")
    logger.info("=" * 60)
    logger.info("Starting scraping pipeline …")
    start = time.time()

    # 1. Scrape
    raw_records = run_all_scrapers()

    # 2. Clean & deduplicate
    logger.info("Cleaning and deduplicating records …")
    before_clean = len(raw_records)
    df = clean_all(raw_records)
    after_clean = len(df)
    duplicates_removed = before_clean - after_clean
    logger.info("Duplicates removed: %d", duplicates_removed)
    logger.info("Final clean records: %d", after_clean)

    if df.empty:
        logger.warning("No records to export. Check network access and scraper logs.")
        sys.exit(0)

    # 3. Export
    output_path = Path(args.output)
    logger.info("Exporting to Excel: %s …", output_path)
    export_to_excel(df, output_path)

    elapsed = time.time() - start
    logger.info("=" * 60)
    logger.info("✅ Pipeline complete in %.1f seconds.", elapsed)
    logger.info("   Excel file: %s", output_path.resolve())
    logger.info("   Opportunities exported: %d", after_clean)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
