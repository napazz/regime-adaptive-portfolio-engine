"""
Layer 3: Regime-Adaptive Strategy Switching Module.
Performs:
1. Fits a 4-component Gaussian Mixture Model (GMM) on volatility, momentum, and Layer 1's Smart Money Score.
2. Centroid inspection & semantic label mapping (Bull Market, Bear Market, Sideways, Crisis).
3. Dynamic Strategy Router assigning optimal execution per regime:
   - Bull Market -> ML-Driven Strategy (Aggressive)
   - Bear Market -> Threshold-Based Strategy (Conservative)
   - Sideways -> Time-Based Strategy (Monthly)
   - Crisis -> Defensive ML Strategy (Tight Drift 2.5%)
4. Handles static vs rolling refit options.
5. Degraded mode fallback: If on-chain data is stale or unavailable, routes safely to Threshold-Based strategy.
"""

import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture
from typing import Dict, Tuple, List, Any, Optional


class Layer3RegimeSwitchingEngine:
    """
    Classifies macroeconomic/market regimes and dynamically routes portfolio rebalancing strategies.
    """

    SEMANTIC_REGIMES = ["Bull Market", "Bear Market", "Sideways", "Crisis"]

    def __init__(self, n_components: int = 4, random_state: int = 42):
        self.n_components = n_components
        self.random_state = random_state
        self.gmm_model: Optional[GaussianMixture] = None
        self.cluster_to_regime_map: Dict[int, str] = {}
        self.df_with_regimes: Optional[pd.DataFrame] = None
        self.feature_cols = ["volatility_30d", "momentum", "smart_money_score"]

    def _assign_semantic_labels_from_centroids(self, centroids: np.ndarray) -> Dict[int, str]:
        """
        Inspects GMM cluster centroids across [volatility_30d, momentum, smart_money_score]
        and assigns semantic labels rigorously based on quantitative characteristics:
        - Crisis: Highest volatility + lowest/negative smart money score
        - Bull: Highest positive momentum + positive smart money score
        - Bear: Negative momentum + elevated volatility
        - Sideways: Lowest volatility + near-zero momentum
        """
        label_map = {}
        remaining_clusters = list(range(self.n_components))

        # 1. Identify Crisis: Highest volatility
        crisis_cluster = max(remaining_clusters, key=lambda i: centroids[i, 0] - centroids[i, 2])
        label_map[crisis_cluster] = "Crisis"
        remaining_clusters.remove(crisis_cluster)

        # 2. Identify Bull: Highest momentum & positive smart money score
        bull_cluster = max(remaining_clusters, key=lambda i: centroids[i, 1] + centroids[i, 2])
        label_map[bull_cluster] = "Bull Market"
        remaining_clusters.remove(bull_cluster)

        # 3. Identify Bear: Lowest momentum
        bear_cluster = min(remaining_clusters, key=lambda i: centroids[i, 1])
        label_map[bear_cluster] = "Bear Market"
        remaining_clusters.remove(bear_cluster)

        # 4. Remaining cluster is Sideways
        sideways_cluster = remaining_clusters[0]
        label_map[sideways_cluster] = "Sideways"

        self.cluster_to_regime_map = label_map
        print(f"[+] Layer 3 GMM Cluster Semantic Centroid Mapping: {label_map}")
        for c_idx, r_label in label_map.items():
            print(f"    Cluster {c_idx} -> {r_label} (Vol={centroids[c_idx,0]:.2f}, Mom={centroids[c_idx,1]:.2f}, SM={centroids[c_idx,2]:.2f})")
        return label_map

    def fit_gmm(self, train_df: pd.DataFrame) -> "Layer3RegimeSwitchingEngine":
        """
        Fits GMM on training features (volatility_30d, momentum, Layer 1 smart_money_score).
        """
        X = train_df[self.feature_cols].fillna(0).values
        self.gmm_model = GaussianMixture(
            n_components=self.n_components,
            covariance_type="full",
            random_state=self.random_state,
            max_iter=200
        )
        self.gmm_model.fit(X)
        self._assign_semantic_labels_from_centroids(self.gmm_model.means_)
        return self

    def predict_regimes(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Infers regime labels and posterior probabilities for the entire dataset.
        """
        if self.gmm_model is None:
            raise RuntimeError("Layer 3 GMM model is not fitted.")

        df = df.copy()
        X = df[self.feature_cols].fillna(0).values

        # Predict cluster indices and posterior probabilities
        cluster_preds = self.gmm_model.predict(X)
        posteriors = self.gmm_model.predict_proba(X)

        # Map cluster indices to semantic names
        regime_labels = [self.cluster_to_regime_map.get(c, "Sideways") for c in cluster_preds]
        df["regime"] = regime_labels
        df["regime_cluster_id"] = cluster_preds

        # Store posterior probability for each named regime
        for c_idx, r_name in self.cluster_to_regime_map.items():
            col_name = f"prob_regime_{r_name.lower().replace(' ', '_')}"
            df[col_name] = posteriors[:, c_idx]

        self.df_with_regimes = df
        return df

    def route_strategy(self, current_regime: str, is_degraded: bool = False) -> str:
        """
        Routes execution to the designated rebalancing strategy per regime.
        If is_degraded=True (e.g. on-chain feed unavailable), falls back safely to 'Threshold-Based'.
        """
        if is_degraded:
            return "Threshold-Based"

        strategy_matrix = {
            "Bull Market": "ML-Driven",
            "Bear Market": "Threshold-Based",
            "Sideways": "Time-Based",
            "Crisis": "Defensive-ML"
        }
        return strategy_matrix.get(current_regime, "Threshold-Based")

    def get_regime(self, date_str: str) -> str:
        """
        Callable API: returns the regime label for a given date.
        """
        if self.df_with_regimes is None:
            raise RuntimeError("Layer 3 engine has not predicted regimes yet.")
        match = self.df_with_regimes[self.df_with_regimes["date"] == date_str]
        if not match.empty:
            return str(match["regime"].iloc[0])
        return "Sideways"

    def get_regime_probabilities(self, date_str: str) -> Dict[str, float]:
        """
        Callable API: returns posterior probabilities for all regimes on a given date.
        """
        if self.df_with_regimes is None:
            raise RuntimeError("Layer 3 engine has not predicted regimes yet.")
        match = self.df_with_regimes[self.df_with_regimes["date"] == date_str]
        if not match.empty:
            row = match.iloc[0]
            return {
                "Bull Market": float(row.get("prob_regime_bull_market", 0.25)),
                "Bear Market": float(row.get("prob_regime_bear_market", 0.25)),
                "Sideways": float(row.get("prob_regime_sideways", 0.25)),
                "Crisis": float(row.get("prob_regime_crisis", 0.25))
            }
        return {"Bull Market": 0.25, "Bear Market": 0.25, "Sideways": 0.25, "Crisis": 0.25}

    def fit_transform(self, df: pd.DataFrame, train_split_date: str = "2023-12-31") -> pd.DataFrame:
        """
        Fits on training portion and transforms full DataFrame.
        """
        print("[*] Executing Layer 3: Regime-Adaptive Strategy Switching Pipeline...")
        train_df = df[pd.to_datetime(df["date"]) <= pd.to_datetime(train_split_date)]
        self.fit_gmm(train_df)
        return self.predict_regimes(df)


if __name__ == "__main__":
    from src.data_collection.data_pipeline import run_full_data_pipeline
    from src.data_preparation.preprocessor import DataPreprocessor
    from src.feature_engineering.technical_features import TechnicalFeatureEngine
    from src.layers.layer1_smart_money import Layer1SmartMoneyEngine

    raw_df = run_full_data_pipeline()
    clean_df = DataPreprocessor().run_preprocessing_pipeline(raw_df)
    feat_df = TechnicalFeatureEngine().transform(clean_df)
    l1_df = Layer1SmartMoneyEngine().fit_transform(feat_df)
    l3 = Layer3RegimeSwitchingEngine()
    l3_df = l3.fit_transform(l1_df)
    print(l3_df[["date", "regime", "prob_regime_crisis"]].tail(10))
