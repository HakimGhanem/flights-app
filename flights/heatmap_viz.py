"""
heatmap_viz.py
Heatmap visualization module for flight distribution analysis.
Inspired by: https://github.com/tushar-1920/flights-Heatmap-Seaborn
"""
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib
import matplotlib.ticker as mticker
from typing import Optional
from datetime import datetime

# Set style for better-looking plots
sns.set_style("whitegrid")
matplotlib.use('Agg')  # Use non-interactive backend for server environments

def create_flight_distribution_heatmap(
    df: pd.DataFrame,
    airport_code: str = "CDG",
    period: str = "week"
) -> plt.Figure:
    """
    Create a heatmap showing flight distribution by day of week and hour.
    
    Args:
        df: DataFrame with flight data (must have 'arrival_time' and 'date' columns)
        airport_code: Airport code for title
        period: 'week' or 'month'
    
    Returns:
        matplotlib Figure object
    """
    if df.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No data available', 
                ha='center', va='center', fontsize=16)
        ax.set_title(f'Flight Distribution Heatmap - {airport_code}')
        return fig
    
    # Make a copy to avoid modifying original
    df_work = df.copy()
    
    # Ensure arrival_time is datetime
    if 'arrival_time' in df_work.columns:
        df_work['arrival_time'] = pd.to_datetime(df_work['arrival_time'], errors='coerce')
    else:
        # If no arrival_time, use date column
        if 'date' in df_work.columns:
            df_work['arrival_time'] = pd.to_datetime(df_work['date'], errors='coerce')
        else:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'No time data available', 
                    ha='center', va='center', fontsize=16)
            return fig
    
    # Extract day of week and hour
    df_work['day_of_week'] = df_work['arrival_time'].dt.day_name()
    df_work['hour'] = df_work['arrival_time'].dt.hour
    
    # Remove rows with missing time data
    df_work = df_work.dropna(subset=['day_of_week', 'hour'])
    
    if df_work.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No valid time data available', 
                ha='center', va='center', fontsize=16)
        return fig
    
    # Define order for days of week
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    # Create pivot table: days of week (rows) x hours (columns)
    pivot_data = df_work.pivot_table(
        values='flight_number',
        index='day_of_week',
        columns='hour',
        aggfunc='count',
        fill_value=0
    )
    
    # Reorder days
    pivot_data = pivot_data.reindex([day for day in day_order if day in pivot_data.index])
    
    # Create the heatmap
    fig, ax = plt.subplots(figsize=(14, 8))
    
    sns.heatmap(
        pivot_data,
        annot=True,
        fmt='d',
        cmap='YlOrRd',
        cbar_kws={'label': 'Number of Flights'},
        linewidths=0.5,
        linecolor='gray',
        ax=ax
    )
    
    ax.set_title(
        f'Flight Distribution Heatmap - {airport_code} Airport ({period.capitalize()})',
        fontsize=16,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Hour of Day', fontsize=12, fontweight='bold')
    ax.set_ylabel('Day of Week', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    return fig

def create_country_distribution_heatmap(
    df: pd.DataFrame,
    airport_code: str = "CDG",
    period: str = "week"
) -> plt.Figure:
    """
    Create a heatmap showing flight distribution by country and day of week.
    
    Args:
        df: DataFrame with flight data
        airport_code: Airport code for title
        period: 'week' or 'month'
    
    Returns:
        matplotlib Figure object
    """
    if df.empty or 'from_country' not in df.columns:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No country data available', 
                ha='center', va='center', fontsize=16)
        return fig
    
    df_work = df.copy()
    
    # Ensure arrival_time is datetime
    if 'arrival_time' in df_work.columns:
        df_work['arrival_time'] = pd.to_datetime(df_work['arrival_time'], errors='coerce')
    elif 'date' in df_work.columns:
        df_work['arrival_time'] = pd.to_datetime(df_work['date'], errors='coerce')
    else:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No time data available', 
                ha='center', va='center', fontsize=16)
        return fig
    
    # Extract day of week
    df_work['day_of_week'] = df_work['arrival_time'].dt.day_name()
    df_work = df_work.dropna(subset=['day_of_week', 'from_country'])
    
    if df_work.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No valid data available', 
                ha='center', va='center', fontsize=16)
        return fig
    
    # Get top countries (limit to top 10 for readability)
    top_countries = df_work['from_country'].value_counts().head(10).index.tolist()
    df_work = df_work[df_work['from_country'].isin(top_countries)]
    
    # Define order for days
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    # Create pivot table
    pivot_data = df_work.pivot_table(
        values='flight_number',
        index='from_country',
        columns='day_of_week',
        aggfunc='count',
        fill_value=0
    )
    
    # Reorder columns (days)
    pivot_data = pivot_data.reindex(columns=[day for day in day_order if day in pivot_data.columns])
    
    # Create the heatmap
    fig, ax = plt.subplots(figsize=(12, max(8, len(top_countries) * 0.6)))
    
    sns.heatmap(
        pivot_data,
        annot=True,
        fmt='d',
        cmap='Blues',
        cbar_kws={'label': 'Number of Flights'},
        linewidths=0.5,
        linecolor='gray',
        ax=ax
    )
    
    ax.set_title(
        f'Flight Distribution by Country - {airport_code} Airport ({period.capitalize()})',
        fontsize=16,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Day of Week', fontsize=12, fontweight='bold')
    ax.set_ylabel('Origin Country', fontsize=12, fontweight='bold')
    
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    return fig

def create_airline_distribution_heatmap(
    df: pd.DataFrame,
    airport_code: str = "CDG",
    period: str = "week"
) -> plt.Figure:
    """
    Create a heatmap showing flight distribution by airline and day of week.
    
    Args:
        df: DataFrame with flight data
        airport_code: Airport code for title
        period: 'week' or 'month'
    
    Returns:
        matplotlib Figure object
    """
    if df.empty or 'airline' not in df.columns:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No airline data available', 
                ha='center', va='center', fontsize=16)
        return fig
    
    df_work = df.copy()
    
    # Ensure arrival_time is datetime
    if 'arrival_time' in df_work.columns:
        df_work['arrival_time'] = pd.to_datetime(df_work['arrival_time'], errors='coerce')
    elif 'date' in df_work.columns:
        df_work['arrival_time'] = pd.to_datetime(df_work['date'], errors='coerce')
    else:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No time data available', 
                ha='center', va='center', fontsize=16)
        return fig
    
    # Extract day of week
    df_work['day_of_week'] = df_work['arrival_time'].dt.day_name()
    df_work = df_work.dropna(subset=['day_of_week', 'airline'])
    
    if df_work.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No valid data available', 
                ha='center', va='center', fontsize=16)
        return fig
    
    # Get top airlines (limit to top 10)
    top_airlines = df_work['airline'].value_counts().head(10).index.tolist()
    df_work = df_work[df_work['airline'].isin(top_airlines)]
    
    # Define order for days
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    # Create pivot table
    pivot_data = df_work.pivot_table(
        values='flight_number',
        index='airline',
        columns='day_of_week',
        aggfunc='count',
        fill_value=0
    )
    
    # Reorder columns (days)
    pivot_data = pivot_data.reindex(columns=[day for day in day_order if day in pivot_data.columns])
    
    # Create the heatmap
    fig, ax = plt.subplots(figsize=(12, max(8, len(top_airlines) * 0.6)))
    
    sns.heatmap(
        pivot_data,
        annot=True,
        fmt='d',
        cmap='Greens',
        cbar_kws={'label': 'Number of Flights'},
        linewidths=0.5,
        linecolor='gray',
        ax=ax
    )
    
    ax.set_title(
        f'Flight Distribution by Airline - {airport_code} Airport ({period.capitalize()})',
        fontsize=16,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Day of Week', fontsize=12, fontweight='bold')
    ax.set_ylabel('Airline', fontsize=12, fontweight='bold')
    
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    return fig


def create_delay_by_terminal_bar(
    df: pd.DataFrame,
    airport_code: str = "CDG",
    period: str = "week"
) -> plt.Figure:
    """
    Stacked bar chart — flight status breakdown (On time / Delayed / Other)
    for each CDG terminal. Shows which terminals suffer the most delays.
    """
    required_cols = {"terminal", "status"}
    if df.empty or not required_cols.issubset(df.columns):
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(0.5, 0.5, 'No delay data available', ha='center', va='center', fontsize=14)
        return fig

    df_work = df.dropna(subset=["terminal", "status"]).copy()

    # Normalise status labels into 3 buckets
    def _bucket(s: str) -> str:
        s = str(s).lower()
        if "delay" in s:
            return "Delayed"
        if any(k in s for k in ("land", "on time", "arrived")):
            return "On time / Landed"
        return "Scheduled / Other"

    df_work["status_bucket"] = df_work["status"].apply(_bucket)

    # Count per terminal × status
    counts = (
        df_work.groupby(["terminal", "status_bucket"])
        .size()
        .unstack(fill_value=0)
    )
    # Consistent column order
    desired_order = ["On time / Landed", "Scheduled / Other", "Delayed"]
    for col in desired_order:
        if col not in counts.columns:
            counts[col] = 0
    counts = counts[desired_order]
    counts = counts.sort_index()

    # Color map: green / grey / red
    colors = ["#2ecc71", "#95a5a6", "#e74c3c"]

    fig, ax = plt.subplots(figsize=(11, 5))
    bottom = pd.Series([0] * len(counts), index=counts.index)

    for col, color in zip(desired_order, colors):
        ax.bar(counts.index, counts[col], bottom=bottom, label=col,
               color=color, edgecolor="white", linewidth=0.6)
        bottom += counts[col]

    # Annotate delay count on top of each bar
    for i, terminal in enumerate(counts.index):
        total = counts.loc[terminal].sum()
        delayed = counts.loc[terminal].get("Delayed", 0)
        if total > 0:
            pct = delayed / total * 100
            ax.text(i, total + total * 0.01,
                    f"{delayed}\n({pct:.0f}%)",
                    ha="center", va="bottom", fontsize=8.5,
                    color="#c0392b", fontweight="bold")

    ax.set_title(
        f"✈️ Flight Status by Terminal — {airport_code} [{period.capitalize()}]",
        fontsize=14, fontweight="bold", pad=15
    )
    ax.set_xlabel("CDG Terminal", fontsize=11, fontweight="bold")
    ax.set_ylabel("Number of Flights", fontsize=11, fontweight="bold")
    ax.legend(loc="upper right", fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    sns.despine()
    plt.tight_layout()
    return fig


def create_delay_rate_heatmap(
    df: pd.DataFrame,
    airport_code: str = "CDG",
    period: str = "week"
) -> plt.Figure:
    """
    Heatmap — delay rate (%) by terminal × day of week.
    Answers: "Which terminal is worst on which day?"
    """
    required_cols = {"terminal", "status", "arrival_time"}
    if df.empty or not required_cols.issubset(df.columns):
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(0.5, 0.5, 'No delay data available', ha='center', va='center', fontsize=14)
        return fig

    df_work = df.dropna(subset=["terminal", "status"]).copy()
    df_work["arrival_time"] = pd.to_datetime(df_work["arrival_time"], errors="coerce")
    df_work = df_work.dropna(subset=["arrival_time"])
    df_work["day_of_week"] = df_work["arrival_time"].dt.day_name()
    df_work["is_delayed"] = df_work["status"].str.lower().str.contains("delay").astype(int)

    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    # Delay rate = delayed / total per (terminal, day)
    total = df_work.groupby(["terminal", "day_of_week"])["flight_number"].count().unstack(fill_value=0)
    delayed = df_work.groupby(["terminal", "day_of_week"])["is_delayed"].sum().unstack(fill_value=0)

    # Align columns
    for day in day_order:
        for pivot in (total, delayed):
            if day not in pivot.columns:
                pivot[day] = 0
    total = total[[d for d in day_order if d in total.columns]]
    delayed = delayed[[d for d in day_order if d in delayed.columns]]

    delay_rate = (delayed / total.replace(0, 1) * 100).round(1)
    delay_rate = delay_rate.sort_index()

    if delay_rate.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(0.5, 0.5, 'Not enough data for delay rate', ha='center', va='center', fontsize=14)
        return fig

    fig, ax = plt.subplots(figsize=(13, max(4, len(delay_rate) * 0.9)))

    sns.heatmap(
        delay_rate,
        annot=True,
        fmt=".1f",
        cmap="RdYlGn_r",
        vmin=0,
        vmax=30,
        cbar_kws={"label": "Delay rate (%)"},
        linewidths=0.5,
        linecolor="gray",
        ax=ax
    )

    ax.set_title(
        f"⏱️ Delay Rate (%) by Terminal & Day — {airport_code} [{period.capitalize()}]",
        fontsize=14, fontweight="bold", pad=15
    )
    ax.set_xlabel("Day of Week", fontsize=11, fontweight="bold")
    ax.set_ylabel("CDG Terminal", fontsize=11, fontweight="bold")
    plt.xticks(rotation=30, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    return fig


def create_dispatch_heatmap(
    df: pd.DataFrame,
    airport_code: str = "CDG",
    period: str = "week"
) -> plt.Figure:
    """
    Uber Dispatch Heatmap — estimated passengers exiting by terminal and hour.
    Uses 'exit_time' and 'capacity' columns added by _enrich_flights().
    Each cell = total estimated passengers expected at that terminal during that hour.
    """
    required_cols = {"exit_time", "capacity", "terminal"}
    if df.empty or not required_cols.issubset(df.columns):
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No dispatch data available\n(requires exit_time, capacity, terminal)',
                ha='center', va='center', fontsize=14)
        ax.set_title(f'Uber Dispatch Heatmap - {airport_code}')
        return fig

    df_work = df.copy()
    df_work["exit_time"] = pd.to_datetime(df_work["exit_time"], errors="coerce")
    df_work = df_work.dropna(subset=["exit_time", "capacity", "terminal"])

    if df_work.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No valid dispatch data', ha='center', va='center', fontsize=14)
        return fig

    df_work["hour"] = df_work["exit_time"].dt.hour

    # Sum estimated passengers per terminal per hour
    pivot_data = df_work.pivot_table(
        values="capacity",
        index="terminal",
        columns="hour",
        aggfunc="sum",
        fill_value=0
    )

    # Sort terminals naturally (T1, T2, T2D, T2E, T3…)
    pivot_data = pivot_data.sort_index()

    # Ensure all 24 hours are present
    all_hours = list(range(24))
    for h in all_hours:
        if h not in pivot_data.columns:
            pivot_data[h] = 0
    pivot_data = pivot_data[sorted(pivot_data.columns)]

    fig, ax = plt.subplots(figsize=(16, max(5, len(pivot_data) * 1.0)))

    sns.heatmap(
        pivot_data,
        annot=True,
        fmt='d',
        cmap='RdYlGn_r',
        cbar_kws={'label': 'Estimated passengers exiting'},
        linewidths=0.5,
        linecolor='gray',
        ax=ax
    )

    ax.set_title(
        f'🚗 Uber Dispatch Heatmap — {airport_code} (passengers by terminal & hour) [{period.capitalize()}]',
        fontsize=15,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Hour of Day (exit time = landing + customs delay)', fontsize=11, fontweight='bold')
    ax.set_ylabel('CDG Terminal', fontsize=11, fontweight='bold')

    plt.xticks(rotation=0)
    plt.yticks(rotation=0)
    plt.tight_layout()
    return fig


def create_terminal_volume_bar(
    df: pd.DataFrame,
    airport_code: str = "CDG",
    period: str = "week"
) -> plt.Figure:
    """
    Bar chart — total estimated passengers per terminal over the period.
    Helps Uber know where to concentrate the fleet overall.
    """
    required_cols = {"terminal", "capacity"}
    if df.empty or not required_cols.issubset(df.columns):
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, 'No terminal volume data', ha='center', va='center', fontsize=14)
        return fig

    df_work = df.dropna(subset=["terminal", "capacity"])
    terminal_totals = df_work.groupby("terminal")["capacity"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(10, 5))

    colors = sns.color_palette("RdYlGn_r", len(terminal_totals))
    bars = ax.bar(terminal_totals.index, terminal_totals.values, color=colors, edgecolor='gray', linewidth=0.8)

    # Add value labels on bars
    for bar, val in zip(bars, terminal_totals.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + terminal_totals.max() * 0.01,
            f'{val:,}',
            ha='center', va='bottom', fontsize=10, fontweight='bold'
        )

    ax.set_title(
        f'🏢 Total Estimated Passengers by Terminal — {airport_code} [{period.capitalize()}]',
        fontsize=14, fontweight='bold', pad=15
    )
    ax.set_xlabel('CDG Terminal', fontsize=11, fontweight='bold')
    ax.set_ylabel('Estimated Passengers', fontsize=11, fontweight='bold')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))
    sns.despine()
    plt.tight_layout()
    return fig

