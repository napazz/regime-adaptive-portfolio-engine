"""
Macroeconomic data collector.
Pulls Federal Funds Rate, CPI, 10-Year Treasury Yield, and Unemployment Rate
from Federal Reserve Economic Data (FRED) API or public St. Louis Fed endpoints.
"""

import os
import requests
import pandas as pd
from config.settings import (
    START_DATE,
    END_DATE,
    MACRO_METRICS,
    DATA_RAW_DIR
)

# Standard FRED Series IDs
FRED_SERIES = {
    "fed_funds_rate": "FEDFUNDS",
    "cpi": "CPIAUCSL",
    "treasury_10y_yield": "DGS10",
    "unemployment_rate": "UNRATE"
}


def fetch_fred_series_api(series_id: str, api_key: str, start_date: str = START_DATE, end_date: str = END_DATE) -> pd.DataFrame:
    """
    Fetches macroeconomic series from official FRED API.
    """
    if not api_key:
        return pd.DataFrame()

    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "observation_start": start_date,
        "observation_end": end_date
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        if response.status_code == 200:
            obs = response.json().get("observations", [])
            df = pd.DataFrame(obs)
            df = df.rename(columns={"date": "date", "value": series_id})
            df[series_id] = pd.to_numeric(df[series_id], errors="coerce")
            return df[["date", series_id]]
    except Exception as e:
        print(f"[Warning] FRED API fetch failed for {series_id}: {e}")
    return pd.DataFrame()


def fetch_fred_public_csv(series_id: str) -> pd.DataFrame:
    """
    Fetches public CSV directly from St. Louis Fed FRED without requiring API key.
    """
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    try:
        df = pd.read_csv(url)
        df.columns = ["date", series_id]
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
        df[series_id] = pd.to_numeric(df[series_id], errors="coerce")
        return df
    except Exception as e:
        print(f"[Warning] FRED public CSV fetch failed for {series_id}: {e}")
    return pd.DataFrame()


def collect_all_macro(api_key: str = None, start_date: str = START_DATE, end_date: str = END_DATE, save: bool = True) -> pd.DataFrame:
    """
    Collects all macro indicators from FRED.
    Saves to data/raw/macro_data.csv.
    """
    if api_key is None:
        api_key = os.environ.get("FRED_API_KEY", "")

    merged_df = None

    for metric_name, series_id in FRED_SERIES.items():
        print(f"[*] Collecting macro indicator: {metric_name} ({series_id})...")
        df = pd.DataFrame()
        if api_key:
            df = fetch_fred_series_api(series_id, api_key, start_date, end_date)
        if df.empty:
            df = fetch_fred_public_csv(series_id)
            if not df.empty:
                df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]

        if not df.empty:
            df = df.rename(columns={series_id: metric_name})
            if merged_df is None:
                merged_df = df
            else:
                merged_df = pd.merge(merged_df, df, on="date", how="outer")

    if merged_df is not None and not merged_df.empty:
        merged_df = merged_df.sort_values("date").reset_index(drop=True)
        if save:
            out_path = DATA_RAW_DIR / "macro_data.csv"
            merged_df.to_csv(out_path, index=False)
            print(f"[+] Saved macro data to {out_path} ({len(merged_df)} rows)")
        return merged_df

    print("[!] No live FRED connection. Fallback engine will handle macro synthesis.")
    return pd.DataFrame()


if __name__ == "__main__":
    df = collect_all_macro()
    print(df.head())
