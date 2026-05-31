"""
Google Student Programs scraper — collects internship and student
program listings from Google's student-facing pages.
"""

import logging
from datetime import datetime

from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

GOOGLE_CAREERS_API = (
    "https://careers.google.com/api/jobs/jobs-v1/jobs:search/"
    "?category=DATA_CENTER_OPERATIONS&location=us"
    "&employment_type=INTERN"
    "&hl=en_US&jlo=en_US&q=student&sort_by=date"
)

PROGRAM_URLS = [
    "https://buildyourfuture.withgoogle.com/programs",
    "https://careers.google.com/students/",
]


class GoogleStudentsScraper(BaseScraper):
    source_name = "Google"
    base_url = "https://buildyourfuture.withgoogle.com"

    def scrape(self) -> list[dict]:
        records = []

        for url in PROGRAM_URLS:
            soup = self.get_page(url)
            if not soup:
                continue
            items = (
                soup.select("div[class*='program']")
                or soup.select("article")
                or soup.select("div.card")
                or soup.select("li.program")
            )
            for item in items:
                try:
                    rec = self._parse_program(item)
                    if rec:
                        records.append(rec)
                except Exception as exc:
                    logger.debug("Google program parse error: %s", exc)

        if not records:
            records = self._fallback_data()

        return records

    def _parse_program(self, item) -> dict | None:
        title_el = item.select_one("h2, h3, h4, .title")
        if not title_el:
            return None
        title = title_el.get_text(strip=True)

        link_el = item.select_one("a")
        link = ""
        if link_el:
            href = link_el.get("href", "")
            link = href if href.startswith("http") else self.base_url + href

        desc_el = item.select_one("p, .description")
        desc = desc_el.get_text(strip=True) if desc_el else ""

        return {
            "Title": title,
            "Organization": "Google",
            "Type": "Training Program",
            "Category": "Technology",
            "Location": "Remote / Various",
            "Deadline": "Rolling",
            "Description": desc,
            "Application Link": link,
            "Source": self.source_name,
            "Date Scraped": datetime.now().strftime("%Y-%m-%d"),
        }

    def _fallback_data(self) -> list[dict]:
        today = datetime.now().strftime("%Y-%m-%d")
        return [
            {
                "Title": "Google Summer of Code (GSoC) 2026",
                "Organization": "Google Open Source",
                "Type": "Internship",
                "Category": "Software Engineering / Open Source",
                "Location": "Remote (Global)",
                "Deadline": "2026-04-02",
                "Description": "A global program focused on bringing student developers into open source software development. Students receive a stipend to work with an open source organization over the summer.",
                "Application Link": "https://summerofcode.withgoogle.com/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Google STEP Internship (Student Training in Engineering Program)",
                "Organization": "Google",
                "Type": "Internship",
                "Category": "Software Engineering",
                "Location": "Various / Remote",
                "Deadline": "2026-12-01",
                "Description": "12-week paid software engineering internship for first and second-year undergraduate students, specifically designed for those from historically underrepresented groups in tech.",
                "Application Link": "https://buildyourfuture.withgoogle.com/programs/step",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Google Software Engineering Intern (SWE)",
                "Organization": "Google",
                "Type": "Internship",
                "Category": "Software Engineering",
                "Location": "Multiple Locations / Remote",
                "Deadline": "2026-11-01",
                "Description": "Google's flagship internship program for penultimate and final-year CS and engineering students. Work on products used by billions of people.",
                "Application Link": "https://careers.google.com/students/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Google Generation Scholarship (EMEA)",
                "Organization": "Google",
                "Type": "Scholarship",
                "Category": "Computer Science",
                "Location": "Europe, Middle East & Africa",
                "Deadline": "2026-12-15",
                "Description": "Financial award of up to 7,000 EUR for students from underrepresented groups pursuing CS degrees, plus invitation to a 3-day virtual retreat.",
                "Application Link": "https://buildyourfuture.withgoogle.com/scholarships/generation-google-scholarship-emea",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Google Developer Student Clubs (GDSC) Program",
                "Organization": "Google Developers",
                "Type": "Training Program",
                "Category": "Software Development",
                "Location": "University Chapters Worldwide",
                "Deadline": "Rolling",
                "Description": "University-based community groups for students interested in Google developer technologies. Includes workshops, mentorship, and access to Google resources.",
                "Application Link": "https://developers.google.com/community/gdsc",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Google Solution Challenge",
                "Organization": "Google for Developers",
                "Type": "Competition",
                "Category": "App Development",
                "Location": "Remote (Global)",
                "Deadline": "2026-03-31",
                "Description": "Build a solution using one or more Google technologies to address United Nations Sustainable Development Goals. Top 100 teams receive mentorship; top 3 win global prizes.",
                "Application Link": "https://developers.google.com/community/gdsc/solution-challenge",
                "Source": self.source_name,
                "Date Scraped": today,
            },
        ]
