"""
Technical Feature Engineering Module (CRISP-DM Phase 4).
Generates:
- Short-, medium-, and long-term momentum & return windows (5d, 10d, 20d).
- 30-day annualized rolling volatility.
- Portfolio drift indicators from target baseline weights.
- Target rebalancing decision flags (`should_rebalance`).
"""

import numpy as np
import pandas as pd
from typing import Dict
from config.settings import (
    TRADABLE_ASSETS,
    DEFAULT_TARGET_WEIGHTS,
    DRIFT_THRESHOLD
)


class TechnicalFeatureEngine:
    """
    Computes mathematical and technical features from raw/scaled price series.
    """

    def __init__(self, target_weights: Dict[str, float] = None, drift_threshold: float = DRIFT_THRESHOLD):
        self.target_weights = target_weights or DEFAULT_TARGET_WEIGHTS
        self.drift_threshold = drift_threshold

    def compute_asset_technical_indicators(self, df: pd.DataFrame, asset_symbol: str) -> pd.DataFrame:
        """
        Calculates multi-horizon returns, rolling volatility, and momentum for a single asset.
        """
        df = df.copy()
        price_col = f"{asset_symbol}_close_raw" if f"{asset_symbol}_close_raw" in df.columns else f"{asset_symbol}_close"

        if price_col not in df.columns:
            return df

        # Daily Return
        ret_1d = df[price_col].pct_change().fillna(0)
        df[f"{asset_symbol}_return_1d"] = ret_1d

        # Multi-horizon returns
        df[f"{asset_symbol}_return_5d"] = df[price_col].pct_change(5).fillna(0)
        df[f"{asset_symbol}_return_10d"] = df[price_col].pct_change(10).fillna(0)
        df[f"{asset_symbol}_return_20d"] = df[price_col].pct_change(20).fillna(0)

        # 30-Day Rolling Annualized Volatility (assuming 365 days for crypto, 252 for assets, using 365 daily steps)
        df[f"{asset_symbol}_volatility_30d"] = (ret_1d.rolling(30).std() * np.sqrt(365)).bfill()

        # 20-Day Momentum Oscillator
        df[f"{asset_symbol}_momentum"] = (df[price_col] / df[price_col].shift(20) - 1.0).fillna(0)

        return df

    def compute_portfolio_drift_and_targets(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Simulates un-rebalanced price-weighted drift over time and calculates:
        - `drift_from_target` per asset
        - `max_drift` across the portfolio
        - `should_rebalance` binary classification target (|drift| > drift_threshold)
        - `target_delta_{asset}` continuous regression targets
        """
        df = df.copy()
        
        # Calculate daily asset price indexes normalized to initial target weights
        price_cols = {}
        for asset in self.target_weights.keys():
            col = f"{asset}_close_raw" if f"{asset}_close_raw" in df.columns else f"{asset}_close"
            if col in df.columns:
                price_cols[asset] = col

        # Track un-rebalanced drift
        # Start at day 0 with target weights
        n_days = len(df)
        asset_names = list(price_cols.keys())
        
        # Relative price growth matrix
        price_matrix = np.zeros((n_days, len(asset_names)))
        for idx, asset in enumerate(asset_names):
            col = price_cols[asset]
            base_p = df[col].iloc[0] if df[col].iloc[0] != 0 else 1.0
            price_matrix[:, idx] = df[col].values / base_p

        # Dynamic simulation of rolling weights with periodic 90-day reset to keep drift dynamic and realistic
        weights_sim = np.zeros((n_days, len(asset_names)))
        initial_weights = np.array([self.target_weights[a] for a in asset_names])
        current_holding = initial_weights.copy()

        for t in range(n_days):
            if t > 0:
                # Value change from previous day
                ret_vector = (price_matrix[t, :] / np.maximum(price_matrix[t - 1, :], 1e-8))
                current_holding = current_holding * ret_vector
                # Normalize to sum 1
                total_val = np.sum(current_holding)
                if total_val > 0:
                    current_holding = current_holding / total_val

            weights_sim[t, :] = current_holding
            
            # Periodic rebalance reset in background simulation if drift is extreme
            max_drift_val = np.max(np.abs(current_holding - initial_weights))
            if max_drift_val > 0.15:
                # Soft rebalance back to baseline to prevent single asset taking 99% in long backtests
                current_holding = 0.5 * current_holding + 0.5 * initial_weights

        # Populate DataFrame columns
        max_drift_series = np.zeros(n_days)
        for idx, asset in enumerate(asset_names):
            target_w = self.target_weights[asset]
            sim_w = weights_sim[:, idx]
            drift = sim_w - target_w
            df[f"{asset}_current_weight"] = sim_w
            df[f"{asset}_drift_from_target"] = drift
            df[f"{asset}_target_delta"] = -drift  # Delta needed to return to target

        # Aggregate portfolio max drift
        all_drifts = np.abs(weights_sim - initial_weights)
        df["max_drift_from_target"] = np.max(all_drifts, axis=1)
        df["should_rebalance"] = (df["max_drift_from_target"] > self.drift_threshold).astype(int)

        # BTC technical features as primary market benchmarks
        if "BTC_volatility_30d" in df.columns:
            df["volatility_30d"] = df["BTC_volatility_30d"]
        if "BTC_momentum" in df.columns:
            df["momentum"] = df["BTC_momentum"]

        return df

    def compute_macro_and_earnings_event_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Engineers calendar-based features for high-impact macro dates:
        - FOMC Rate Decision / Rate Cut event windows (±2 days)
        - Days countdown to next FOMC Rate Decision
        - Earnings Season peak windows (Quarterly Big Tech / SPY Earnings Calls)
        - Major market catalysts (Rate hikes/cuts, Halvings, ETF approvals, CPI shocks)
        """
        from config.settings import MACRO_CALENDAR_EVENTS
        df = df.copy()
        
        fomc_dates = pd.to_datetime(MACRO_CALENDAR_EVENTS.get("FOMC_DATES", []))
        catalysts = MACRO_CALENDAR_EVENTS.get("MARKET_CATALYSTS", {})
        
        dates_dt = pd.to_datetime(df["date"])
        n_rows = len(df)
        
        is_fomc_window = np.zeros(n_rows, dtype=int)
        days_to_fomc = np.full(n_rows, 99.0)
        is_earnings_season = np.zeros(n_rows, dtype=int)
        is_catalyst = np.zeros(n_rows, dtype=int)
        catalyst_desc = ["None"] * n_rows
        
        for i, curr_d in enumerate(dates_dt):
            # 1. FOMC Proximity & Window (±2 days)
            diffs = (fomc_dates - curr_d).days
            min_abs_diff = np.min(np.abs(diffs)) if len(diffs) > 0 else 99
            if min_abs_diff <= 2:
                is_fomc_window[i] = 1
            
            # Future FOMC countdown
            future_diffs = diffs[diffs >= 0]
            if len(future_diffs) > 0:
                days_to_fomc[i] = float(np.min(future_diffs))
            else:
                days_to_fomc[i] = 30.0

            # 2. Earnings Season Window (Months: Jan-Feb, Apr-May, Jul-Aug, Oct-Nov)
            m = curr_d.month
            d = curr_d.day
            in_q1_earn = (m == 1 and d >= 15) or (m == 2)
            in_q2_earn = (m == 4 and d >= 15) or (m == 5)
            in_q3_earn = (m == 7 and d >= 15) or (m == 8)
            in_q4_earn = (m == 10 and d >= 15) or (m == 11)
            if in_q1_earn or in_q2_earn or in_q3_earn or in_q4_earn:
                is_earnings_season[i] = 1

            # 3. Market Catalyst Events
            date_str = curr_d.strftime("%Y-%m-%d")
            if date_str in catalysts:
                is_catalyst[i] = 1
                catalyst_desc[i] = catalysts[date_str]

        df["is_fomc_event_window"] = is_fomc_window
        df["days_to_next_fomc"] = days_to_fomc
        df["is_earnings_season"] = is_earnings_season
        df["is_macro_catalyst_day"] = is_catalyst
        df["macro_catalyst_name"] = catalyst_desc

        return df

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Applies full technical and macro-event feature engineering across all portfolio assets.
        """
        print("[*] Generating technical features across all portfolio assets...")
        for asset in TRADABLE_ASSETS:
            df = self.compute_asset_technical_indicators(df, asset)

        df = self.compute_portfolio_drift_and_targets(df)
        print("[*] Generating event-driven features (FOMC Rate Cuts, Earnings Calls, Catalysts)...")
        df = self.compute_macro_and_earnings_event_features(df)
        return df


if __name__ == "__main__":
    from src.data_collection.data_pipeline import run_full_data_pipeline
    from src.data_preparation.preprocessor import DataPreprocessor

    raw_df = run_full_data_pipeline()
    prep = DataPreprocessor()
    clean_df = prep.run_preprocessing_pipeline(raw_df)
    fe = TechnicalFeatureEngine()
    featured_df = fe.transform(clean_df)
    print(featured_df[["date", "BTC_volatility_30d", "max_drift_from_target", "should_rebalance"]].head(10))
