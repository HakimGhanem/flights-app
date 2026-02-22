"""
demo_data.py
Generates realistic synthetic CDG flight data for demo/fallback mode.
Based on real CDG traffic patterns (avg ~700 arrivals/day, ~220,000/year).
Activated automatically when the FlightAPI rate limit is reached.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from flights.cdg_data import get_terminal, get_capacity, get_exit_delay_minutes

# ── Realistic airline distribution at CDG (based on actual 2024 traffic) ──
AIRLINE_WEIGHTS = {
    "Air France":           0.28,
    "Transavia France":     0.07,
    "EasyJet":              0.06,
    "Lufthansa":            0.05,
    "British Airways":      0.04,
    "KLM":                  0.04,
    "Vueling":              0.03,
    "Delta Air Lines":      0.03,
    "Turkish Airlines":     0.03,
    "Emirates":             0.02,
    "Iberia":               0.02,
    "Swiss":                0.02,
    "Brussels Airlines":    0.02,
    "TAP Air Portugal":     0.02,
    "Qatar Airways":        0.02,
    "Ethiopian Airlines":   0.01,
    "Middle East Airlines": 0.01,
    "Finnair":              0.01,
    "SAS":                  0.01,
    "United Airlines":      0.01,
    "Air Canada":           0.01,
    "Singapore Airlines":   0.01,
    "Korean Air":           0.01,
    "China Southern":       0.01,
    "Aeromexico":           0.01,
    "LOT Polish Airlines":  0.01,
    "Austrian":             0.01,
    "Aer Lingus":           0.01,
    "Other":                0.04,
}

# ── Typical aircraft per airline ──
AIRLINE_AIRCRAFT = {
    "Air France":           ["A320", "A321", "A20N", "A359", "B77W", "A333"],
    "Transavia France":     ["B738", "B38M"],
    "EasyJet":              ["A320", "A319", "A20N"],
    "Lufthansa":            ["A320", "A321", "A333", "A359"],
    "British Airways":      ["A320", "A321", "B788", "B789"],
    "KLM":                  ["E190", "B738", "B789", "B77W"],
    "Vueling":              ["A320", "A319", "A321"],
    "Delta Air Lines":      ["A333", "B764", "B763"],
    "Turkish Airlines":     ["A321", "B738", "A333", "B77W"],
    "Emirates":             ["A388", "B77W"],
    "Iberia":               ["A320", "A321", "A332"],
    "Swiss":                ["A320", "A321", "A333"],
    "Brussels Airlines":    ["A319", "A320"],
    "TAP Air Portugal":     ["A320", "A321", "A332"],
    "Qatar Airways":        ["A359", "B77W"],
    "Ethiopian Airlines":   ["B789", "B788"],
    "Middle East Airlines": ["A321", "A320"],
    "Finnair":              ["A320", "A321", "A359"],
    "SAS":                  ["A320", "A321", "A333"],
    "United Airlines":      ["B763", "B789"],
    "Air Canada":           ["B789", "B763"],
    "Singapore Airlines":   ["A359", "A388"],
    "Korean Air":           ["B77W", "A333"],
    "China Southern":       ["A333", "B77W"],
    "Aeromexico":           ["B789"],
    "LOT Polish Airlines":  ["E190", "B738", "B789"],
    "Austrian":             ["A320", "A321"],
    "Aer Lingus":           ["A320", "A321"],
    "Other":                ["A320", "B738"],
}

# ── Origin countries & cities per airline ──
AIRLINE_ORIGINS = {
    "Air France":           [("France", "Lyon"), ("France", "Marseille"), ("France", "Nice"),
                             ("France", "Toulouse"), ("France", "Bordeaux"), ("Morocco", "Casablanca"),
                             ("Senegal", "Dakar"), ("United States", "New York"), ("Japan", "Tokyo")],
    "Transavia France":     [("Morocco", "Marrakech"), ("Morocco", "Casablanca"), ("Tunisia", "Tunis"),
                             ("Portugal", "Lisbon"), ("Spain", "Barcelona"), ("Greece", "Athens")],
    "EasyJet":              [("United Kingdom", "London"), ("Netherlands", "Amsterdam"),
                             ("Spain", "Madrid"), ("Italy", "Milan"), ("Germany", "Berlin")],
    "Lufthansa":            [("Germany", "Frankfurt"), ("Germany", "Munich"), ("Germany", "Hamburg")],
    "British Airways":      [("United Kingdom", "London"), ("United Kingdom", "Manchester")],
    "KLM":                  [("Netherlands", "Amsterdam")],
    "Vueling":              [("Spain", "Barcelona"), ("Spain", "Madrid"), ("Spain", "Seville")],
    "Delta Air Lines":      [("United States", "New York"), ("United States", "Atlanta"),
                             ("United States", "Boston")],
    "Turkish Airlines":     [("Turkey", "Istanbul")],
    "Emirates":             [("United Arab Emirates", "Dubai")],
    "Iberia":               [("Spain", "Madrid"), ("Spain", "Barcelona")],
    "Swiss":                [("Switzerland", "Zurich"), ("Switzerland", "Geneva")],
    "Brussels Airlines":    [("Belgium", "Brussels")],
    "TAP Air Portugal":     [("Portugal", "Lisbon"), ("Portugal", "Porto")],
    "Qatar Airways":        [("Qatar", "Doha")],
    "Ethiopian Airlines":   [("Ethiopia", "Addis Ababa")],
    "Middle East Airlines": [("Lebanon", "Beirut")],
    "Finnair":              [("Finland", "Helsinki")],
    "SAS":                  [("Sweden", "Stockholm"), ("Denmark", "Copenhagen"), ("Norway", "Oslo")],
    "United Airlines":      [("United States", "Chicago"), ("United States", "Washington")],
    "Air Canada":           [("Canada", "Montreal"), ("Canada", "Toronto")],
    "Singapore Airlines":   [("Singapore", "Singapore")],
    "Korean Air":           [("South Korea", "Seoul")],
    "China Southern":       [("China", "Guangzhou")],
    "Aeromexico":           [("Mexico", "Mexico City")],
    "LOT Polish Airlines":  [("Poland", "Warsaw"), ("Poland", "Krakow")],
    "Austrian":             [("Austria", "Vienna")],
    "Aer Lingus":           [("Ireland", "Dublin")],
    "Other":                [("Morocco", "Rabat"), ("Algeria", "Algiers"), ("Tunisia", "Djerba")],
}

# ── Hourly arrival distribution at CDG (0–23h) based on real patterns ──
# Peak: 07h-09h (morning wave) and 11h-14h (midday), quieter at night
HOURLY_WEIGHTS = [
    0.005, 0.003, 0.002, 0.002, 0.005, 0.010,  # 00-05
    0.025, 0.055, 0.075, 0.060, 0.055, 0.065,  # 06-11
    0.075, 0.070, 0.060, 0.055, 0.050, 0.050,  # 12-17
    0.055, 0.060, 0.055, 0.045, 0.025, 0.013,  # 18-23
]

FLIGHTS_PER_DAY = 680  # realistic CDG daily arrivals


def generate_demo_flights(airport_iata: str, days: int = 7) -> pd.DataFrame:
    """
    Generate realistic synthetic flight arrivals for CDG over `days` days.
    Used as fallback when FlightAPI is rate-limited or unavailable.
    """
    rng = np.random.default_rng(seed=42)  # reproducible
    airlines = list(AIRLINE_WEIGHTS.keys())
    weights = np.array(list(AIRLINE_WEIGHTS.values()), dtype=float)
    weights /= weights.sum()  # normalise → always sums to exactly 1.0

    hourly_weights = np.array(HOURLY_WEIGHTS, dtype=float)
    hourly_weights /= hourly_weights.sum()  # normalise → always sums to exactly 1.0

    records = []
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    for day_offset in range(days):
        date = today + timedelta(days=day_offset)

        # Slightly vary flights per day (weekends busier)
        weekday = date.weekday()
        day_factor = 1.10 if weekday in (4, 5, 6) else (0.90 if weekday == 0 else 1.0)
        n_flights = int(FLIGHTS_PER_DAY * day_factor)

        # Pick airlines
        chosen_airlines = rng.choice(airlines, size=n_flights, p=weights)

        # Pick hours
        hours = rng.choice(range(24), size=n_flights, p=hourly_weights)
        minutes = rng.integers(0, 60, size=n_flights)

        for i in range(n_flights):
            airline = chosen_airlines[i]
            hour = int(hours[i])
            minute = int(minutes[i])

            arrival_dt = date + timedelta(hours=hour, minutes=minute)

            aircraft_options = AIRLINE_AIRCRAFT.get(airline, ["A320"])
            aircraft = str(rng.choice(aircraft_options))

            origin_options = AIRLINE_ORIGINS.get(airline, [("France", "Paris")])
            origin = origin_options[int(rng.integers(0, len(origin_options)))]
            from_country, from_city = origin

            # Fake flight number
            prefix = airline[:2].upper().replace(" ", "X")
            flight_num = f"{prefix}{rng.integers(100, 9999)}"

            # Departure ~2-10h before arrival
            flight_duration_h = rng.uniform(1.5, 10.0)
            departure_dt = arrival_dt - timedelta(hours=float(flight_duration_h))

            status_options = ["Landed", "Scheduled", "On time", "Delayed"]
            status_weights = [0.6, 0.2, 0.15, 0.05]
            status = str(rng.choice(status_options, p=status_weights))

            records.append({
                "flight_number": flight_num,
                "airline":       airline,
                "from_airport":  f"{from_city} Airport",
                "from_country":  from_country,
                "from_city":     from_city,
                "to_airport":    airport_iata,
                "to_country":    "France",
                "aircraft":      aircraft,
                "status":        status,
                "departure_time": departure_dt,
                "arrival_time":  arrival_dt,
                "date":          date.strftime("%Y-%m-%d"),
            })

    df = pd.DataFrame(records)

    # Enrich with terminal, capacity, exit_time
    df["terminal"]       = df["airline"].apply(get_terminal)
    df["capacity"]       = df["aircraft"].apply(get_capacity)
    df["exit_delay_min"] = df["from_country"].apply(get_exit_delay_minutes)
    df["exit_time"]      = df["arrival_time"] + pd.to_timedelta(df["exit_delay_min"], unit="m")

    return df

