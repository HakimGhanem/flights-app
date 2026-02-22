from __future__ import annotations
import pandas as pd
from typing import Optional, Union

class FlightsExplorer:
    def __init__(self, source: Union[str, pd.DataFrame]):
        if isinstance(source, str):
            self.df = pd.read_csv(source)
        elif isinstance(source, pd.DataFrame):
            self.df = source.copy()
        else:
            raise ValueError("source must be a CSV path or a pandas DataFrame")

        self._normalize_types()

    def _normalize_types(self):
        for col in ["departure_time", "arrival_time"]:
            if col in self.df.columns:
                self.df[col] = pd.to_datetime(self.df[col], errors="coerce")

    def summarize_for_llm(self) -> str:
        if self.df.empty:
            return "No flight data available for this airport."
        
        total_flights = len(self.df)
        
        summary = f"Flight Data Summary:\n- Total flights: {total_flights}\n"
        
        # Топ стран
        if "from_country" in self.df.columns:
            top_countries = self.df["from_country"].value_counts().head(5)
            if not top_countries.empty:
                summary += "\nTop countries by flights:\n"
                for country, count in top_countries.items():
                    summary += f"- {country}: {count} flights\n"
        
        # Топ авиакомпаний
        if "airline" in self.df.columns:
            top_airlines = self.df["airline"].value_counts().head(5)
            if not top_airlines.empty:
                summary += "\nTop airlines:\n"
                for airline, count in top_airlines.items():
                    summary += f"- {airline}: {count} flights\n"
        
        return summary.strip()
    
    def top_country(self, airport: Optional[str] = None) -> Optional[tuple[str, int]]:
        """
        Returns the country with the most flights for the given airport.
        Returns (country_name, count) or None if no data.
        """
        if self.df.empty or "from_country" not in self.df.columns:
            return None
        
        df_filtered = self.df
        if airport and "to_airport" in self.df.columns:
            df_filtered = self.df[self.df["to_airport"].str.contains(airport, case=False, na=False)]
        
        if df_filtered.empty:
            return None
        
        top = df_filtered["from_country"].value_counts().head(1)
        if top.empty:
            return None
        
        country = top.index[0]
        count = int(top.iloc[0])
        return (country, count)
    
    def num_countries(self, airport: Optional[str] = None) -> int:
        """
        Returns the number of unique countries for the given airport.
        """
        if self.df.empty or "from_country" not in self.df.columns:
            return 0
        
        df_filtered = self.df
        if airport and "to_airport" in self.df.columns:
            df_filtered = self.df[self.df["to_airport"].str.contains(airport, case=False, na=False)]
        
        if df_filtered.empty:
            return 0
        
        return df_filtered["from_country"].nunique()
    
    def top_n_countries(self, airport: Optional[str] = None, n: int = 3) -> pd.Series:
        """
        Returns the top N countries by flight count for the given airport.
        """
        if self.df.empty or "from_country" not in self.df.columns:
            return pd.Series(dtype=int)
        
        df_filtered = self.df
        if airport and "to_airport" in self.df.columns:
            df_filtered = self.df[self.df["to_airport"].str.contains(airport, case=False, na=False)]
        
        if df_filtered.empty:
            return pd.Series(dtype=int)
        
        return df_filtered["from_country"].value_counts().head(n)