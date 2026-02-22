"""
adp_scraper.py
Scrapes the official Paris Aéroport website for CDG arrivals.
URL: https://www.parisaeroport.fr/passagers/vols/paris-charles-de-gaulle/arrivees

This gives us the most accurate data including:
- Official terminal (T1, T2A, T2B, T2C, T2D, T2E, T2F, T2G, T3)
- Real-time status (On time / Delayed / Landed)
- Origin city & airline
- Gate information

Note: The ADP site uses JavaScript rendering for some parts.
This scraper uses httpx + BeautifulSoup for the static HTML layer,
with graceful fallback if the site structure changes.
"""
import httpx
import pandas as pd
from datetime import datetime
from typing import Optional

from flights.cdg_data import get_capacity, get_exit_delay_minutes

# bs4 is an optional dependency — imported lazily to avoid import errors
# if BeautifulSoup is not installed (the code only runs when scraping is attempted)
try:
    from bs4 import BeautifulSoup
    _BS4_AVAILABLE = True
except ImportError:
    _BS4_AVAILABLE = False

ADP_URL = "https://www.parisaeroport.fr/passagers/vols/paris-charles-de-gaulle/arrivees"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def _parse_adp_html(html: str) -> pd.DataFrame:
    if not _BS4_AVAILABLE:
        raise ImportError("beautifulsoup4 is required for ADP scraping. Install it with: pip install beautifulsoup4")
    """
    Parse ADP arrivals HTML table into a DataFrame.
    Handles the typical table structure of parisaeroport.fr.
    """
    soup = BeautifulSoup(html, "html.parser")
    records = []
    today = datetime.utcnow().strftime("%Y-%m-%d")

    # ADP uses a flights table — look for rows with flight data
    # The table structure may vary; we try multiple selectors
    rows = soup.select("tr.flight-row, tr[data-flight], .flight-list__item, tr.odd, tr.even")

    if not rows:
        # Fallback: look for any table rows with enough columns
        tables = soup.find_all("table")
        for table in tables:
            rows = table.find_all("tr")
            if len(rows) > 5:
                break

    for row in rows:
        cols = row.find_all(["td", "th"])
        if len(cols) < 4:
            continue

        texts = [c.get_text(strip=True) for c in cols]

        # Try to extract key fields by position or data attributes
        flight_number = row.get("data-flight-number") or texts[0] if texts else "N/A"
        airline = row.get("data-airline") or texts[1] if len(texts) > 1 else "Unknown"
        origin = texts[2] if len(texts) > 2 else "Unknown"
        scheduled = texts[3] if len(texts) > 3 else ""
        terminal = row.get("data-terminal") or (texts[4] if len(texts) > 4 else "T2")
        status = texts[-1] if texts else "Unknown"

        # Clean terminal format
        terminal = terminal.strip().upper()
        if not terminal.startswith("T"):
            terminal = "T2"

        records.append({
            "flight_number": flight_number,
            "airline":       airline,
            "from_airport":  origin,
            "from_country":  "Unknown",  # ADP shows city, not country
            "from_city":     origin,
            "to_airport":    "CDG",
            "to_country":    "France",
            "aircraft":      "A320",  # not shown on ADP
            "status":        status,
            "departure_time": None,
            "arrival_time":  None,
            "date":          today,
            "terminal":      terminal,
            "capacity":      get_capacity("A320"),
            "exit_delay_min": 40,
            "exit_time":     None,
        })

    return pd.DataFrame(records) if records else pd.DataFrame()


async def fetch_arrivals_adp() -> pd.DataFrame:
    """
    Scrape today's CDG arrivals from the official ADP website.
    Returns a DataFrame with available flight data.
    Falls back gracefully if the site is unreachable or structure changed.
    """
    try:
        async with httpx.AsyncClient(
            timeout=20.0,
            follow_redirects=True,
            headers=HEADERS,
        ) as client:
            response = await client.get(ADP_URL)

            if response.status_code != 200:
                raise ValueError(f"ADP site returned HTTP {response.status_code}")

            df = _parse_adp_html(response.text)

            if df.empty:
                raise ValueError("ADP HTML parsed but no flight rows found "
                                  "(site may require JavaScript rendering)")

            print(f"Info: ADP scraper fetched {len(df)} flights for CDG today.")
            return df

    except Exception as e:
        raise ValueError(f"ADP scraper failed: {e}")

