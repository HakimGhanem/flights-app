"""
cdg_data.py
Reference tables for CDG airport:
- Terminal mapping by airline
- Aircraft passenger capacity
- Schengen zone (impacts customs delay → exit time)
"""

# ─────────────────────────────────────────────
# CDG Terminal mapping by airline
# T1  : Star Alliance (non-AF) + others
# T2A : Air France European Schengen
# T2B : Air France + others European
# T2C : Air France medium haul + partners
# T2D : EasyJet, Vueling, low cost
# T2E : Air France long haul + SkyTeam long haul
# T2F : Air France domestic + SkyTeam
# T2G : Regional / small carriers
# T3  : Low cost (Transavia, Ryanair, Wizz Air…)
# ─────────────────────────────────────────────
AIRLINE_TERMINAL_CDG: dict[str, str] = {
    # T1 — Star Alliance & independents
    "Lufthansa":            "T1",
    "Swiss":                "T1",
    "Austrian":             "T1",
    "Brussels Airlines":    "T1",
    "LOT Polish Airlines":  "T1",
    "SAS":                  "T1",
    "TAP Air Portugal":     "T1",
    "Turkish Airlines":     "T1",
    "United Airlines":      "T1",
    "Air Canada":           "T1",
    "Singapore Airlines":   "T1",
    "Thai Airways":         "T1",
    "ANA":                  "T1",
    "Egyptair":             "T1",
    "Ethiopian Airlines":   "T1",
    "South African Airways":"T1",
    "Avianca":              "T1",
    "Copa Airlines":        "T1",
    # T2D — Low cost (Schengen mostly)
    "EasyJet":              "T2D",
    "Vueling":              "T2D",
    # T2E — Air France long haul + SkyTeam
    "Air France":           "T2E",
    "Delta Air Lines":      "T2E",
    "KLM":                  "T2E",
    "Alitalia":             "T2E",
    "ITA Airways":          "T2E",
    "Korean Air":           "T2E",
    "China Southern":       "T2E",
    "Vietnam Airlines":     "T2E",
    "Aeromexico":           "T2E",
    "Air Europa":           "T2E",
    "China Eastern":        "T2E",
    "Middle East Airlines": "T2E",
    "Kenya Airways":        "T2E",
    "TAROM":                "T2E",
    "Czech Airlines":       "T2E",
    # T3 — Ultra low cost
    "Transavia":            "T3",
    "Transavia France":     "T3",
    "Ryanair":              "T3",
    "Wizz Air":             "T3",
    "Lauda":                "T3",
    # T1 — Others (Middle East, Asia)
    "Emirates":             "T1",
    "Qatar Airways":        "T1",
    "Etihad Airways":       "T1",
    "Air Arabia":           "T1",
    "flydubai":             "T1",
    "Cathay Pacific":       "T1",
    "Japan Airlines":       "T1",
    "American Airlines":    "T1",
    "British Airways":      "T1",
    "Iberia":               "T1",
    "Finnair":              "T1",
    "Aer Lingus":           "T1",
}

DEFAULT_TERMINAL = "T2"  # fallback when airline unknown

def get_terminal(airline_name: str) -> str:
    """Returns the CDG terminal for a given airline name."""
    if not airline_name or airline_name == "Unknown":
        return DEFAULT_TERMINAL
    # Exact match first
    if airline_name in AIRLINE_TERMINAL_CDG:
        return AIRLINE_TERMINAL_CDG[airline_name]
    # Partial match (e.g. "Air France (operated by HOP)")
    for key, terminal in AIRLINE_TERMINAL_CDG.items():
        if key.lower() in airline_name.lower():
            return terminal
    return DEFAULT_TERMINAL


# ─────────────────────────────────────────────
# Aircraft passenger capacity (typical config)
# Key: ICAO aircraft type code (as returned by FlightAPI)
# ─────────────────────────────────────────────
AIRCRAFT_CAPACITY: dict[str, int] = {
    # Wide body — long haul
    "A388": 555,   # Airbus A380-800
    "A359": 324,   # Airbus A350-900
    "A35K": 369,   # Airbus A350-1000
    "B77W": 396,   # Boeing 777-300ER
    "B772": 305,   # Boeing 777-200
    "B77L": 317,   # Boeing 777-200LR
    "B788": 242,   # Boeing 787-8 Dreamliner
    "B789": 296,   # Boeing 787-9 Dreamliner
    "B78X": 330,   # Boeing 787-10
    "A333": 277,   # Airbus A330-300
    "A332": 253,   # Airbus A330-200
    "B763": 218,   # Boeing 767-300ER
    "B764": 245,   # Boeing 767-400
    "B744": 416,   # Boeing 747-400
    "B748": 467,   # Boeing 747-8
    # Narrow body — medium/short haul
    "A321": 220,   # Airbus A321
    "A21N": 244,   # Airbus A321neo
    "A320": 180,   # Airbus A320
    "A20N": 194,   # Airbus A320neo
    "A319": 142,   # Airbus A319
    "A318": 107,   # Airbus A318
    "B738": 189,   # Boeing 737-800
    "B38M": 178,   # Boeing 737 MAX 8
    "B737": 149,   # Boeing 737-700
    "B736": 132,   # Boeing 737-600
    # Regional
    "E190": 100,   # Embraer E190
    "E195": 118,   # Embraer E195
    "E170": 76,    # Embraer E170
    "E75L": 76,    # Embraer E175
    "CRJ9": 90,    # CRJ-900
    "CRJ7": 70,    # CRJ-700
    "AT76": 70,    # ATR 72-600
    "AT75": 70,    # ATR 72-500
    "DH8D": 78,    # Dash 8 Q400
}

DEFAULT_CAPACITY = 180  # fallback average

def get_capacity(aircraft_code: str) -> int:
    """Returns estimated passenger capacity for an aircraft type code."""
    if not aircraft_code or aircraft_code in ("N/A", "Unknown"):
        return DEFAULT_CAPACITY
    return AIRCRAFT_CAPACITY.get(aircraft_code.upper(), DEFAULT_CAPACITY)


# ─────────────────────────────────────────────
# Schengen zone — no passport control → faster exit
# ─────────────────────────────────────────────
SCHENGEN_COUNTRIES = {
    "Austria", "Belgium", "Croatia", "Czech Republic", "Denmark",
    "Estonia", "Finland", "France", "Germany", "Greece", "Hungary",
    "Iceland", "Italy", "Latvia", "Liechtenstein", "Lithuania",
    "Luxembourg", "Malta", "Netherlands", "Norway", "Poland",
    "Portugal", "Slovakia", "Slovenia", "Spain", "Sweden",
    "Switzerland",
}

# Long-haul origin countries (flight > ~6h) — longer baggage/customs
LONG_HAUL_COUNTRIES = {
    "United States", "Canada", "Mexico", "Brazil", "Argentina", "Colombia",
    "Chile", "Peru", "Japan", "China", "South Korea", "India", "Thailand",
    "Vietnam", "Singapore", "Malaysia", "Indonesia", "Philippines",
    "Australia", "New Zealand", "South Africa", "Nigeria", "Kenya",
    "Ethiopia", "Ghana", "Senegal", "Ivory Coast",
}

def get_exit_delay_minutes(from_country: str) -> int:
    """
    Estimated minutes between plane landing and passenger exiting the terminal.
    - Schengen:      ~20 min  (no passport control, fast baggage)
    - Non-Schengen:  ~40 min  (passport control + baggage)
    - Long haul:     ~65 min  (long passport queues + heavy baggage)
    """
    if from_country in SCHENGEN_COUNTRIES:
        return 20
    elif from_country in LONG_HAUL_COUNTRIES:
        return 65
    else:
        return 40  # medium haul, non-Schengen (North Africa, Middle East, etc.)

