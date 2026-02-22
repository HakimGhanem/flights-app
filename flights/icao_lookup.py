"""
icao_lookup.py
Static lookup tables to enrich OpenSky data:
- ICAO_AIRLINE  : 3-letter ICAO airline code → airline name
- ICAO_AIRPORT  : 4-letter ICAO airport code → {name, city, country}
Covers the most common flights at CDG (Paris Charles de Gaulle).
"""

# ─────────────────────────────────────────────
# ICAO airline prefix → airline name
# (first 3 chars of callsign, e.g. "AFR1234" → "AFR" → "Air France")
# ─────────────────────────────────────────────
ICAO_AIRLINE: dict[str, str] = {
    # French
    "AFR": "Air France",
    "TVF": "Transavia France",
    "HOP": "Air France (HOP)",
    "AJO": "ASL Airlines France",
    "RXX": "Corsair",
    # European low-cost
    "EZY": "EasyJet",
    "VLG": "Vueling",
    "IBE": "Iberia",
    "BAW": "British Airways",
    "RYR": "Ryanair",
    "WZZ": "Wizz Air",
    "NOZ": "Norwegian",
    "TRA": "Transavia",
    "EJU": "EasyJet Europe",
    "NAX": "Norwegian",
    # European legacy
    "DLH": "Lufthansa",
    "SWR": "Swiss",
    "AUA": "Austrian",
    "BEL": "Brussels Airlines",
    "TAP": "TAP Air Portugal",
    "FIN": "Finnair",
    "SAS": "SAS",
    "LOT": "LOT Polish Airlines",
    "CSA": "Czech Airlines",
    "ROT": "TAROM",
    "ELY": "El Al",
    "AEE": "Aegean Airlines",
    "KLM": "KLM",
    "AFL": "Aeroflot",
    "AZA": "ITA Airways",
    "AZZ": "Alitalia",
    "IBS": "Iberia Express",
    "VIR": "Virgin Atlantic",
    "EIN": "Aer Lingus",
    # Middle East / Africa
    "UAE": "Emirates",
    "QTR": "Qatar Airways",
    "ETD": "Etihad Airways",
    "MEA": "Middle East Airlines",
    "RAM": "Royal Air Maroc",
    "DAH": "Air Algérie",
    "TAR": "Tunisair",
    "AHY": "Azerbaijan Airlines",
    "TKA": "Turk Hava Yollari",
    "THY": "Turkish Airlines",
    "ETH": "Ethiopian Airlines",
    "KQA": "Kenya Airways",
    "SVN": "Air Senegal",
    "HVN": "Vietnam Airlines",
    # North America
    "DAL": "Delta Air Lines",
    "UAL": "United Airlines",
    "AAL": "American Airlines",
    "ACA": "Air Canada",
    "WJA": "WestJet",
    "AMX": "Aeromexico",
    # Asia / Pacific
    "SIA": "Singapore Airlines",
    "CPA": "Cathay Pacific",
    "JAL": "Japan Airlines",
    "ANA": "ANA",
    "KAL": "Korean Air",
    "CES": "China Eastern",
    "CSN": "China Southern",
    "CCA": "Air China",
    "THA": "Thai Airways",
    "MAS": "Malaysia Airlines",
    # South America
    "TAM": "LATAM Airlines",
    "GLO": "Gol Airlines",
    "ARG": "Aerolíneas Argentinas",
    "AVA": "Avianca",
    "LAN": "LATAM",
}


def get_airline_name(callsign: str) -> str:
    """Extract airline name from ICAO callsign (first 3 letters)."""
    if not callsign or len(callsign) < 3:
        return "Unknown"
    prefix = callsign.strip()[:3].upper()
    return ICAO_AIRLINE.get(prefix, f"Unknown ({prefix})")


# ─────────────────────────────────────────────
# ICAO airport code → {name, city, country}
# Covers major origin airports for CDG flights
# ─────────────────────────────────────────────
ICAO_AIRPORT: dict[str, dict] = {
    # France
    "LFLL": {"name": "Lyon-Saint Exupéry",      "city": "Lyon",       "country": "France"},
    "LFMN": {"name": "Nice Côte d'Azur",         "city": "Nice",       "country": "France"},
    "LFBO": {"name": "Toulouse-Blagnac",          "city": "Toulouse",   "country": "France"},
    "LFBD": {"name": "Bordeaux-Mérignac",         "city": "Bordeaux",   "country": "France"},
    "LFRN": {"name": "Rennes-Saint-Jacques",      "city": "Rennes",     "country": "France"},
    "LFRS": {"name": "Nantes Atlantique",         "city": "Nantes",     "country": "France"},
    "LFML": {"name": "Marseille Provence",        "city": "Marseille",  "country": "France"},
    "LFSB": {"name": "Bâle-Mulhouse",             "city": "Mulhouse",   "country": "France"},
    "LFPG": {"name": "Paris CDG",                 "city": "Paris",      "country": "France"},
    "LFPO": {"name": "Paris Orly",                "city": "Paris",      "country": "France"},
    "LFTW": {"name": "Nîmes-Garons",              "city": "Nîmes",      "country": "France"},
    # UK
    "EGLL": {"name": "London Heathrow",           "city": "London",     "country": "United Kingdom"},
    "EGKK": {"name": "London Gatwick",            "city": "London",     "country": "United Kingdom"},
    "EGGW": {"name": "London Luton",              "city": "London",     "country": "United Kingdom"},
    "EGSS": {"name": "London Stansted",           "city": "London",     "country": "United Kingdom"},
    "EGCC": {"name": "Manchester",                "city": "Manchester", "country": "United Kingdom"},
    "EGBB": {"name": "Birmingham",                "city": "Birmingham", "country": "United Kingdom"},
    "EGPH": {"name": "Edinburgh",                 "city": "Edinburgh",  "country": "United Kingdom"},
    # Netherlands / Belgium
    "EHAM": {"name": "Amsterdam Schiphol",        "city": "Amsterdam",  "country": "Netherlands"},
    "EBBR": {"name": "Brussels",                  "city": "Brussels",   "country": "Belgium"},
    # Germany
    "EDDF": {"name": "Frankfurt",                 "city": "Frankfurt",  "country": "Germany"},
    "EDDM": {"name": "Munich",                    "city": "Munich",     "country": "Germany"},
    "EDDB": {"name": "Berlin Brandenburg",        "city": "Berlin",     "country": "Germany"},
    "EDDH": {"name": "Hamburg",                   "city": "Hamburg",    "country": "Germany"},
    "EDDS": {"name": "Stuttgart",                 "city": "Stuttgart",  "country": "Germany"},
    # Spain
    "LEMD": {"name": "Madrid Barajas",            "city": "Madrid",     "country": "Spain"},
    "LEBL": {"name": "Barcelona El Prat",         "city": "Barcelona",  "country": "Spain"},
    "LEZL": {"name": "Seville",                   "city": "Seville",    "country": "Spain"},
    "LEVC": {"name": "Valencia",                  "city": "Valencia",   "country": "Spain"},
    "LEMG": {"name": "Malaga",                    "city": "Malaga",     "country": "Spain"},
    # Italy
    "LIRF": {"name": "Rome Fiumicino",            "city": "Rome",       "country": "Italy"},
    "LIMC": {"name": "Milan Malpensa",            "city": "Milan",      "country": "Italy"},
    "LIME": {"name": "Milan Bergamo",             "city": "Milan",      "country": "Italy"},
    "LIPZ": {"name": "Venice",                    "city": "Venice",     "country": "Italy"},
    # Portugal
    "LPPT": {"name": "Lisbon",                    "city": "Lisbon",     "country": "Portugal"},
    "LPPR": {"name": "Porto",                     "city": "Porto",      "country": "Portugal"},
    # Switzerland / Austria
    "LSZH": {"name": "Zurich",                    "city": "Zurich",     "country": "Switzerland"},
    "LSGG": {"name": "Geneva",                    "city": "Geneva",     "country": "Switzerland"},
    "LOWW": {"name": "Vienna",                    "city": "Vienna",     "country": "Austria"},
    # Scandinavia
    "ESSA": {"name": "Stockholm Arlanda",         "city": "Stockholm",  "country": "Sweden"},
    "EKCH": {"name": "Copenhagen",                "city": "Copenhagen", "country": "Denmark"},
    "ENGM": {"name": "Oslo Gardermoen",           "city": "Oslo",       "country": "Norway"},
    "EFHK": {"name": "Helsinki",                  "city": "Helsinki",   "country": "Finland"},
    # Eastern Europe
    "EPWA": {"name": "Warsaw Chopin",             "city": "Warsaw",     "country": "Poland"},
    "EPKK": {"name": "Krakow",                    "city": "Krakow",     "country": "Poland"},
    "LKPR": {"name": "Prague",                    "city": "Prague",     "country": "Czech Republic"},
    "LHBP": {"name": "Budapest",                  "city": "Budapest",   "country": "Hungary"},
    "LROP": {"name": "Bucharest",                 "city": "Bucharest",  "country": "Romania"},
    "UKBB": {"name": "Kyiv Boryspil",             "city": "Kyiv",       "country": "Ukraine"},
    "UUEE": {"name": "Moscow Sheremetyevo",       "city": "Moscow",     "country": "Russia"},
    # Greece / Turkey
    "LGAV": {"name": "Athens",                    "city": "Athens",     "country": "Greece"},
    "LTFM": {"name": "Istanbul",                  "city": "Istanbul",   "country": "Turkey"},
    "LTAI": {"name": "Antalya",                   "city": "Antalya",    "country": "Turkey"},
    # Ireland
    "EIDW": {"name": "Dublin",                    "city": "Dublin",     "country": "Ireland"},
    # Morocco
    "GMMN": {"name": "Casablanca Mohammed V",     "city": "Casablanca", "country": "Morocco"},
    "GMME": {"name": "Rabat-Salé",                "city": "Rabat",      "country": "Morocco"},
    "GMMX": {"name": "Marrakech Menara",          "city": "Marrakech",  "country": "Morocco"},
    "GMAD": {"name": "Agadir Al Massira",         "city": "Agadir",     "country": "Morocco"},
    "GMTT": {"name": "Tangier Ibn Batouta",       "city": "Tangier",    "country": "Morocco"},
    # Algeria
    "DAAG": {"name": "Algiers Houari Boumediene", "city": "Algiers",    "country": "Algeria"},
    "DAOO": {"name": "Oran Ahmed Ben Bella",      "city": "Oran",       "country": "Algeria"},
    "DABB": {"name": "Annaba Rabah Bitat",        "city": "Annaba",     "country": "Algeria"},
    # Tunisia
    "DTTA": {"name": "Tunis-Carthage",            "city": "Tunis",      "country": "Tunisia"},
    "DTMB": {"name": "Monastir Habib Bourguiba",  "city": "Monastir",   "country": "Tunisia"},
    "DTTJ": {"name": "Djerba-Zarzis",             "city": "Djerba",     "country": "Tunisia"},
    # Sub-Saharan Africa
    "GOBD": {"name": "Dakar Blaise Diagne",       "city": "Dakar",      "country": "Senegal"},
    "DIAP": {"name": "Abidjan Felix Houphouet",   "city": "Abidjan",    "country": "Ivory Coast"},
    "HAAB": {"name": "Addis Ababa Bole",          "city": "Addis Ababa","country": "Ethiopia"},
    "HKJK": {"name": "Nairobi Jomo Kenyatta",     "city": "Nairobi",    "country": "Kenya"},
    "DNMM": {"name": "Lagos Murtala Muhammed",    "city": "Lagos",      "country": "Nigeria"},
    "DXXX": {"name": "Lomé-Tokoin",               "city": "Lomé",       "country": "Togo"},
    "FMMI": {"name": "Antananarivo",              "city": "Antananarivo","country": "Madagascar"},
    "FCBB": {"name": "Brazzaville Maya-Maya",     "city": "Brazzaville","country": "Congo"},
    "FZAA": {"name": "Kinshasa N'Djili",          "city": "Kinshasa",   "country": "DR Congo"},
    "DRRN": {"name": "Niamey Diori Hamani",       "city": "Niamey",     "country": "Niger"},
    "DFFD": {"name": "Ouagadougou",               "city": "Ouagadougou","country": "Burkina Faso"},
    "DBBB": {"name": "Cotonou",                   "city": "Cotonou",    "country": "Benin"},
    "GUCY": {"name": "Conakry",                   "city": "Conakry",    "country": "Guinea"},
    "GABS": {"name": "Bamako Senou",              "city": "Bamako",     "country": "Mali"},
    # Middle East
    "OMDB": {"name": "Dubai International",       "city": "Dubai",      "country": "United Arab Emirates"},
    "OTHH": {"name": "Doha Hamad",                "city": "Doha",       "country": "Qatar"},
    "OBBI": {"name": "Bahrain International",     "city": "Manama",     "country": "Bahrain"},
    "OJAM": {"name": "Amman Queen Alia",          "city": "Amman",      "country": "Jordan"},
    "OLBA": {"name": "Beirut Rafic Hariri",       "city": "Beirut",     "country": "Lebanon"},
    "OERK": {"name": "Riyadh King Khalid",        "city": "Riyadh",     "country": "Saudi Arabia"},
    "OMAA": {"name": "Abu Dhabi",                 "city": "Abu Dhabi",  "country": "United Arab Emirates"},
    "OKBK": {"name": "Kuwait",                    "city": "Kuwait City","country": "Kuwait"},
    # USA / Canada
    "KJFK": {"name": "New York JFK",              "city": "New York",   "country": "United States"},
    "KEWR": {"name": "Newark Liberty",            "city": "New York",   "country": "United States"},
    "KORD": {"name": "Chicago O'Hare",            "city": "Chicago",    "country": "United States"},
    "KBOS": {"name": "Boston Logan",              "city": "Boston",     "country": "United States"},
    "KATL": {"name": "Atlanta Hartsfield",        "city": "Atlanta",    "country": "United States"},
    "KLAX": {"name": "Los Angeles",               "city": "Los Angeles","country": "United States"},
    "KSFO": {"name": "San Francisco",             "city": "San Francisco","country": "United States"},
    "KDFW": {"name": "Dallas Fort Worth",         "city": "Dallas",     "country": "United States"},
    "KIAD": {"name": "Washington Dulles",         "city": "Washington", "country": "United States"},
    "KMIA": {"name": "Miami",                     "city": "Miami",      "country": "United States"},
    "CYUL": {"name": "Montreal Trudeau",          "city": "Montreal",   "country": "Canada"},
    "CYYZ": {"name": "Toronto Pearson",           "city": "Toronto",    "country": "Canada"},
    "CYVR": {"name": "Vancouver",                 "city": "Vancouver",  "country": "Canada"},
    # South America
    "SBGR": {"name": "São Paulo Guarulhos",       "city": "São Paulo",  "country": "Brazil"},
    "SAEZ": {"name": "Buenos Aires Ezeiza",       "city": "Buenos Aires","country": "Argentina"},
    "MMMX": {"name": "Mexico City",               "city": "Mexico City","country": "Mexico"},
    "SKBO": {"name": "Bogotá El Dorado",          "city": "Bogotá",     "country": "Colombia"},
    # Asia
    "RJTT": {"name": "Tokyo Haneda",              "city": "Tokyo",      "country": "Japan"},
    "RJAA": {"name": "Tokyo Narita",              "city": "Tokyo",      "country": "Japan"},
    "VHHH": {"name": "Hong Kong",                 "city": "Hong Kong",  "country": "Hong Kong"},
    "WSSS": {"name": "Singapore Changi",          "city": "Singapore",  "country": "Singapore"},
    "VABB": {"name": "Mumbai Chhatrapati Shivaji","city": "Mumbai",     "country": "India"},
    "VIDP": {"name": "Delhi Indira Gandhi",       "city": "Delhi",      "country": "India"},
    "ZBAA": {"name": "Beijing Capital",           "city": "Beijing",    "country": "China"},
    "ZSSS": {"name": "Shanghai Hongqiao",         "city": "Shanghai",   "country": "China"},
    "ZSPD": {"name": "Shanghai Pudong",           "city": "Shanghai",   "country": "China"},
    "RKSI": {"name": "Seoul Incheon",             "city": "Seoul",      "country": "South Korea"},
    "VTBS": {"name": "Bangkok Suvarnabhumi",      "city": "Bangkok",    "country": "Thailand"},
    "VVTS": {"name": "Ho Chi Minh City",          "city": "Ho Chi Minh","country": "Vietnam"},
    "WMKK": {"name": "Kuala Lumpur",              "city": "Kuala Lumpur","country": "Malaysia"},
    # Oceania
    "YSSY": {"name": "Sydney Kingsford Smith",    "city": "Sydney",     "country": "Australia"},
    "YMML": {"name": "Melbourne",                 "city": "Melbourne",  "country": "Australia"},
}


def get_airport_info(icao_code: str) -> dict:
    """Returns {name, city, country} for an ICAO airport code."""
    if not icao_code:
        return {"name": "Unknown", "city": "Unknown", "country": "Unknown"}
    return ICAO_AIRPORT.get(icao_code.upper(), {
        "name": icao_code,
        "city": "Unknown",
        "country": "Unknown",
    })

