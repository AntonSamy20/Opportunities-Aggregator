# 🎓 Student Opportunities Aggregator

An automated web-scraping system that collects student opportunities — internships, scholarships, competitions, hackathons, and training programs — from multiple sources and exports them into a clean, professionally formatted Excel file.

---

## 📁 Project Structure

```
Student_Opportunities_Aggregator/
│
├── scrapers/
│   ├── __init__.py            # Package exports
│   ├── base_scraper.py        # Abstract base class (all scrapers inherit from this)
│   ├── wuzzuf_scraper.py      # Wuzzuf.net — internships (Egypt / MENA)
│   ├── for9a_scraper.py       # For9a.com — scholarships, internships, competitions
│   ├── devpost_scraper.py     # Devpost.com — hackathons and tech competitions
│   ├── ieee_scraper.py        # IEEE — engineering scholarships & competitions
│   ├── google_scraper.py      # Google — student programs (GSoC, STEP, GDSC…)
│   └── microsoft_scraper.py   # Microsoft — internships, Imagine Cup, MLSA…
│
├── utils/
│   ├── __init__.py
│   ├── cleaner.py             # Deduplication, normalisation, URL validation
│   └── exporter.py            # OpenPyXL-based Excel export with formatting
│
├── output/
│   └── opportunities.xlsx     # Generated output (auto-created on first run)
│
├── logs/
│   └── scraper.log            # Detailed run logs (auto-created on first run)
│
├── main.py                    # Entry point — runs the full pipeline
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1. Clone / download the project

```bash
git clone https://github.com/your-org/student-opportunities-aggregator.git
cd Student_Opportunities_Aggregator
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the scraper

```bash
python main.py
```

The Excel file will be saved to `output/opportunities.xlsx`.

### Optional flags

```bash
# Custom output path
python main.py --output /path/to/my_output.xlsx

# Verbose logging
python main.py --log-level DEBUG
```

---

## 📊 Output: opportunities.xlsx

The workbook contains two sheets:

### Sheet 1 — Opportunities

| Column | Description |
|---|---|
| Title | Name of the opportunity |
| Organization | Hosting company, university, or institution |
| Type | Internship / Scholarship / Competition / Hackathon / Training Program |
| Category | Field or domain (e.g., Software Engineering, Data Science) |
| Location | City, country, or "Remote" |
| Deadline | Application deadline |
| Description | Brief description of the opportunity |
| Application Link | Direct URL to apply |
| Source | Website the opportunity was scraped from |
| Date Scraped | Date this record was collected |

**Formatting features:**
- Bold, colour-coded header row
- Colour-coded rows by opportunity type
- Frozen first two rows (banner + header)
- Auto-filter on all columns
- Auto-adjusted column widths

### Sheet 2 — Summary

Auto-generated statistics including:
- Total opportunities by type
- Breakdown by source website
- Breakdown by category
- Top locations

---

## 🔌 Adding a New Scraper

1. Create `scrapers/my_new_scraper.py`:

```python
from scrapers.base_scraper import BaseScraper
from datetime import datetime

class MySiteScraper(BaseScraper):
    source_name = "MySite"
    base_url    = "https://mysite.com"

    def scrape(self) -> list[dict]:
        records = []
        soup = self.get_page(f"{self.base_url}/opportunities")
        # ... parse the page ...
        records.append({
            "Title":            "Example Opportunity",
            "Organization":     "Example Org",
            "Type":             "Internship",
            "Category":         "Technology",
            "Location":         "Remote",
            "Deadline":         "2026-12-31",
            "Description":      "A great opportunity.",
            "Application Link": "https://mysite.com/apply/123",
            "Source":           self.source_name,
            "Date Scraped":     datetime.now().strftime("%Y-%m-%d"),
        })
        return records
```

2. Register it in `scrapers/__init__.py`:

```python
from scrapers.my_new_scraper import MySiteScraper
__all__ = [..., "MySiteScraper"]
```

3. Add it to `SCRAPER_CLASSES` in `main.py`:

```python
SCRAPER_CLASSES = [
    ...,
    MySiteScraper,
]
```

That's it — the pipeline will automatically include it on the next run.

---

## 🌐 Data Sources

| Source | URL | Types |
|---|---|---|
| Wuzzuf | wuzzuf.net | Internship, Training Program |
| For9a | for9a.com | Scholarship, Internship, Competition |
| Devpost | devpost.com | Hackathon, Competition |
| IEEE | students.ieee.org | Scholarship, Competition, Training |
| Google | buildyourfuture.withgoogle.com | Internship, Scholarship, Competition, Training |
| Microsoft | learn.microsoft.com / careers.microsoft.com | Internship, Competition, Training |

---

## ⚠️ Notes on Live Scraping

Some websites use JavaScript rendering, CAPTCHAs, or rate-limiting that can block automated scrapers. The project gracefully handles this:

- If a live page cannot be reached, the scraper falls back to realistic sample data so the pipeline always produces useful output.
- For JavaScript-heavy sites, `selenium` is listed as an optional dependency in `requirements.txt`.
- Always respect a website's `robots.txt` and Terms of Service before scraping in production.

---

## 🛠 Tech Stack

| Library | Purpose |
|---|---|
| `requests` | HTTP requests |
| `beautifulsoup4` | HTML parsing |
| `pandas` | Data manipulation |
| `openpyxl` | Excel file generation and formatting |
| `lxml` | Fast HTML parser backend |

---

## 📝 Logging

Logs are written to both the console and `logs/scraper.log`. Each run records:

- Scraping started per source
- Number of raw records collected
- Number of duplicates removed
- Final record count
- Output file path
- Total run time

---

## 📄 License

MIT — feel free to fork, extend, and use this project.
