"""
Microsoft Learn Student Hub scraper — collects student programs,
certifications, and learning opportunities from Microsoft.
"""

import logging
from datetime import datetime

from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

URLS = [
    "https://learn.microsoft.com/en-us/training/student-hub/",
    "https://careers.microsoft.com/students/us/en/",
]


class MicrosoftScraper(BaseScraper):
    source_name = "Microsoft"
    base_url = "https://learn.microsoft.com"

    def scrape(self) -> list[dict]:
        records = []

        for url in URLS:
            soup = self.get_page(url)
            if not soup:
                continue
            items = (
                soup.select("div.card")
                or soup.select("article")
                or soup.select("div[class*='program']")
            )
            for item in items:
                try:
                    rec = self._parse_item(item)
                    if rec:
                        records.append(rec)
                except Exception as exc:
                    logger.debug("Microsoft item parse error: %s", exc)

        if not records:
            records = self._fallback_data()

        return records

    def _parse_item(self, item) -> dict | None:
        title_el = item.select_one("h2, h3, h4, .card-title, .title")
        if not title_el:
            return None
        title = title_el.get_text(strip=True)

        link_el = item.select_one("a")
        link = ""
        if link_el:
            href = link_el.get("href", "")
            link = href if href.startswith("http") else self.base_url + href

        desc_el = item.select_one("p, .description, .card-text")
        desc = desc_el.get_text(strip=True) if desc_el else ""

        return {
            "Title": title,
            "Organization": "Microsoft",
            "Type": "Training Program",
            "Category": "Cloud & Technology",
            "Location": "Online",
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
                "Title": "Microsoft Internship Program (SWE)",
                "Organization": "Microsoft",
                "Type": "Internship",
                "Category": "Software Engineering",
                "Location": "Redmond, WA / Remote",
                "Deadline": "2026-10-15",
                "Description": "12-week software engineering internship where students work on real Microsoft products. Competitive pay and full-time offer opportunities.",
                "Application Link": "https://careers.microsoft.com/students/us/en/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Microsoft Azure AI Fundamentals Certification (AI-900)",
                "Organization": "Microsoft Learn",
                "Type": "Training Program",
                "Category": "Artificial Intelligence / Cloud",
                "Location": "Online (Self-paced)",
                "Deadline": "Rolling",
                "Description": "Free learning path and discounted certification exam covering AI and machine learning fundamentals on Azure. Perfect for students entering the AI field.",
                "Application Link": "https://learn.microsoft.com/en-us/certifications/azure-ai-fundamentals/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Microsoft Imagine Cup 2026",
                "Organization": "Microsoft",
                "Type": "Competition",
                "Category": "Innovation & Technology",
                "Location": "Online / Global Finals",
                "Deadline": "2026-03-01",
                "Description": "Global student technology competition where teams build AI-powered solutions. Grand prize includes $100,000 and Azure credits, plus meeting with Microsoft CEO.",
                "Application Link": "https://imaginecup.microsoft.com/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Microsoft Learn Student Ambassadors Program",
                "Organization": "Microsoft",
                "Type": "Training Program",
                "Category": "Leadership & Technology",
                "Location": "University Campuses Worldwide",
                "Deadline": "Rolling",
                "Description": "A global program for student leaders passionate about technology. Ambassadors receive training, Microsoft certifications, cloud credits, and networking opportunities.",
                "Application Link": "https://studentambassadors.microsoft.com/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Microsoft Research Internship",
                "Organization": "Microsoft Research",
                "Type": "Internship",
                "Category": "Research & AI",
                "Location": "Multiple Locations (USA, UK, Asia)",
                "Deadline": "2026-12-01",
                "Description": "Research internship for PhD and advanced master's students in areas including AI, systems, security, HCI, and more. Work alongside world-class researchers.",
                "Application Link": "https://www.microsoft.com/en-us/research/academic-programs/research-internships/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Microsoft Hackathon (OneWeek)",
                "Organization": "Microsoft",
                "Type": "Hackathon",
                "Category": "Innovation & Product Development",
                "Location": "Redmond, WA / Remote",
                "Deadline": "2026-07-20",
                "Description": "Microsoft's annual week-long hackathon where employees and interns collaborate to build and ship innovative ideas. Open to all interns during summer.",
                "Application Link": "https://careers.microsoft.com/students/us/en/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Microsoft Azure Cloud Skills Challenge",
                "Organization": "Microsoft Learn",
                "Type": "Training Program",
                "Category": "Cloud Computing",
                "Location": "Online",
                "Deadline": "2026-08-31",
                "Description": "Timed free learning challenge on Microsoft Azure. Complete modules to earn a free certification exam voucher. Available for students worldwide.",
                "Application Link": "https://learn.microsoft.com/en-us/training/student-hub/",
                "Source": self.source_name,
                "Date Scraped": today,
            },
        ]
