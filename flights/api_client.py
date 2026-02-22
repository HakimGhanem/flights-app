import os
import pandas as pd
import httpx
from datetime import datetime, timedelta
from typing import List
from flights.cdg_data import get_terminal, get_capacity, get_exit_delay_minutes
from flights.demo_data import generate_demo_flights

# Data sources priority:
#   1. OpenSky Network  (free, anonymous, 7 days history, real ADS-B data)
#   2. FlightAPI.io     (paid / rate-limited)
#   3. ADP Scraper      (official CDG website — today only)
#   4. Demo data        (synthetic fallback)
DATA_SOURCE_LOG: List[str] = []  # populated at runtime for transparency

API_KEY = os.getenv("FLIGHTAPI_KEY")
BASE_URL = "https://api.flightapi.io/schedule"

_cache = {}
_cache_timestamps = {}
CACHE_TTL = 6 * 3600  # 6 hours — avoids rate limiting on free plan


def _enrich_flights(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enrich a flights DataFrame with:
    - terminal        : CDG terminal for each airline
    - capacity        : estimated passenger count for aircraft type
    - exit_delay_min  : minutes between landing and passengers exiting
    - exit_time       : arrival_time + exit_delay (when Uber demand peaks)
    """
    if df.empty:
        return df

    df["terminal"] = df["airline"].apply(get_terminal)
    df["capacity"] = df["aircraft"].apply(get_capacity)
    df["exit_delay_min"] = df["from_country"].apply(get_exit_delay_minutes)

    if "arrival_time" in df.columns:
        df["exit_time"] = pd.to_datetime(df["arrival_time"], errors="coerce") + \
                          pd.to_timedelta(df["exit_delay_min"], unit="m")

    return df

async def fetch_today_schedule(airport_iata: str) -> pd.DataFrame:
    if not API_KEY:
        raise ValueError("FLIGHTAPI_KEY environment variable not set")

    cache_key = airport_iata
    current_time = datetime.utcnow().timestamp()
    
    if cache_key in _cache:
        cached_time = _cache_timestamps.get(cache_key, 0)
        if current_time - cached_time < CACHE_TTL:
            return _cache[cache_key].copy()

    params = {
        "mode": "arrivals",
        "iata": airport_iata,
        "day": 1
    }

    url = f"{BASE_URL}/{API_KEY}"

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=20.0)) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
    except Exception as e:
        raise ValueError(f"Failed to fetch data from API: {str(e)}")

    # Проверяем структуру ответа
    if not isinstance(data, dict):
        return pd.DataFrame()
    
    airport_data = data.get("airport", {})
    if not airport_data:
        return pd.DataFrame()
    
    plugin_data = airport_data.get("pluginData", {})
    if not plugin_data:
        return pd.DataFrame()
    
    schedule = plugin_data.get("schedule", {})
    if not schedule:
        return pd.DataFrame()
    
    # Для arrivals используем ключ "arrivals"
    arrivals_data = schedule.get("arrivals", {})
    if not arrivals_data:
        return pd.DataFrame()
    
    arrivals = arrivals_data.get("data", [])
    
    if not arrivals:
        empty_df = pd.DataFrame()
        _cache[cache_key] = empty_df
        _cache_timestamps[cache_key] = current_time
        return empty_df

    flights_data = []
    for item in arrivals:
        if not isinstance(item, dict) or "flight" not in item:
            continue
            
        flight = item.get("flight", {})
        if not flight:
            continue
        
        # Для arrivals: origin - откуда летит, destination - куда (наш аэропорт)
        airport_info = flight.get("airport", {}) or {}
        origin = airport_info.get("origin", {}) or {}
        destination = airport_info.get("destination", {}) or {}
        
        # Origin - откуда прилетает (другие страны)
        origin_position = origin.get("position", {}) or {}
        origin_country = origin_position.get("country", {}) or {}
        origin_region = origin_position.get("region", {}) or {}
        
        # Destination - куда прилетает (наш аэропорт)
        dest_code = destination.get("code", {}) or {}
        dest_position = destination.get("position", {}) or {}
        dest_country = dest_position.get("country", {}) or {}
        
        identification = flight.get("identification", {}) or {}
        number = identification.get("number", {}) or {}
        airline = flight.get("airline", {}) or {}
        aircraft_data = flight.get("aircraft", {}) or {}
        model = aircraft_data.get("model", {}) or {}
        status = flight.get("status", {}) or {}
        time_info = flight.get("time", {}) or {}
        scheduled = time_info.get("scheduled", {}) or {}
        
        flight_record = {
            "flight_number": number.get("default", "N/A"),
            "airline": airline.get("name", "Unknown"),
            "from_airport": origin.get("name", "Unknown"),
            "from_country": origin_country.get("name", "Unknown"),
            "from_city": origin_region.get("city", "Unknown"),
            "to_airport": destination.get("name", airport_iata),
            "to_country": dest_country.get("name", "Unknown"),
            "aircraft": model.get("code", "N/A"),
            "status": status.get("text", "Unknown"),
            "departure_time": scheduled.get("departure"),
            "arrival_time": scheduled.get("arrival"),
        }
        flights_data.append(flight_record)
    
    if not flights_data:
        return pd.DataFrame()
    
    df = pd.DataFrame(flights_data)
    
    # Приведение типов
    if "departure_time" in df.columns:
        df["departure_time"] = pd.to_datetime(df["departure_time"], unit='s', errors="coerce")
    if "arrival_time" in df.columns:
        df["arrival_time"] = pd.to_datetime(df["arrival_time"], unit='s', errors="coerce")
    
    df["date"] = datetime.utcnow().strftime("%Y-%m-%d")

    df = _enrich_flights(df)

    _cache[cache_key] = df.copy()
    _cache_timestamps[cache_key] = current_time

    return df

async def fetch_schedule_for_day(airport_iata: str, day_offset: int = 0) -> pd.DataFrame:
    """
    Fetch schedule for a specific day.
    day_offset=0 → today, day_offset=1 → tomorrow, etc.
    FlightAPI convention: day=1 is today, day=2 is tomorrow, etc.
    """
    if not API_KEY:
        raise ValueError("FLIGHTAPI_KEY environment variable not set")

    # FlightAPI convention: day=1 = today, day=2 = tomorrow, day=3 = day after, etc.
    api_day = day_offset + 1

    # Per-day cache key to avoid redundant API calls
    cache_key = f"{airport_iata}_day{api_day}"
    current_time = datetime.utcnow().timestamp()
    if cache_key in _cache:
        if current_time - _cache_timestamps.get(cache_key, 0) < CACHE_TTL:
            return _cache[cache_key].copy()

    params = {
        "mode": "arrivals",
        "iata": airport_iata,
        "day": api_day
    }

    url = f"{BASE_URL}/{API_KEY}"

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=20.0)) as client:
            response = await client.get(url, params=params)
            if response.status_code == 403:
                raise ValueError(f"403_RATE_LIMIT: day={api_day} blocked by API (rate limit or plan restriction)")
            response.raise_for_status()
            data = response.json()
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Failed to fetch data from API: {str(e)}")

    # Check response structure
    if not isinstance(data, dict):
        return pd.DataFrame()
    
    airport_data = data.get("airport", {})
    if not airport_data:
        return pd.DataFrame()
    
    plugin_data = airport_data.get("pluginData", {})
    if not plugin_data:
        return pd.DataFrame()
    
    schedule = plugin_data.get("schedule", {})
    if not schedule:
        return pd.DataFrame()
    
    arrivals_data = schedule.get("arrivals", {})
    if not arrivals_data:
        return pd.DataFrame()
    
    arrivals = arrivals_data.get("data", [])
    
    if not arrivals:
        return pd.DataFrame()

    flights_data = []
    target_date = (datetime.utcnow() + timedelta(days=day_offset)).strftime("%Y-%m-%d")
    
    for item in arrivals:
        if not isinstance(item, dict) or "flight" not in item:
            continue
            
        flight = item.get("flight", {})
        if not flight:
            continue
        
        airport_info = flight.get("airport", {}) or {}
        origin = airport_info.get("origin", {}) or {}
        destination = airport_info.get("destination", {}) or {}
        
        origin_position = origin.get("position", {}) or {}
        origin_country = origin_position.get("country", {}) or {}
        origin_region = origin_position.get("region", {}) or {}
        
        dest_code = destination.get("code", {}) or {}
        dest_position = destination.get("position", {}) or {}
        dest_country = dest_position.get("country", {}) or {}
        
        identification = flight.get("identification", {}) or {}
        number = identification.get("number", {}) or {}
        airline = flight.get("airline", {}) or {}
        aircraft_data = flight.get("aircraft", {}) or {}
        model = aircraft_data.get("model", {}) or {}
        status = flight.get("status", {}) or {}
        time_info = flight.get("time", {}) or {}
        scheduled = time_info.get("scheduled", {}) or {}
        
        flight_record = {
            "flight_number": number.get("default", "N/A"),
            "airline": airline.get("name", "Unknown"),
            "from_airport": origin.get("name", "Unknown"),
            "from_country": origin_country.get("name", "Unknown"),
            "from_city": origin_region.get("city", "Unknown"),
            "to_airport": destination.get("name", airport_iata),
            "to_country": dest_country.get("name", "Unknown"),
            "aircraft": model.get("code", "N/A"),
            "status": status.get("text", "Unknown"),
            "departure_time": scheduled.get("departure"),
            "arrival_time": scheduled.get("arrival"),
            "date": target_date,
        }
        flights_data.append(flight_record)
    
    if not flights_data:
        return pd.DataFrame()
    
    df = pd.DataFrame(flights_data)
    
    # Convert timestamps
    if "departure_time" in df.columns:
        df["departure_time"] = pd.to_datetime(df["departure_time"], unit='s', errors="coerce")
    if "arrival_time" in df.columns:
        df["arrival_time"] = pd.to_datetime(df["arrival_time"], unit='s', errors="coerce")

    df = _enrich_flights(df)

    # Store in cache
    _cache[cache_key] = df.copy()
    _cache_timestamps[cache_key] = current_time

    return df

async def fetch_historical_data(airport_iata: str, days: int = 7) -> tuple[pd.DataFrame, bool]:
    """
    Fetch arrival data with automatic source fallback.

    Priority chain:
      1. OpenSky Network  (free, no key, up to 7 real days via ADS-B)
      2. FlightAPI.io     (uses FLIGHTAPI_KEY if set, stops on 403)
      3. ADP Scraper      (today's schedule from official CDG website)
      4. Demo data        (synthetic fallback — always works)

    Returns:
        (DataFrame, is_demo) — is_demo=True when synthetic data is used.
    """
    DATA_SOURCE_LOG.clear()

    # ──────────────────────────────────────────────────────────
    # Source 1: OpenSky Network (free, no API key needed)
    # ──────────────────────────────────────────────────────────
    try:
        from flights.opensky_client import fetch_arrivals_opensky
        opensky_df = await fetch_arrivals_opensky(airport_icao=airport_iata, days=days)
        if not opensky_df.empty:
            DATA_SOURCE_LOG.append("OpenSky Network")
            print(f"Info: Using OpenSky data ({len(opensky_df)} flights).")
            return opensky_df, False
        else:
            print("Info: OpenSky returned no data, trying FlightAPI.")
    except Exception as e:
        print(f"Info: OpenSky unavailable ({e}), falling back to FlightAPI.")

    # ──────────────────────────────────────────────────────────
    # Source 2: FlightAPI.io (keyed, rate-limited)
    # ──────────────────────────────────────────────────────────
    flightapi_frames: List[pd.DataFrame] = []
    consecutive_failures = 0

    for day_offset in range(days):
        try:
            df = await fetch_schedule_for_day(airport_iata, day_offset=day_offset)
            if not df.empty:
                flightapi_frames.append(df)
            consecutive_failures = 0
        except ValueError as e:
            err = str(e)
            if "403_RATE_LIMIT" in err or "FLIGHTAPI_KEY environment variable not set" in err:
                print(f"Info: FlightAPI stopped at day {day_offset} — {err[:80]}")
                break
            consecutive_failures += 1
            if consecutive_failures >= 3:
                print("Info: 3 consecutive FlightAPI failures, moving on.")
                break
        except Exception as e:
            consecutive_failures += 1
            if consecutive_failures >= 3:
                break

    if flightapi_frames:
        DATA_SOURCE_LOG.append("FlightAPI.io")
        combined = pd.concat(flightapi_frames, ignore_index=True)
        print(f"Info: Using FlightAPI data ({len(combined)} flights).")
        return combined, False

    # ──────────────────────────────────────────────────────────
    # Source 3: ADP Scraper (today only, CDG official site)
    # ──────────────────────────────────────────────────────────
    try:
        from flights.adp_scraper import fetch_arrivals_adp
        adp_df = await fetch_arrivals_adp()
        if not adp_df.empty:
            DATA_SOURCE_LOG.append("ADP Scraper (parisaeroport.fr)")
            print(f"Info: Using ADP scraper data ({len(adp_df)} flights, today only).")
            return adp_df, False
    except Exception as e:
        print(f"Info: ADP scraper failed ({e}), falling back to demo data.")

    # ──────────────────────────────────────────────────────────
    # Source 4: Demo data (synthetic fallback — always works)
    # ──────────────────────────────────────────────────────────
    DATA_SOURCE_LOG.append("Demo (synthetic)")
    print(f"Info: All sources exhausted — switching to DEMO mode for {airport_iata} ({days} days).")
    demo_df = generate_demo_flights(airport_iata, days=days)
    return demo_df, True