"""
Ablation and Empirical Validation Engine (Sections 8.3 & 8.4).
Directly addresses Research Question Q2:
1. Q2 Validation: Price-Only vs Price + On-Chain + Macro Feature Models.
2. Composite Score Validation: Composite Smart Money Score vs Raw SOPR Alone vs Raw Exchange Inflow Alone.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score


class AblationStudyEngine:
    """
    Conducts controlled ablation experiments to isolate the value of on-chain signals.
    """

    def __init__(self, train_df: pd.DataFrame, test_df: pd.DataFrame):
        self.train_df = train_df.copy()
        self.test_df = test_df.copy()

    def _train_and_evaluate_subset(self, feature_cols: List[str]) -> Dict[str, float]:
        """
        Helper to train a GradientBoostingClassifier on a specific feature subset and evaluate on test set.
        """
        valid_cols = [c for c in feature_cols if c in self.train_df.columns and c in self.test_df.columns]
        if not valid_cols:
            return {"accuracy": 0.50, "f1": 0.0}

        X_train = self.train_df[valid_cols].fillna(0).values
        y_train = self.train_df["should_rebalance"].values

        X_test = self.test_df[valid_cols].fillna(0).values
        y_test = self.test_df["should_rebalance"].values

        clf = GradientBoostingClassifier(n_estimators=100, max_depth=3, random_state=42)
        clf.fit(X_train, y_train)

        preds = clf.predict(X_test)
        return {
            "accuracy": float(accuracy_score(y_test, preds)),
            "precision": float(precision_score(y_test, preds, zero_division=0)),
            "recall": float(recall_score(y_test, preds, zero_division=0)),
            "f1": float(f1_score(y_test, preds, zero_division=0))
        }

    def run_q2_feature_ablation(self) -> pd.DataFrame:
        """
        Section 8.3: Compares Price-Only model vs Full (Price + On-Chain + Macro) model.
        """
        price_features = [
            "volatility_30d", "momentum", "max_drift_from_target",
            "BTC_return_5d", "ETH_return_5d", "SPY_return_5d", "GLD_return_5d"
        ]

        onchain_macro_features = [
            "smart_money_score", "smart_money_score_roc_5d",
            "VIX_close_scaled", "DXY_close_scaled",
            "fed_funds_rate_scaled", "treasury_10y_yield_scaled"
        ]

        full_features = price_features + onchain_macro_features

        print("[*] Running Q2 Feature Ablation Study...")
        res_price_only = self._train_and_evaluate_subset(price_features)
        res_full = self._train_and_evaluate_subset(full_features)

        df_res = pd.DataFrame([
            {
                "Model Variant": "Price Features Only",
                "Accuracy": f"{res_price_only['accuracy']:.2%}",
                "F1 Score": f"{res_price_only['f1']:.3f}",
                "Precision": f"{res_price_only['precision']:.3f}",
                "Recall": f"{res_price_only['recall']:.3f}"
            },
            {
                "Model Variant": "Full (Price + On-Chain + Macro)",
                "Accuracy": f"{res_full['accuracy']:.2%}",
                "F1 Score": f"{res_full['f1']:.3f}",
                "Precision": f"{res_full['precision']:.3f}",
                "Recall": f"{res_full['recall']:.3f}"
            }
        ])
        return df_res

    def run_layer1_composite_ablation(self) -> pd.DataFrame:
        """
        Section 8.4: Tests whether the composite score outperforms raw SOPR or raw Exchange Inflow alone.
        """
        base_features = ["volatility_30d", "momentum", "max_drift_from_target"]

        # Variant A: Composite Smart Money Score
        feats_composite = base_features + ["smart_money_score", "smart_money_score_roc_5d"]

        # Variant B: Raw SOPR alone
        feats_sopr = base_features + ["sopr"]

        # Variant C: Raw Exchange Inflow alone
        feats_inflow = base_features + ["exchange_inflow"]

        print("[*] Running Layer 1 Composite vs Raw Ingredients Ablation Study...")
        res_comp = self._train_and_evaluate_subset(feats_composite)
        res_sopr = self._train_and_evaluate_subset(feats_sopr)
        res_flow = self._train_and_evaluate_subset(feats_inflow)

        df_res = pd.DataFrame([
            {
                "On-Chain Signal Representation": "Composite Smart Money Score (Clustered & RF-Weighted)",
                "Accuracy": f"{res_comp['accuracy']:.2%}",
                "F1 Score": f"{res_comp['f1']:.3f}"
            },
            {
                "On-Chain Signal Representation": "Raw SOPR Alone",
                "Accuracy": f"{res_sopr['accuracy']:.2%}",
                "F1 Score": f"{res_sopr['f1']:.3f}"
            },
            {
                "On-Chain Signal Representation": "Raw Exchange Inflow Alone",
                "Accuracy": f"{res_flow['accuracy']:.2%}",
                "F1 Score": f"{res_flow['f1']:.3f}"
            }
        ])
        return df_res
