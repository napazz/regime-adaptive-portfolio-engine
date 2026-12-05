"""
On-chain metrics data collector.
Connects to Glassnode API (or Dune/CryptoQuant) to collect:
Exchange Inflow/Outflow, SOPR, Active Addresses, NUPL, and Whale Accumulation metrics.
"""

import os
import requests
import pandas as pd
from datetime import datetime
from config.settings import (
    START_DATE,
    END_DATE,
    ONCHAIN_METRICS,
    DATA_RAW_DIR
)


def fetch_glassnode_metric(metric_endpoint: str, api_key: str, start_date: str = START_DATE, end_date: str = END_DATE) -> pd.DataFrame:
    """
    Fetches daily metric from Glassnode API.
    """
    if not api_key:
        return pd.DataFrame()

    url = f"https://api.glassnode.com/v1/metrics/{metric_endpoint}"
    params = {
        "a": "BTC",
        "s": int(datetime.strptime(start_date, "%Y-%m-%d").timestamp()),
        "u": int(datetime.strptime(end_date, "%Y-%m-%d").timestamp()),
        "i": "24h",
        "api_key": api_key
    }

    try:
        response = requests.get(url, params=params, timeout=20)
        if response.status_code == 200:
            data = response.json()
            df = pd.DataFrame(data)
            df["date"] = pd.to_datetime(df["t"], unit="s").dt.strftime("%Y-%m-%d")
            metric_col_name = metric_endpoint.split("/")[-1]
            df[metric_col_name] = df["v"]
            return df[["date", metric_col_name]]
    except Exception as e:
        print(f"[Warning] Glassnode API fetch failed for {metric_endpoint}: {e}")
    return pd.DataFrame()


def collect_all_onchain(api_key: str = None, start_date: str = START_DATE, end_date: str = END_DATE, save: bool = True) -> pd.DataFrame:
    """
    Collects on-chain indicators for BTC.
    If API key is unavailable or free tier limits endpoints, gracefully returns available or empty DataFrame.
    """
    if api_key is None:
        api_key = os.environ.get("GLASSNODE_API_KEY", "")

    endpoints = {
        "exchange_inflow": "transactions/transfers_volume_to_exchanges_sum",
        "exchange_outflow": "transactions/transfers_volume_from_exchanges_sum",
        "sopr": "indicators/sopr",
        "active_addresses": "addresses/active_count",
        "nupl": "indicators/net_unrealized_profit_loss"
    }

    merged_df = None
    if api_key:
        for name, ep in endpoints.items():
            print(f"[*] Fetching on-chain metric {name} from Glassnode...")
            df = fetch_glassnode_metric(ep, api_key, start_date, end_date)
            if not df.empty:
                df = df.rename(columns={ep.split("/")[-1]: name})
                if merged_df is None:
                    merged_df = df
                else:
                    merged_df = pd.merge(merged_df, df, on="date", how="outer")

    if merged_df is not None and not merged_df.empty:
        merged_df = merged_df.sort_values("date").reset_index(drop=True)
        if save:
            out_path = DATA_RAW_DIR / "onchain_data.csv"
            merged_df.to_csv(out_path, index=False)
            print(f"[+] Saved on-chain data to {out_path} ({len(merged_df)} rows)")
        return merged_df

    print("[!] No live Glassnode key found or endpoint access restricted. Fallback engine will handle on-chain synthesis.")
    return pd.DataFrame()


if __name__ == "__main__":
    df = collect_all_onchain()
    print(df.head())
