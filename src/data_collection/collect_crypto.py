"""
Cryptocurrency data collector.
Pulls daily OHLCV for BTC, ETH, and SOL from Yahoo Finance or CoinGecko API
with chunking and local caching to data/raw/.
"""

import time
import requests
import pandas as pd
import yfinance as yf
from datetime import datetime
from config.settings import (
    CRYPTO_ASSETS,
    CRYPTO_YAHOO_TICKERS,
    COINGECKO_IDS,
    START_DATE,
    END_DATE,
    DATA_RAW_DIR
)


def fetch_crypto_coingecko(asset_symbol: str, vs_currency: str = "usd", days: str = "max") -> pd.DataFrame:
    """
    Fetches historical daily prices from CoinGecko API.
    Handles rate limits and returns DataFrame with date and close.
    """
    coin_id = COINGECKO_IDS.get(asset_symbol.upper())
    if not coin_id:
        raise ValueError(f"Unknown asset symbol: {asset_symbol}")

    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {"vs_currency": vs_currency, "days": days, "interval": "daily"}
    headers = {"accept": "application/json"}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        if response.status_code == 200:
            data = response.json()
            prices = data.get("prices", [])
            df = pd.DataFrame(prices, columns=["timestamp", f"{asset_symbol}_close"])
            df["date"] = pd.to_datetime(df["timestamp"], unit="ms").dt.strftime("%Y-%m-%d")
            df = df.drop(columns=["timestamp"]).drop_duplicates(subset=["date"])
            return df
    except Exception as e:
        print(f"[Warning] CoinGecko fetch failed for {asset_symbol}: {e}")
    return pd.DataFrame()


def fetch_crypto_yfinance(asset_symbol: str, start_date: str = START_DATE, end_date: str = END_DATE) -> pd.DataFrame:
    """
    Fetches crypto price history from Yahoo Finance as a reliable primary/fallback source.
    """
    ticker_symbol = CRYPTO_YAHOO_TICKERS.get(asset_symbol.upper(), f"{asset_symbol}-USD")
    try:
        ticker = yf.Ticker(ticker_symbol)
        df = ticker.history(start=start_date, end=end_date)
        if not df.empty:
            df = df.reset_index()
            # Normalize timezone
            if hasattr(df["Date"].dt, "tz") and df["Date"].dt.tz is not None:
                df["Date"] = df["Date"].dt.tz_localize(None)
            df["date"] = df["Date"].dt.strftime("%Y-%m-%d")
            df[f"{asset_symbol}_close"] = df["Close"]
            df[f"{asset_symbol}_volume"] = df["Volume"]
            return df[["date", f"{asset_symbol}_close", f"{asset_symbol}_volume"]]
    except Exception as e:
        print(f"[Warning] yfinance crypto fetch failed for {ticker_symbol}: {e}")
    return pd.DataFrame()


def collect_all_crypto(start_date: str = START_DATE, end_date: str = END_DATE, save: bool = True) -> pd.DataFrame:
    """
    Collects price and volume series for all configured crypto assets (BTC, ETH, SOL).
    Saves to data/raw/crypto_data.csv.
    """
    merged_df = None

    for asset in CRYPTO_ASSETS:
        print(f"[*] Collecting crypto data for {asset}...")
        df = fetch_crypto_yfinance(asset, start_date, end_date)
        if df.empty:
            # Fallback to CoinGecko
            df = fetch_crypto_coingecko(asset)
            if not df.empty:
                df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]

        if df.empty:
            print(f"[!] Warning: No live crypto data retrieved for {asset}. Synthetic generation may be required.")
            continue

        if merged_df is None:
            merged_df = df
        else:
            merged_df = pd.merge(merged_df, df, on="date", how="outer")

    if merged_df is not None and not merged_df.empty:
        merged_df = merged_df.sort_values("date").reset_index(drop=True)
        if save:
            out_path = DATA_RAW_DIR / "crypto_data.csv"
            merged_df.to_csv(out_path, index=False)
            print(f"[+] Saved crypto data to {out_path} ({len(merged_df)} rows)")
        return merged_df

    return pd.DataFrame()


if __name__ == "__main__":
    df = collect_all_crypto()
    print(df.head())
