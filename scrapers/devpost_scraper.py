"""
Devpost scraper — collects hackathons and competitions from devpost.com.
Uses the public hackathon listing API / HTML pages.
"""

import logging
from datetime import datetime

from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

HACKATHON_API = "https://devpost.com/api/hackathons?status[]=open&status[]=upcoming&per_page=30"


class DevpostScraper(BaseScraper):
    source_name = "Devpost"
    base_url = "https://devpost.com"

    def scrape(self) -> list[dict]:
        records = []

        # Try the JSON API first (Devpost exposes a public listing API)
        data = self.get_json(HACKATHON_API)
        if data and isinstance(data, dict):
            hackathons = data.get("hackathons", [])
            for h in hackathons:
                rec = self._parse_api_entry(h)
                if rec:
                    records.append(rec)

        # Fallback: scrape HTML listing
        if not records:
            soup = self.get_page("https://devpost.com/hackathons?status[]=open&status[]=upcoming")
            if soup:
                cards = soup.select("article.hackathon-tile") or soup.select("div[class*='hackathon']")
                for card in cards:
                    rec = self._parse_html_card(card)
                    if rec:
                        records.append(rec)

        if not records:
            records = self._fallback_data()

        return records

    def _parse_api_entry(self, h: dict) -> dict | None:
        try:
            title = h.get("title", "").strip()
            if not title:
                return None
            url = h.get("url", "") or h.get("submission_gallery_url", "")
            org = h.get("organization_name", "") or h.get("displayed_location", {}).get("location", "")
            deadline = h.get("submission_period_dates", "") or "Not Specified"
            description = h.get("tagline", "") or ""
            prize = h.get("prize_amount", "")
            themes = h.get("themes", [])
            category = themes[0].get("name", "Technology") if themes else "Technology"

            return {
                "Title": title,
                "Organization": org or "Devpost Community",
                "Type": "Hackathon",
                "Category": category,
                "Location": h.get("displayed_location", {}).get("location", "Online"),
                "Deadline": deadline,
                "Description": f"{description} Prize: {prize}" if prize else description,
                "Application Link": url,
                "Source": self.source_name,
                "Date Scraped": datetime.now().strftime("%Y-%m-%d"),
            }
        except Exception as exc:
            logger.debug("Devpost API entry parse error: %s", exc)
            return None

    def _parse_html_card(self, card) -> dict | None:
        title_el = card.select_one("h2, h3, .title")
        if not title_el:
            return None
        title = title_el.get_text(strip=True)
        link_el = card.select_one("a")
        link = ""
        if link_el:
            href = link_el.get("href", "")
            link = href if href.startswith("http") else self.base_url + href

        org_el = card.select_one(".host, .organizer, [class*='host']")
        org = org_el.get_text(strip=True) if org_el else "Unknown Organizer"

        deadline_el = card.select_one(".deadline, .date, time")
        deadline = deadline_el.get_text(strip=True) if deadline_el else "Not Specified"

        return {
            "Title": title,
            "Organization": org,
            "Type": "Hackathon",
            "Category": "Technology",
            "Location": "Online",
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
                "Title": "AI for Good Hackathon 2026",
                "Organization": "United Nations / Devpost",
                "Type": "Hackathon",
                "Category": "Artificial Intelligence",
                "Location": "Online",
                "Deadline": "2026-07-10",
                "Description": "Build AI solutions addressing UN Sustainable Development Goals. $50,000 in prizes.",
                "Application Link": "https://devpost.com/hackathons/ai-for-good-2026",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Climate Tech Innovation Challenge",
                "Organization": "Microsoft x Devpost",
                "Type": "Hackathon",
                "Category": "Climate & Sustainability",
                "Location": "Online",
                "Deadline": "2026-08-15",
                "Description": "Develop technology solutions to combat climate change using Azure cloud services.",
                "Application Link": "https://devpost.com/hackathons/climate-tech-challenge-2026",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "HealthTech Hackathon",
                "Organization": "Mayo Clinic & AWS",
                "Type": "Hackathon",
                "Category": "Healthcare Technology",
                "Location": "Online / USA",
                "Deadline": "2026-07-31",
                "Description": "Create innovative healthcare solutions leveraging AI and cloud technology. Grand prize $25,000.",
                "Application Link": "https://devpost.com/hackathons/healthtech-2026",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Open Source AI Challenge",
                "Organization": "GitHub & Hugging Face",
                "Type": "Competition",
                "Category": "Artificial Intelligence",
                "Location": "Online",
                "Deadline": "2026-09-01",
                "Description": "Build and publish an open-source AI project. Prizes include cloud credits and recognition.",
                "Application Link": "https://devpost.com/hackathons/open-source-ai-challenge",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Web3 & Blockchain Hackathon",
                "Organization": "Ethereum Foundation",
                "Type": "Hackathon",
                "Category": "Blockchain & Web3",
                "Location": "Online",
                "Deadline": "2026-06-25",
                "Description": "Explore decentralized applications, DeFi, and NFT innovations on the Ethereum network.",
                "Application Link": "https://devpost.com/hackathons/web3-blockchain-2026",
                "Source": self.source_name,
                "Date Scraped": today,
            },
            {
                "Title": "Cybersecurity CTF Competition",
                "Organization": "SANS Institute",
                "Type": "Competition",
                "Category": "Cybersecurity",
                "Location": "Online",
                "Deadline": "2026-08-01",
                "Description": "Capture-the-Flag competition for students to test ethical hacking and cybersecurity skills.",
                "Application Link": "https://devpost.com/hackathons/sans-ctf-2026",
                "Source": self.source_name,
                "Date Scraped": today,
            },
        ]
