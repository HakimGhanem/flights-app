"""
app.py
Streamlit interface for FastAPI backend.
"""
import os
import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
from flights.heatmap_viz import (
    create_flight_distribution_heatmap,
    create_country_distribution_heatmap,
    create_airline_distribution_heatmap,
    create_dispatch_heatmap,
    create_terminal_volume_bar,
    create_delay_by_terminal_bar,
    create_delay_rate_heatmap,
)

# Backend URL (from .env or default local)
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Flights by Country", page_icon="✈️", layout="wide")
st.title("Flights by Country ✈️")

# Create tabs
tab1, tab2, tab3 = st.tabs(["📊 Q&A", "🔥 Heatmap Analysis", "🚗 Uber Dispatch"])

with tab1:
    st.header("Ask Questions About Flights")
    
    # Airport selection
    airports = ["DXB", "LHR", "CDG", "SIN", "HKG", "AMS"]
    airport = st.selectbox("Select destination airport:", airports)
    
    # Q&A section
    st.subheader("Ask a question about flights")
    question = st.text_input("For example: 'Which country has the most flights?'")
    
    if question:
        payload = {
            "airport_code": airport,
            "question": question
        }
        try:
            response = requests.post(f"{BACKEND_URL}/query", json=payload, timeout=10)
            if response.status_code == 200:
                answer = response.json().get("answer", "No response from backend")
            else:
                answer = f"Error from backend: {response.status_code} {response.text}"
        except Exception as e:
            answer = f"Failed to connect to backend: {e}"
        
        st.info(answer)

with tab2:
    st.header("🔥 Flight Distribution Heatmap Analysis")
    st.markdown("**Study flight distribution patterns for CDG airport**")
    
    # Focus on CDG airport (as requested)
    airport_code = "CDG"
    
    # Period selection
    period = st.radio(
        "Select time period:",
        ["week", "month"],
        horizontal=True,
        help="Week: Last 7 days | Month: Last 30 days"
    )
    
    # Fetch button
    if st.button("📈 Generate Heatmap", type="primary"):
        with st.spinner(f"Fetching flight data for {airport_code} ({period})..."):
            try:
                payload = {
                    "airport_code": airport_code,
                    "period": period
                }
                response = requests.post(f"{BACKEND_URL}/heatmap/data", json=payload, timeout=60)
                
                if response.status_code == 200:
                    data = response.json()
                    flights_list = data.get("flights", [])
                    total_flights = data.get("total_flights", 0)
                    is_demo = data.get("is_demo", False)
                    data_source = data.get("data_source", "Unknown")

                    if total_flights == 0:
                        st.warning(f"No flight data available for {airport_code} for the selected {period}.")
                    else:
                        if is_demo:
                            st.warning("⚠️ **Demo mode** — All live sources unavailable. Showing realistic synthetic CDG data.")
                        else:
                            st.info(f"🛰️ **Data source: {data_source}**")
                        st.success(f"✅ Loaded {total_flights} flights for {airport_code}")
                        
                        # Convert to DataFrame
                        df = pd.DataFrame(flights_list)
                        
                        # Convert date columns back to datetime
                        for col in ["departure_time", "arrival_time"]:
                            if col in df.columns:
                                df[col] = pd.to_datetime(df[col], errors='coerce')
                        if "date" in df.columns:
                            df["date"] = pd.to_datetime(df["date"], errors='coerce')
                        
                        # Display statistics
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Flights", total_flights)
                        with col2:
                            unique_countries = df["from_country"].nunique() if "from_country" in df.columns else 0
                            st.metric("Countries", unique_countries)
                        with col3:
                            unique_airlines = df["airline"].nunique() if "airline" in df.columns else 0
                            st.metric("Airlines", unique_airlines)
                        with col4:
                            date_range = data.get("date_range", {})
                            if date_range.get("start") and date_range.get("end"):
                                st.metric("Date Range", f"{date_range['start']} to {date_range['end']}")
                        
                        st.divider()
                        
                        # Create heatmaps
                        st.subheader("📊 Flight Distribution by Day & Hour")
                        fig1 = create_flight_distribution_heatmap(df, airport_code, period)
                        st.pyplot(fig1)
                        plt.close(fig1)
                        
                        st.divider()
                        
                        st.subheader("🌍 Flight Distribution by Country & Day")
                        fig2 = create_country_distribution_heatmap(df, airport_code, period)
                        st.pyplot(fig2)
                        plt.close(fig2)
                        
                        st.divider()
                        
                        st.subheader("✈️ Flight Distribution by Airline & Day")
                        fig3 = create_airline_distribution_heatmap(df, airport_code, period)
                        st.pyplot(fig3)
                        plt.close(fig3)

                        st.divider()

                        st.subheader("🔴 Delayed Flights by Terminal")
                        st.caption("Green = On time / Landed · Grey = Scheduled · Red = Delayed (count + % shown above each bar)")
                        fig4 = create_delay_by_terminal_bar(df, airport_code, period)
                        st.pyplot(fig4)
                        plt.close(fig4)

                        st.divider()

                        st.subheader("⏱️ Delay Rate Heatmap (Terminal × Day of Week)")
                        st.caption("Cell value = % of delayed flights. Red = high delay rate, Green = punctual.")
                        fig5 = create_delay_rate_heatmap(df, airport_code, period)
                        st.pyplot(fig5)
                        plt.close(fig5)

                        # Optional: Show raw data
                        with st.expander("📋 View Raw Data"):
                            st.dataframe(df, use_container_width=True)
                            
                else:
                    st.error(f"Error from backend: {response.status_code} {response.text}")
                    
            except requests.exceptions.RequestException as e:
                st.error(f"Failed to connect to backend: {e}")
                st.info("Make sure the backend is running on http://localhost:8000")
            except Exception as e:
                st.error(f"An error occurred: {e}")
    
    else:
        st.info("👆 Click the button above to generate heatmaps for CDG airport")
        st.markdown("""
        ### What you'll see:
        - **Flight Distribution by Day & Hour**: Shows when flights arrive throughout the week
        - **Flight Distribution by Country & Day**: Shows which countries have the most flights on each day
        - **Flight Distribution by Airline & Day**: Shows airline activity patterns throughout the week
        """)

with tab3:
    st.header("🚗 Uber Dispatch Intelligence — CDG Airport")
    st.markdown("""
    **Know where and when to send your drivers.**
    Each terminal has different peak hours, passenger volumes and customs delays.
    """)

    airport_code_dispatch = "CDG"

    period_dispatch = st.radio(
        "Select time period:",
        ["week", "month"],
        horizontal=True,
        key="dispatch_period",
        help="Week: Last 7 days | Month: Last 30 days"
    )

    if st.button("🚗 Generate Dispatch Analysis", type="primary", key="dispatch_btn"):
        with st.spinner(f"Fetching flight & dispatch data for {airport_code_dispatch}..."):
            try:
                payload = {"airport_code": airport_code_dispatch, "period": period_dispatch}
                response = requests.post(f"{BACKEND_URL}/heatmap/data", json=payload, timeout=60)

                if response.status_code == 200:
                    data = response.json()
                    flights_list = data.get("flights", [])
                    total_flights = data.get("total_flights", 0)

                    is_demo = data.get("is_demo", False)
                    data_source = data.get("data_source", "Unknown")

                    if total_flights == 0:
                        st.warning(f"No flight data available for {airport_code_dispatch}.")
                    else:
                        if is_demo:
                            st.warning("⚠️ **Demo mode** — All live sources unavailable. Showing realistic synthetic CDG data.")
                        else:
                            st.info(f"🛰️ **Data source: {data_source}**")
                        df = pd.DataFrame(flights_list)

                        # Convert datetime columns
                        for col in ["departure_time", "arrival_time", "exit_time"]:
                            if col in df.columns:
                                df[col] = pd.to_datetime(df[col], errors='coerce')
                        if "date" in df.columns:
                            df["date"] = pd.to_datetime(df["date"], errors='coerce')

                        # ── KPI cards ──────────────────────────────────
                        st.success(f"✅ {total_flights} flights loaded")
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("✈️ Total Flights", total_flights)
                        with col2:
                            total_pax = int(df["capacity"].sum()) if "capacity" in df.columns else 0
                            st.metric("👥 Est. Passengers", f"{total_pax:,}")
                        with col3:
                            n_terminals = df["terminal"].nunique() if "terminal" in df.columns else 0
                            st.metric("🏢 Terminals active", n_terminals)
                        with col4:
                            avg_delay = int(df["exit_delay_min"].mean()) if "exit_delay_min" in df.columns else 0
                            st.metric("⏱️ Avg exit delay", f"{avg_delay} min")

                        st.divider()

                        # ── Terminal volume bar ────────────────────────
                        st.subheader("🏢 Passenger Volume by Terminal")
                        fig_bar = create_terminal_volume_bar(df, airport_code_dispatch, period_dispatch)
                        st.pyplot(fig_bar)
                        plt.close(fig_bar)

                        st.divider()

                        # ── Dispatch heatmap ───────────────────────────
                        st.subheader("🕐 When & Where Passengers Exit (by terminal & hour)")
                        st.caption("Each cell = estimated passengers exiting that terminal during that hour. "
                                   "🔴 = high demand → send more drivers. 🟢 = low demand.")
                        fig_dispatch = create_dispatch_heatmap(df, airport_code_dispatch, period_dispatch)
                        st.pyplot(fig_dispatch)
                        plt.close(fig_dispatch)

                        st.divider()

                        # ── Exit delay info ────────────────────────────
                        with st.expander("ℹ️ How exit times are calculated"):
                            st.markdown("""
| Flight type | Customs delay | Reason |
|---|---|---|
| 🇪🇺 Schengen (EU/CH/NO/IS) | **+20 min** | No passport control |
| ✈️ Non-Schengen medium haul | **+40 min** | Passport control |
| 🌍 Long haul (USA, Asia, Africa…) | **+65 min** | Long queues + heavy baggage |

> **Exit time = scheduled arrival + customs delay**
> Uber should position drivers **15 min before** the exit time.
                            """)

                        # ── Raw data ───────────────────────────────────
                        with st.expander("📋 View raw data"):
                            cols_to_show = ["flight_number", "airline", "terminal", "from_country",
                                            "aircraft", "capacity", "arrival_time", "exit_delay_min", "exit_time", "status"]
                            cols_available = [c for c in cols_to_show if c in df.columns]
                            st.dataframe(df[cols_available], use_container_width=True)

                else:
                    st.error(f"Backend error: {response.status_code} {response.text}")

            except requests.exceptions.RequestException as e:
                st.error(f"Failed to connect to backend: {e}")
            except Exception as e:
                st.error(f"An error occurred: {e}")

    else:
        st.info("👆 Click the button above to generate the dispatch analysis for CDG airport")
        st.markdown("""
        ### What you'll see:
        - **Passenger volume by terminal**: Where the most passengers land overall
        - **Dispatch heatmap**: Which terminal needs how many drivers at which hour
        - **Exit delay table**: How long after landing until passengers are outside
        """)