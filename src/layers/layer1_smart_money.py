"""
Layer 1: On-Chain Smart Money Signal Foundation.
Performs:
1. Step A: On-chain wallet clustering / transaction volume segmentation (Whale vs Retail) via K-Means.
2. Step B: Objective weighting via Random Forest feature importance predicting forward returns (w1..w4 normalized).
3. Step C: Composite Smart Money Score calculation (range roughly -1.0 to +1.0).
4. Crash validation checks (FTX collapse, COVID-19 crash).
5. Provides callable `get_smart_money_score(date)`.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from typing import Tuple, Dict, Any


class Layer1SmartMoneyEngine:
    """
    Computes the on-chain Smart Money composite score from wallet flows, SOPR, and network health.
    """

    def __init__(self):
        self.weights: Dict[str, float] = {}
        self.kmeans_model: KMeans = None
        self.rf_model: RandomForestRegressor = None
        self.scaler = StandardScaler()
        self.df_with_scores: pd.DataFrame = None

    def segment_wallets_kmeans(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Step A: Wallet clustering / transaction volume segmentation.
        Uses large transaction volume and active address metrics to cluster network activity
        into Whale vs Retail regimes.
        """
        df = df.copy()
        clustering_features = []
        
        for col in ["large_tx_volume", "active_addresses", "exchange_inflow"]:
            if col in df.columns:
                clustering_features.append(col)

        if len(clustering_features) >= 2:
            X = df[clustering_features].fillna(0).values
            X_scaled = self.scaler.fit_transform(X)
            self.kmeans_model = KMeans(n_clusters=2, random_state=42, n_init=10)
            cluster_labels = self.kmeans_model.fit_predict(X_scaled)
            
            # Identify which cluster corresponds to higher volume (Whales)
            centroids = self.kmeans_model.cluster_centers_
            whale_cluster = np.argmax(centroids[:, 0])  # higher large tx volume
            df["is_whale_dominant_activity"] = (cluster_labels == whale_cluster).astype(int)
        else:
            df["is_whale_dominant_activity"] = 0

        return df

    def derive_feature_importance_weights(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Step B: Fits an initial baseline Random Forest predicting forward returns
        to derive objective feature importance weights for the composite formula.
        """
        df = df.copy()
        target_col = "BTC_return_1d_forward"
        
        # Calculate 1-day forward return for BTC
        btc_price_col = "BTC_close_raw" if "BTC_close_raw" in df.columns else "BTC_close"
        if btc_price_col in df.columns:
            df[target_col] = df[btc_price_col].pct_change().shift(-1).fillna(0)
        else:
            df[target_col] = 0.0

        feature_cols = [
            "exchange_outflow",
            "whale_accumulation_rate",
            "sopr",
            "active_addresses"
        ]

        # Check existing columns
        valid_cols = [c for c in feature_cols if c in df.columns]
        if not valid_cols:
            # Default balanced weights
            self.weights = {"exchange_outflow": 0.25, "whale_accumulation_rate": 0.35, "sopr": 0.25, "active_addresses": 0.15}
            return self.weights

        X = df[valid_cols].fillna(0).values
        y = df[target_col].values

        self.rf_model = RandomForestRegressor(n_estimators=100, max_depth=4, random_state=42)
        self.rf_model.fit(X, y)

        raw_importances = self.rf_model.feature_importances_
        # Normalize weights to sum to 1.0
        total_imp = np.sum(raw_importances)
        if total_imp > 0:
            norm_importances = raw_importances / total_imp
        else:
            norm_importances = np.ones(len(valid_cols)) / len(valid_cols)

        self.weights = {col: float(norm_importances[i]) for i, col in enumerate(valid_cols)}
        print(f"[+] Layer 1 derived Random Forest feature weights: {self.weights}")
        return self.weights

    def compute_composite_smart_money_score(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Step C: Calculates the composite Smart Money Score:
        Score = w1 * z(Exchange Outflow) + w2 * Whale Accumulation Rate + w3 * z(SOPR Dev) + w4 * z(Active Address Growth)
        Normalized to [-1.0, +1.0] range.
        """
        df = df.copy()
        
        if not self.weights:
            self.derive_feature_importance_weights(df)

        # 1. zscore(Exchange Outflow)
        if "exchange_outflow" in df.columns:
            outflow_mean = df["exchange_outflow"].mean()
            outflow_std = df["exchange_outflow"].std()
            z_outflow = (df["exchange_outflow"] - outflow_mean) / (outflow_std if outflow_std > 0 else 1.0)
        else:
            z_outflow = pd.Series(0.0, index=df.index)

        # 2. Whale Accumulation Rate
        if "whale_accumulation_rate" in df.columns:
            whale_acc = df["whale_accumulation_rate"]
        else:
            whale_acc = pd.Series(0.0, index=df.index)

        # 3. zscore(SOPR Deviation from 1.0)
        if "sopr" in df.columns:
            sopr_dev = df["sopr"] - 1.0
            sopr_std = sopr_dev.std()
            z_sopr = sopr_dev / (sopr_std if sopr_std > 0 else 1.0)
        else:
            z_sopr = pd.Series(0.0, index=df.index)

        # 4. zscore(Active Address Growth)
        if "active_addresses" in df.columns:
            addr_growth = df["active_addresses"].pct_change(7).fillna(0)
            addr_std = addr_growth.std()
            z_addr = addr_growth / (addr_std if addr_std > 0 else 1.0)
        else:
            z_addr = pd.Series(0.0, index=df.index)

        w1 = self.weights.get("exchange_outflow", 0.25)
        w2 = self.weights.get("whale_accumulation_rate", 0.35)
        w3 = self.weights.get("sopr", 0.25)
        w4 = self.weights.get("active_addresses", 0.15)

        raw_score = (
            w1 * z_outflow +
            w2 * (whale_acc * 5.0) +
            w3 * z_sopr +
            w4 * z_addr
        )

        # Apply hyperbolic tangent to smoothly bound the composite score between -1.0 and +1.0
        smart_money_score = np.tanh(raw_score / 2.0)
        df["smart_money_score"] = smart_money_score

        # Rate of change of smart money score (5-day slope)
        df["smart_money_score_roc_5d"] = df["smart_money_score"].diff(5).fillna(0) / 5.0

        self.df_with_scores = df
        return df

    def validate_historical_crashes(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validates whether the smart money score plummeted into negative territory before/during key crashes.
        """
        df_val = df.copy()
        df_val["date_dt"] = pd.to_datetime(df_val["date"])

        # FTX Crash check (2022-11-01 to 2022-11-15)
        ftx_period = df_val[(df_val["date_dt"] >= "2022-11-01") & (df_val["date_dt"] <= "2022-11-15")]
        ftx_min_score = ftx_period["smart_money_score"].min() if not ftx_period.empty else 0.0

        # COVID Crash check (2020-03-01 to 2020-03-20)
        covid_period = df_val[(df_val["date_dt"] >= "2020-03-01") & (df_val["date_dt"] <= "2020-03-20")]
        covid_min_score = covid_period["smart_money_score"].min() if not covid_period.empty else 0.0

        results = {
            "ftx_min_score": float(ftx_min_score),
            "covid_min_score": float(covid_min_score),
            "ftx_negative_confirmed": bool(ftx_min_score < -0.20),
            "covid_negative_confirmed": bool(covid_min_score < -0.20)
        }
        print(f"[+] Layer 1 Crash Validation: FTX Min Score={ftx_min_score:.3f}, COVID Min Score={covid_min_score:.3f}")
        return results

    def get_smart_money_score(self, date_str: str) -> float:
        """
        Callable API: returns the composite Smart Money Score for a given date.
        """
        if self.df_with_scores is None:
            raise RuntimeError("Layer 1 engine has not processed dataset yet.")
        match = self.df_with_scores[self.df_with_scores["date"] == date_str]
        if not match.empty:
            return float(match["smart_money_score"].iloc[0])
        return 0.0

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Executes full Layer 1 pipeline and attaches `smart_money_score` to the DataFrame.
        """
        print("[*] Executing Layer 1: On-Chain Smart Money Signal Pipeline...")
        df_clustered = self.segment_wallets_kmeans(df)
        df_scored = self.compute_composite_smart_money_score(df_clustered)
        self.validate_historical_crashes(df_scored)
        return df_scored


if __name__ == "__main__":
    from src.data_collection.data_pipeline import run_full_data_pipeline
    from src.data_preparation.preprocessor import DataPreprocessor
    from src.feature_engineering.technical_features import TechnicalFeatureEngine

    raw_df = run_full_data_pipeline()
    clean_df = DataPreprocessor().run_preprocessing_pipeline(raw_df)
    feat_df = TechnicalFeatureEngine().transform(clean_df)
    l1 = Layer1SmartMoneyEngine()
    l1_df = l1.fit_transform(feat_df)
    print(l1_df[["date", "smart_money_score", "smart_money_score_roc_5d"]].tail(10))
