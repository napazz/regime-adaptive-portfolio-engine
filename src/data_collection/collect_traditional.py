"""
Traditional assets and commodities data collector.
Pulls daily OHLCV for Equities (SPY), FX/Volatility (DXY, VIX),
and Commodities (GLD, SLV, USO, UNG, CPER) from Yahoo Finance.
"""

import pandas as pd
import yfinance as yf
from config.settings import (
    EQUITIES_FX_ASSETS,
    EQUITIES_FX_TICKERS,
    COMMODITIES_ASSETS,
    COMMODITIES_TICKERS,
    START_DATE,
    END_DATE,
    DATA_RAW_DIR
)


def fetch_traditional_asset(symbol: str, ticker_symbol: str, start_date: str = START_DATE, end_date: str = END_DATE) -> pd.DataFrame:
    """
    Fetches daily price and volume for an equity, index, or commodity ticker from yfinance.
    """
    try:
        ticker = yf.Ticker(ticker_symbol)
        df = ticker.history(start=start_date, end=end_date)
        if df.empty and symbol == "DXY":
            ticker = yf.Ticker("UUP")
            df = ticker.history(start=start_date, end=end_date)
        if not df.empty:
            df = df.reset_index()
            if hasattr(df["Date"].dt, "tz") and df["Date"].dt.tz is not None:
                df["Date"] = df["Date"].dt.tz_localize(None)
            df["date"] = df["Date"].dt.strftime("%Y-%m-%d")
            df[f"{symbol}_close"] = df["Close"]
            df[f"{symbol}_volume"] = df["Volume"]
            return df[["date", f"{symbol}_close", f"{symbol}_volume"]]
    except Exception as e:
        print(f"[Warning] Failed to fetch traditional asset {symbol} ({ticker_symbol}): {e}")
    return pd.DataFrame()


def collect_all_traditional_assets(start_date: str = START_DATE, end_date: str = END_DATE, save: bool = True) -> pd.DataFrame:
    """
    Pulls all Equities, FX/Volatility indicators, and Commodities.
    Saves to data/raw/traditional_data.csv.
    """
    all_tickers = {**EQUITIES_FX_TICKERS, **COMMODITIES_TICKERS}
    merged_df = None

    for symbol, ticker_sym in all_tickers.items():
        print(f"[*] Collecting traditional asset: {symbol} ({ticker_sym})...")
        df = fetch_traditional_asset(symbol, ticker_sym, start_date, end_date)
        if df.empty:
            print(f"[!] Warning: No data for {symbol} ({ticker_sym})")
            continue

        if merged_df is None:
            merged_df = df
        else:
            merged_df = pd.merge(merged_df, df, on="date", how="outer")

    if merged_df is not None and not merged_df.empty:
        merged_df = merged_df.sort_values("date").reset_index(drop=True)
        if save:
            out_path = DATA_RAW_DIR / "traditional_data.csv"
            merged_df.to_csv(out_path, index=False)
            print(f"[+] Saved traditional assets data to {out_path} ({len(merged_df)} rows)")
        return merged_df

    return pd.DataFrame()


if __name__ == "__main__":
    df = collect_all_traditional_assets()
    print(df.head())
