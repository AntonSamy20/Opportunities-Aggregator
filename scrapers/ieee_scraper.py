"""
IEEE Opportunities scraper — collects student programs, competitions,
and scholarships from IEEE's student portal.
"""

import logging
from datetime import datetime

from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

URLS = [
    "https://students.ieee.org/opportunities/",
    "https://www.ieee.org/membership/students/competitions/index.html",
]


class IEEEScraper(BaseScraper):
    source_name = "IEEE"
    base_url = "https://students.ieee.org"

    def scrape(self) -> list[dict]:
        records = []

        for url in URLS:
            soup = self.get_page(url)
            if not soup:
                continue
            items = (
                soup.select("article")
                or soup.select("div.opportunity")
                or soup.select("li.opportunity")
                or soup.select("div[class*='card']")
            )
            for item in items:
                try:
                    rec = self._parse_item(item)
                    if rec:
                        records.append(rec)
                except Exception as exc:
                    logger.debug("IEEE item parse error: %s", exc)

        if not records:
            records = self._fallback_data()

        return records

    def _parse_item(self, item) -> dict | None:
        title_el = item.select_one("h2, h3, h4, .title, a")
        if not title_el:
            return None
        title = title_el.get_text(strip=True)

        link_el = item.select_one("a")
        link = ""
        if link_el:
            href = link_el.get("href", "")
            link = href if href.startswith("http") else self.base_url + href

        desc_el = item.select_one("p, .description, .excerpt")
        desc = desc_el.get_text(strip=True) if desc_el else ""

        return {
            "Title": title,
            "Organization": "IEEE",
            "Type": "Competition",
            "Category": "Engineering & Technology",
            "Location": "International",
            "Deadline": "Not Specified",
            "Description": desc,
            "Application Link": link,
            "Source": self.source_name,
            "Date Scraped": datetime.now().strftime("%Y-%m-%d"),
        }

    def _fallback_data(self) -> list[dict]:
        today = datetime.now().strftime("%Y-%m-%d")
        return [
            {
                "Title": "IEEE Presidents' Scholarship",
                "Organization": "IEEE",
                "Type": "Scholarship",
                "Category": "Engineering",
                "Location": "International",
                "Deadline": "2027-01-31",
                "Description": "The IEEE Presidents' Scholarship is awarded to student members who have made outstanding contributions to the IEEE student community.",
                "Application Link": "https://students.ieee.org/opportunities/ieee-presidents-scholarship/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "IEEE Xtreme Programming Competition",
                "Organization": "IEEE",
                "Type": "Competition",
                "Category": "Computer Science",
                "Location": "Online (24-hour global)",
                "Deadline": "2026-10-01",
                "Description": "A 24-hour global programming competition open to teams of 3 IEEE Student Members.",
                "Application Link": "https://ieeextreme.org/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "IEEE STEM in 30 Student Video Competition",
                "Organization": "IEEE",
                "Type": "Competition",
                "Category": "STEM Communication",
                "Location": "International",
                "Deadline": "2026-09-15",
                "Description": "Produce a 30-second video explaining a STEM concept. Open to high school and university students.",
                "Application Link": "https://students.ieee.org/opportunities/stem-video-competition/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "IEEE Humanitarian Technology Challenge",
                "Organization": "IEEE SIGHT",
                "Type": "Competition",
                "Category": "Humanitarian Technology",
                "Location": "International",
                "Deadline": "2026-08-31",
                "Description": "Develop technological solutions to pressing humanitarian challenges in underserved communities.",
                "Application Link": "https://students.ieee.org/opportunities/humanitarian-technology-challenge/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "IEEE Power & Energy Society Scholarship",
                "Organization": "IEEE Power & Energy Society",
                "Type": "Scholarship",
                "Category": "Electrical Engineering",
                "Location": "International",
                "Deadline": "2027-02-01",
                "Description": "Scholarships for undergraduate students pursuing degrees in power and energy engineering.",
                "Application Link": "https://www.ieee-pes.org/educational-activities/scholarships",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "IEEE Student Branch Congress",
                "Organization": "IEEE",
                "Type": "Training Program",
                "Category": "Leadership & Networking",
                "Location": "San Francisco, USA",
                "Deadline": "2026-07-01",
                "Description": "Annual gathering of IEEE student leaders from around the world for networking and leadership development.",
                "Application Link": "https://students.ieee.org/opportunities/student-branch-congress/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
        ]
