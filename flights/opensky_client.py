"""
opensky_client.py
Fetches real flight arrival data from OpenSky Network — completely FREE.
No API key required for anonymous access.

API docs: https://opensky-network.org/apidoc/rest.html#arrivals-by-airport
CDG ICAO code: LFPG

Rate limits (anonymous):
  - 100 requests/hour (enough for our use case with 6h caching)
  - Historical data: last 7 days (30 days with free account)
"""
import httpx
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional

from flights.icao_lookup import get_airline_name, get_airport_info
from flights.cdg_data import get_terminal, get_capacity, get_exit_delay_minutes

OPENSKY_BASE = "https://opensky-network.org/api"
CDG_ICAO = "LFPG"

# Optional credentials for extended history (30 days instead of 7)
# Leave empty to use anonymous access
OPENSKY_USER = ""
OPENSKY_PASS = ""


def _unix(dt: datetime) -> int:
    """Convert datetime to Unix timestamp (UTC)."""
    return int(dt.timestamp())


async def fetch_arrivals_opensky(
    airport_icao: str = CDG_ICAO,
    days: int = 7,
    username: str = OPENSKY_USER,
    password: str = OPENSKY_PASS,
) -> pd.DataFrame:
    """
    Fetch real arrival data from OpenSky Network for the last `days` days.
    Returns an enriched DataFrame compatible with the rest of the pipeline.
    OpenSky max window per request = 7 days.
    """
    now = datetime.utcnow()
    start = now - timedelta(days=min(days, 7))  # OpenSky free limit

    begin_ts = _unix(start)
    end_ts = _unix(now)

    url = f"{OPENSKY_BASE}/flights/arrival"
    params = {
        "airport": airport_icao,
        "begin": begin_ts,
        "end": end_ts,
    }

    # Auth only if credentials provided
    auth = (username, password) if username else None

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                params=params,
                auth=auth,
            )
            if response.status_code == 404:
                # OpenSky returns 404 when no flights found (not an error)
                return pd.DataFrame()
            if response.status_code == 403:
                raise ValueError("OPENSKY_403: Rate limited or credentials issue")
            response.raise_for_status()
            raw = response.json()
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"OpenSky request failed: {e}")

    if not raw or not isinstance(raw, list):
        return pd.DataFrame()

    records = []
    for flight in raw:
        if not isinstance(flight, dict):
            continue

        callsign = (flight.get("callsign") or "").strip()
        if not callsign:
            continue

        departure_icao = flight.get("estDepartureAirport") or ""
        origin_info = get_airport_info(departure_icao)

        airline = get_airline_name(callsign)

        # Timestamps from OpenSky
        last_seen = flight.get("lastSeen")   # arrival (unix)
        first_seen = flight.get("firstSeen")  # departure (unix)

        arrival_dt = (
            datetime.utcfromtimestamp(last_seen) if last_seen else None
        )
        departure_dt = (
            datetime.utcfromtimestamp(first_seen) if first_seen else None
        )

        from_country = origin_info["country"]
        from_city = origin_info["city"]
        from_airport = origin_info["name"]

        # Enrich
        terminal = get_terminal(airline)
        # Aircraft not available from OpenSky arrivals endpoint — use default
        aircraft = "A320"
        capacity = get_capacity(aircraft)
        exit_delay = get_exit_delay_minutes(from_country)
        exit_time = (
            arrival_dt + timedelta(minutes=exit_delay) if arrival_dt else None
        )

        records.append({
            "flight_number":  callsign,
            "airline":        airline,
            "from_airport":   from_airport,
            "from_country":   from_country,
            "from_city":      from_city,
            "to_airport":     airport_icao,
            "to_country":     "France",
            "aircraft":       aircraft,
            "status":         "Landed",
            "departure_time": departure_dt,
            "arrival_time":   arrival_dt,
            "date":           arrival_dt.strftime("%Y-%m-%d") if arrival_dt else None,
            "terminal":       terminal,
            "capacity":       capacity,
            "exit_delay_min": exit_delay,
            "exit_time":      exit_time,
        })

    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)
    df = df.dropna(subset=["arrival_time"])
    df = df.sort_values("arrival_time").reset_index(drop=True)

    print(f"Info: OpenSky returned {len(df)} arrivals for {airport_icao} "
          f"({start.strftime('%Y-%m-%d')} → {now.strftime('%Y-%m-%d')})")

    return df

