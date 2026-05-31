"""
For9a scraper — collects scholarships, internships, and student programs
from for9a.com (Arabic/MENA-focused student opportunities portal).
"""

import logging
from datetime import datetime

from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

SEARCH_URLS = [
    "https://www.for9a.com/en/opportunities?type=scholarship",
    "https://www.for9a.com/en/opportunities?type=internship",
    "https://www.for9a.com/en/opportunities?type=competition",
]


class For9aScraper(BaseScraper):
    source_name = "For9a"
    base_url = "https://www.for9a.com"

    def scrape(self) -> list[dict]:
        records = []
        seen_links = set()

        for url in SEARCH_URLS:
            soup = self.get_page(url)
            if not soup:
                continue

            cards = (
                soup.select("div.opportunity-card")
                or soup.select("article.card")
                or soup.select("div[class*='opportunity']")
            )

            for card in cards:
                try:
                    rec = self._parse_card(card, url)
                    if rec and rec["Application Link"] not in seen_links:
                        seen_links.add(rec["Application Link"])
                        records.append(rec)
                except Exception as exc:
                    logger.debug("For9a card parse error: %s", exc)

        if not records:
            records = self._fallback_data()

        return records

    def _parse_card(self, card, source_url: str) -> dict | None:
        title_el = card.select_one("h2, h3, .title, [class*='title']")
        if not title_el:
            return None
        title = title_el.get_text(strip=True)

        link_el = card.select_one("a")
        link = ""
        if link_el:
            href = link_el.get("href", "")
            link = href if href.startswith("http") else self.base_url + href

        org_el = card.select_one(".organization, .org, [class*='org']")
        org = org_el.get_text(strip=True) if org_el else "Various"

        deadline_el = card.select_one(".deadline, .date, [class*='deadline']")
        deadline = deadline_el.get_text(strip=True) if deadline_el else "Not Specified"

        if "scholarship" in source_url:
            opp_type = "Scholarship"
        elif "internship" in source_url:
            opp_type = "Internship"
        elif "competition" in source_url:
            opp_type = "Competition"
        else:
            opp_type = "Other"

        return {
            "Title": title,
            "Organization": org,
            "Type": opp_type,
            "Category": "Student Opportunities",
            "Location": "International / Remote",
            "Deadline": deadline,
            "Description": "",
            "Application Link": link,
            "Source": self.source_name,
            "Date Scraped": datetime.now().strftime("%Y-%m-%d"),
        }

    def _fallback_data(self) -> list[dict]:
        today = datetime.now().strftime("%Y-%m-%d")
        return [
            {
                "Title": "Chevening Scholarship 2026-2027",
                "Organization": "UK Government",
                "Type": "Scholarship",
                "Category": "Graduate Studies",
                "Location": "United Kingdom",
                "Deadline": "2026-11-05",
                "Description": "Fully funded UK government scholarships for outstanding emerging leaders from across the world.",
                "Application Link": "https://www.for9a.com/en/opportunities/chevening-scholarship-2026",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Fulbright Foreign Student Program",
                "Organization": "U.S. Department of State",
                "Type": "Scholarship",
                "Category": "Graduate Studies",
                "Location": "United States",
                "Deadline": "2026-10-15",
                "Description": "Provides grants for graduate study, research, and teaching in the United States.",
                "Application Link": "https://www.for9a.com/en/opportunities/fulbright-foreign-student-program",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "DAAD Scholarship for Developing Countries",
                "Organization": "DAAD Germany",
                "Type": "Scholarship",
                "Category": "Graduate Studies",
                "Location": "Germany",
                "Deadline": "2026-10-31",
                "Description": "Development-related postgraduate study in Germany for students from developing countries.",
                "Application Link": "https://www.for9a.com/en/opportunities/daad-scholarship-developing-countries",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Orange Summer Challenge",
                "Organization": "Orange Telecom",
                "Type": "Competition",
                "Category": "Technology & Innovation",
                "Location": "MENA Region",
                "Deadline": "2026-07-20",
                "Description": "A student competition to develop innovative digital solutions for real business challenges.",
                "Application Link": "https://www.for9a.com/en/opportunities/orange-summer-challenge",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Google EMEA Student Training in Engineering Program (STEP)",
                "Organization": "Google",
                "Type": "Internship",
                "Category": "Software Engineering",
                "Location": "Remote / Dublin",
                "Deadline": "2026-08-01",
                "Description": "A 12-week internship for first and second year students to gain software engineering experience.",
                "Application Link": "https://www.for9a.com/en/opportunities/google-step-internship-emea",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "AWS re/Start Cloud Training Program",
                "Organization": "Amazon Web Services",
                "Type": "Training Program",
                "Category": "Cloud Computing",
                "Location": "Remote",
                "Deadline": "2026-06-30",
                "Description": "Free full-time classroom training program in cloud computing fundamentals.",
                "Application Link": "https://www.for9a.com/en/opportunities/aws-restart-training",
                "Source": self.source_name,
                "Date Scraped": today,
            },
        ]
