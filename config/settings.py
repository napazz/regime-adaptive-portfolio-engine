"""
Central configuration settings for the AI-Powered Smart Portfolio Rebalancing System.
Defines asset universes, date ranges, benchmark target allocations, cost parameters,
and directory structures for reproducibility across all CRISP-DM phases.
"""

import os
from pathlib import Path
from src.utils.logger import load_env_file

# Load .env variables early (no-op if .env does not exist)
load_env_file()

# Base Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
LOGS_DIR = PROJECT_ROOT / "logs"

for directory in [DATA_RAW_DIR, DATA_PROCESSED_DIR, MODELS_DIR, REPORTS_DIR, DASHBOARD_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Runtime & Server Settings (configurable via environment variables)
APP_ENV = os.environ.get("APP_ENV", "development").lower()
SERVER_HOST = os.environ.get("HOST", "0.0.0.0" if APP_ENV == "production" else "127.0.0.1")
SERVER_PORT = int(os.environ.get("PORT", "8080"))
AUTO_OPEN_BROWSER = os.environ.get(
    "AUTO_OPEN_BROWSER",
    "false" if APP_ENV == "production" else "true",
).lower() in ("1", "true", "yes")
CORS_ALLOWED_ORIGINS = os.environ.get("CORS_ALLOWED_ORIGINS", "*")
API_AUTH_TOKEN = os.environ.get("API_AUTH_TOKEN", "").strip()
MAX_REQUEST_BODY_BYTES = int(os.environ.get("MAX_REQUEST_BODY_BYTES", str(1024 * 1024)))
RECEIPT_FILE_PATH = Path(
    os.environ.get("RECEIPT_FILE_PATH", str(REPORTS_DIR / "alpaca_execution_receipt.json"))
)

# Assets Universe — Expanded with Top 10 Market Cap Cryptos & Stocks
CRYPTO_ASSETS = [
    "BTC", "ETH", "BNB", "SOL", "XRP", "ADA", "DOGE", "AVAX", "DOT", "LINK"
]

CRYPTO_YAHOO_TICKERS = {
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "BNB": "BNB-USD",
    "SOL": "SOL-USD",
    "XRP": "XRP-USD",
    "ADA": "ADA-USD",
    "DOGE": "DOGE-USD",
    "AVAX": "AVAX-USD",
    "DOT": "DOT-USD",
    "LINK": "LINK-USD"
}

COINGECKO_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "BNB": "binancecoin",
    "SOL": "solana",
    "XRP": "ripple",
    "ADA": "cardano",
    "DOGE": "dogecoin",
    "AVAX": "avalanche-2",
    "DOT": "polkadot",
    "LINK": "chainlink"
}

# Top 10 Mega-Cap Stocks & Major Market Indices
EQUITIES_FX_ASSETS = [
    "SPY", "MSFT", "AAPL", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "BRK-B", "JPM", "DXY", "VIX"
]

EQUITIES_FX_TICKERS = {
    "SPY": "SPY",          # S&P 500 ETF Trust
    "MSFT": "MSFT",        # Microsoft Corp
    "AAPL": "AAPL",        # Apple Inc
    "NVDA": "NVDA",        # NVIDIA Corp
    "AMZN": "AMZN",        # Amazon.com Inc
    "GOOGL": "GOOGL",      # Alphabet Inc (Google)
    "META": "META",        # Meta Platforms Inc
    "TSLA": "TSLA",        # Tesla Inc
    "BRK-B": "BRK-B",      # Berkshire Hathaway
    "JPM": "JPM",          # JPMorgan Chase & Co
    "DXY": "DX-Y.NYB",     # US Dollar Index (fallback UUP)
    "VIX": "^VIX"          # CBOE Volatility Index
}

COMMODITIES_ASSETS = ["GLD", "SLV", "USO", "UNG", "CPER"]
COMMODITIES_TICKERS = {
    "GLD": "GLD",   # Gold Trust
    "SLV": "SLV",   # Silver Trust
    "USO": "USO",   # United States Oil Fund
    "UNG": "UNG",   # United States Natural Gas
    "CPER": "CPER"  # Copper Index Fund
}

# Master list of baseline tradable portfolio assets
TRADABLE_ASSETS = ["BTC", "ETH", "SOL", "SPY", "GLD", "SLV", "USO", "UNG", "CPER"]

# Context / Market indicators
INDICATOR_ASSETS = ["DXY", "VIX"]

def resolve_ticker(symbol: str, asset_type: str = "crypto") -> str:
    """Dynamically resolves any custom user-added ticker into a Yahoo Finance ticker."""
    sym = symbol.strip().upper()
    if sym in CRYPTO_YAHOO_TICKERS:
        return CRYPTO_YAHOO_TICKERS[sym]
    if sym in EQUITIES_FX_TICKERS:
        return EQUITIES_FX_TICKERS[sym]
    if sym in COMMODITIES_TICKERS:
        return COMMODITIES_TICKERS[sym]
    if asset_type.lower() == "crypto":
        return f"{sym}-USD"
    return sym

# On-Chain Metrics (Glassnode / Dune)
ONCHAIN_METRICS = [
    "exchange_inflow",
    "exchange_outflow",
    "exchange_netflow",
    "sopr",
    "active_addresses",
    "nupl",
    "whale_accumulation_rate",
    "large_tx_volume"
]

# Macro Metrics (FRED)
MACRO_METRICS = [
    "fed_funds_rate",
    "cpi",
    "treasury_10y_yield",
    "unemployment_rate"
]

# Target Asset Allocations (Baseline Strategic Benchmark)
# Total sum = 1.0 (Crypto: 35%, Equities: 35%, Commodities: 30%)
DEFAULT_TARGET_WEIGHTS = {
    "BTC": 0.20,
    "ETH": 0.10,
    "SOL": 0.05,
    "SPY": 0.35,
    "GLD": 0.12,
    "SLV": 0.05,
    "USO": 0.05,
    "UNG": 0.04,
    "CPER": 0.04
}

# Date Partitioning
from datetime import datetime
START_DATE = "2020-01-01"
TODAY_STR = datetime.today().strftime("%Y-%m-%d")
END_DATE = TODAY_STR

TRAIN_START = "2020-01-01"
TRAIN_END = "2023-12-31"

VAL_START = "2024-01-01"
VAL_END = "2024-06-30"

TEST_START = "2024-07-01"
TEST_END = TODAY_STR

# Rebalancing Parameters
DRIFT_THRESHOLD = 0.05  # 5% threshold for baseline & target classification
REBALANCE_FREQUENCY_DAYS = 30  # Monthly for Time-Based strategy

# Transaction Cost Parameters (Realistic Scaling)
BASE_TRANSACTION_FEE = 0.0010  # 0.10% base fee (10 bps)
VOLATILITY_FEE_SCALING_K = 2.0  # Volatility scale coefficient
REGIME_FEE_MULTIPLIERS = {
    "Bull": 1.0,
    "Sideways": 1.0,
    "Bear": 1.3,
    "Crisis": 2.5
}

# Early-Warning & Layer Thresholds
SMART_MONEY_ROC_THRESHOLD = -0.15  # 15% drop in rate-of-change
CRISIS_PROBABILITY_THRESHOLD = 0.40  # GMM crisis posterior > 40%

# Historical Key Crash Periods for Validation (Section 8.2)
HISTORICAL_CRISIS_EVENTS = {
    "COVID_CRASH": {
        "name": "COVID-19 Global Market Crash",
        "start": "2020-02-15",
        "trough": "2020-03-23",
        "end": "2020-04-30"
    },
    "FTX_COLLAPSE": {
        "name": "FTX Exchange Collapse",
        "start": "2022-10-25",
        "trough": "2022-11-09",
        "end": "2022-12-31"
    },
    "RATE_HIKE_SHOCK": {
        "name": "2023 Fed Aggressive Rate Hike Shock",
        "start": "2023-02-15",
        "trough": "2023-03-15",
        "end": "2023-05-01"
    }
}

# Macro & Market Catalyst Events (FOMC Rate Decisions/Cuts, CPI Releases, Earnings Calls, Crypto Catalysts)
MACRO_CALENDAR_EVENTS = {
    # Fed Rate Decisions / FOMC Meetings & Rate Cuts/Hikes
    "FOMC_DATES": [
        # 2020 (Emergency cuts)
        "2020-03-03", "2020-03-15", "2020-04-29", "2020-06-10", "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
        # 2021
        "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
        # 2022 (Aggressive rate hike cycle starts)
        "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
        # 2023 (Peak rates 5.25-5.50%)
        "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
        # 2024 (Pivot & 50bps Rate Cut cycle)
        "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
        # 2025
        "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-11-05", "2025-12-10"
    ],
    # Major Market-Moving Event Catalysts
    "MARKET_CATALYSTS": {
        "2020-03-15": "Fed Emergency Rate Cut to 0% & QE Launch",
        "2020-05-11": "Bitcoin 3rd Halving",
        "2021-04-14": "Coinbase Nasdaq Direct Listing",
        "2021-11-10": "US CPI Surges to 6.2% (30-Year High)",
        "2022-03-16": "Fed 1st Rate Hike of Cycle (+25 bps)",
        "2022-06-15": "Fed Historic +75 bps Rate Hike Shock",
        "2022-11-08": "FTX Liquidity Crisis & Collapse Announcement",
        "2023-03-10": "Silicon Valley Bank (SVB) Collapse & Banking Panic",
        "2023-07-26": "Fed Final Rate Hike to 5.50% Peak",
        "2024-01-10": "SEC Approves Spot Bitcoin ETFs",
        "2024-04-19": "Bitcoin 4th Halving",
        "2024-07-23": "SEC Approves Spot Ethereum ETFs",
        "2024-09-18": "Fed Delivers First 50 bps Interest Rate Cut Pivot"
    }
}

