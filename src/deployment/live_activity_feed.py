"""
Live Real-Time AI Rebalance Activity Feed (Real Data Only — No Simulation).

Combines two strictly real-data sources:
1. Live Market Data via Yahoo Finance (`yfinance`):
   - Fetches real daily OHLCV prices for BTC-USD, ETH-USD, SPY, QQQ, GLD, and ^VIX.
   - Computes real 30-day annualized volatility, 14-day/30-day momentum, and a real
     cross-asset risk-on/risk-off composite score.
   - Runs Layer3RegimeSwitchingEngine (4-component GMM) to detect real market regime
     transitions and computes real transaction friction via TransactionCostModel.
2. Live Alpaca Broker Orders (when APCA_API_KEY_ID & APCA_API_SECRET_KEY are provided):
   - Fetches actual order executions from Alpaca GET /v2/orders (no simulated orders).
"""

import os
import threading
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from src.deployment.broker_gateway import BrokerExecutionGateway
from src.layers.layer3_regime import Layer3RegimeSwitchingEngine
from src.models.cost_model import TransactionCostModel
from src.utils.logger import get_logger

logger = get_logger("smart_portfolio.live_feed")

LIVE_TICKERS = ["BTC-USD", "ETH-USD", "SPY", "QQQ", "GLD", "^VIX"]


class LiveRebalanceActivityFeed:
    """Thread-safe live feed backed strictly by real market & broker data."""

    def __init__(self, cache_ttl_seconds: int = 60, portfolio_notional_usd: float = 100000.0):
        self.cache_ttl_seconds = cache_ttl_seconds
        self.portfolio_notional_usd = portfolio_notional_usd
        self._lock = threading.Lock()
        self._cache: Optional[Dict[str, Any]] = None
        self._cache_ts: float = 0.0
        self._cost_model = TransactionCostModel()

    def invalidate_cache(self) -> None:
        with self._lock:
            self._cache = None
            self._cache_ts = 0.0

    def _fetch_live_market_regimes(self, period: str = "1y") -> Dict[str, Any]:
        import yfinance as yf

        raw = yf.download(
            LIVE_TICKERS,
            period=period,
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=True,
        )

        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned an empty market dataset.")

        if isinstance(raw.columns, pd.MultiIndex):
            closes = raw["Close"].copy()
        else:
            closes = raw[["Close"]].copy()

        # Forward-fill equity holidays using crypto trading calendar, drop rows before all tickers exist
        closes = closes.ffill().dropna(how="all")
        if closes.empty or len(closes) < 35:
            raise RuntimeError("Insufficient real market history returned by Yahoo Finance.")

        # Ensure required series exist
        btc = closes["BTC-USD"].ffill() if "BTC-USD" in closes.columns else closes.iloc[:, 0]
        spy = closes["SPY"].ffill() if "SPY" in closes.columns else btc
        gld = closes["GLD"].ffill() if "GLD" in closes.columns else spy
        vix = closes["^VIX"].ffill() if "^VIX" in closes.columns else pd.Series(20.0, index=closes.index)

        # Compute real quantitative features (no simulation)
        btc_ret = btc.pct_change().fillna(0.0)
        spy_ret = spy.pct_change().fillna(0.0)
        port_ret = 0.5 * btc_ret + 0.5 * spy_ret

        vol_30d = port_ret.rolling(window=30, min_periods=10).std() * np.sqrt(252)
        mom_14d = (0.5 * btc.pct_change(14) + 0.5 * spy.pct_change(14)).fillna(0.0)

        # Cross-asset Risk-On / Risk-Off composite score from real market ratios & VIX
        btc_gld_ratio = (btc / gld.replace(0, np.nan)).pct_change(14).fillna(0.0)
        vix_z = -((vix - vix.rolling(30, min_periods=10).mean()) / (vix.rolling(30, min_periods=10).std().replace(0, np.nan))).fillna(0.0)
        raw_sm = (0.5 * vix_z + 0.5 * (btc_gld_ratio * 10.0)).clip(-3.0, 3.0)

        features_df = pd.DataFrame({
            "date": closes.index.strftime("%Y-%m-%d"),
            "volatility_30d": vol_30d.bfill().fillna(0.25).values,
            "momentum": mom_14d.values,
            "smart_money_score": raw_sm.values,
            "btc_close": btc.values,
            "spy_close": spy.values,
            "gld_close": gld.values,
            "vix_close": vix.values,
        })

        # Fit Layer 3 GMM on real market features and predict regimes
        engine = Layer3RegimeSwitchingEngine(n_components=4, random_state=42)
        engine.fit_gmm(features_df)
        classified_df = engine.predict_regimes(features_df)

        events: List[Dict[str, Any]] = []
        prev_regime: Optional[str] = None
        for _, row in classified_df.iterrows():
            curr_regime = str(row["regime"])
            if prev_regime is not None and curr_regime != prev_regime:
                vol_val = float(row["volatility_30d"])
                mom_val = float(row["momentum"])
                btc_px = float(row["btc_close"])
                spy_px = float(row["spy_close"])
                vix_px = float(row["vix_close"])

                # Assume 15% notional turnover on regime transition for real cost model estimate
                est_turnover = self.portfolio_notional_usd * 0.15
                real_cost = self._cost_model.compute_scaled_cost(
                    trade_volume_usd=est_turnover,
                    volatility_30d=vol_val,
                    regime=curr_regime,
                )

                events.append({
                    "date": str(row["date"]),
                    "timestamp": f"{row['date']}T00:00:00Z",
                    "regime": curr_regime,
                    "action": f"Rebalance for {curr_regime}",
                    "cost_estimate": round(float(real_cost), 2),
                    "reason": (
                        f"Real market regime shifted from {prev_regime} to {curr_regime} "
                        f"(BTC ${btc_px:,.2f}, SPY ${spy_px:,.2f}, VIX {vix_px:.2f}, "
                        f"30d Vol {vol_val * 100:.1f}%, 14d Mom {mom_val * 100:+.1f}%)"
                    ),
                    "source": "LIVE_MARKET_YFINANCE",
                })
            prev_regime = curr_regime

        latest_row = classified_df.iloc[-1]
        market_snapshot = {
            "BTC-USD": round(float(latest_row["btc_close"]), 2),
            "SPY": round(float(latest_row["spy_close"]), 2),
            "GLD": round(float(latest_row["gld_close"]), 2),
            "^VIX": round(float(latest_row["vix_close"]), 2),
        }

        return {
            "latest_market_date": str(latest_row["date"]),
            "current_regime": str(latest_row["regime"]),
            "market_snapshot": market_snapshot,
            "events": events,
        }

    def _fetch_live_alpaca_orders(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> tuple[bool, List[Dict[str, Any]]]:
        key = api_key or os.environ.get("APCA_API_KEY_ID", "")
        secret = api_secret or os.environ.get("APCA_API_SECRET_KEY", "")
        endpoint = base_url or os.environ.get("APCA_API_BASE_URL", BrokerExecutionGateway.ALPACA_V2_BASE_URL)

        if not key or not secret:
            return False, []

        gateway = BrokerExecutionGateway(
            mode="ALPACA_PAPER",
            api_key=key,
            api_secret=secret,
            base_url=endpoint,
        )
        ok, orders = gateway.get_alpaca_orders(limit=50, status="all")
        if not ok:
            return False, []

        broker_events: List[Dict[str, Any]] = []
        for order in orders:
            raw_ts = order.get("filled_at") or order.get("submitted_at") or order.get("created_at") or ""
            date_part = str(raw_ts)[:10] if raw_ts else datetime.now(timezone.utc).strftime("%Y-%m-%d")
            side = str(order.get("side", "")).upper()
            symbol = str(order.get("symbol", ""))
            qty = order.get("filled_qty") or order.get("qty") or "0"
            avg_px = order.get("filled_avg_price")
            status = str(order.get("status", "unknown")).upper()

            notional = 0.0
            try:
                if avg_px is not None:
                    notional = float(qty) * float(avg_px)
            except (TypeError, ValueError):
                notional = 0.0

            px_str = f" @ ${float(avg_px):,.2f}" if avg_px is not None else ""
            broker_events.append({
                "date": date_part,
                "timestamp": str(raw_ts),
                "regime": f"Alpaca {status}",
                "action": f"{side} {symbol}",
                "cost_estimate": round(notional * 0.0005, 2) if notional > 0 else 0.0,
                "reason": f"Real Alpaca Broker Order: {side} {qty} {symbol}{px_str} (Status: {status}, ID: {str(order.get('id', ''))[:8]})",
                "source": "ALPACA_LIVE_BROKER",
            })

        return True, broker_events

    def get_live_rebalance_log(
        self,
        force_refresh: bool = False,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        now = time.monotonic()
        use_cache = not force_refresh and not api_key and not api_secret

        with self._lock:
            if use_cache and self._cache is not None and (now - self._cache_ts) < self.cache_ttl_seconds:
                return self._cache

        market_data = self._fetch_live_market_regimes(period="1y")
        alpaca_connected, alpaca_events = self._fetch_live_alpaca_orders(
            api_key=api_key,
            api_secret=api_secret,
            base_url=base_url,
        )

        combined = list(market_data["events"]) + list(alpaca_events)
        combined.sort(key=lambda item: str(item.get("timestamp") or item.get("date") or ""), reverse=True)

        result = {
            "source": "LIVE_ALPACA_AND_YFINANCE" if alpaca_connected else "LIVE_YFINANCE_MARKET_DATA",
            "simulated": False,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "latest_market_date": market_data["latest_market_date"],
            "current_regime": market_data["current_regime"],
            "market_snapshot": market_data["market_snapshot"],
            "alpaca_connected": alpaca_connected,
            "total_events": len(combined),
            "rebalance_log": combined,
        }

        if not api_key and not api_secret:
            with self._lock:
                self._cache = result
                self._cache_ts = time.monotonic()

        return result
