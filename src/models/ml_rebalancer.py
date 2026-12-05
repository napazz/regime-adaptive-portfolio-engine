"""
Layer 1 Machine Learning Rebalancer Model (Section 7.2).
Trains:
1. Binary Classifier predicting `should_rebalance` based on technical features, on-chain Smart Money Score, and macro indicators.
2. Multi-Target Regressor predicting optimal portfolio weight delta adjustments.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from config.settings import DEFAULT_TARGET_WEIGHTS, TRADABLE_ASSETS


class MLRebalancerModel:
    """
    Supervised learning model for intelligent portfolio rebalancing decisions.
    """

    def __init__(self, target_weights: Dict[str, float] = None):
        self.target_weights = target_weights or DEFAULT_TARGET_WEIGHTS
        self.tradable_assets = list(self.target_weights.keys())
        self.classifier: Optional[GradientBoostingClassifier] = None
        self.regressor: Optional[MultiOutputRegressor] = None
        self.feature_columns: List[str] = []
        self.metrics: Dict[str, float] = {}

    def prepare_feature_matrix(self, df: pd.DataFrame, is_train: bool = True) -> Tuple[np.ndarray, Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Extracts feature matrix X, classification target y_clf, and regression targets y_reg.
        """
        # Select informative features
        candidate_cols = [
            "smart_money_score",
            "smart_money_score_roc_5d",
            "volatility_30d",
            "momentum",
            "max_drift_from_target",
            "is_fomc_event_window",
            "days_to_next_fomc",
            "is_earnings_season",
            "is_macro_catalyst_day",
            "VIX_close_scaled",
            "DXY_close_scaled",
            "fed_funds_rate_scaled",
            "treasury_10y_yield_scaled"
        ]

        # Add asset-specific drift columns
        for a in self.tradable_assets:
            candidate_cols.append(f"{a}_drift_from_target")
            candidate_cols.append(f"{a}_return_5d")

        valid_cols = [c for c in candidate_cols if c in df.columns]
        if is_train:
            self.feature_columns = valid_cols

        X = df[self.feature_columns].fillna(0).values

        y_clf = None
        y_reg = None

        if "should_rebalance" in df.columns:
            y_clf = df["should_rebalance"].values

        delta_cols = [f"{a}_target_delta" for a in self.tradable_assets if f"{a}_target_delta" in df.columns]
        if len(delta_cols) == len(self.tradable_assets):
            y_reg = df[delta_cols].values

        return X, y_clf, y_reg

    def train(self, train_df: pd.DataFrame) -> Dict[str, float]:
        """
        Trains the classifier and regressor on historical training data.
        """
        print("[*] Training Layer 1 ML Rebalancer (Classifier + Multi-Target Regressor)...")
        X_train, y_clf_train, y_reg_train = self.prepare_feature_matrix(train_df, is_train=True)

        if y_clf_train is None or len(y_clf_train) == 0:
            raise ValueError("Training dataset lacks `should_rebalance` target column.")

        # Train Classifier
        self.classifier = GradientBoostingClassifier(
            n_estimators=120,
            learning_rate=0.05,
            max_depth=4,
            random_state=42
        )
        self.classifier.fit(X_train, y_clf_train)

        # Train Regressor for target weight adjustments
        if y_reg_train is not None and len(y_reg_train) > 0:
            base_reg = GradientBoostingRegressor(n_estimators=80, max_depth=3, random_state=42)
            self.regressor = MultiOutputRegressor(base_reg)
            self.regressor.fit(X_train, y_reg_train)

        # In-sample metrics
        train_preds = self.classifier.predict(X_train)
        self.metrics = {
            "train_accuracy": float(accuracy_score(y_clf_train, train_preds)),
            "train_f1": float(f1_score(y_clf_train, train_preds, zero_division=0))
        }
        print(f"[+] Layer 1 ML Model Trained: Train Accuracy = {self.metrics['train_accuracy']:.2%}")
        return self.metrics

    def evaluate(self, test_df: pd.DataFrame) -> Dict[str, float]:
        """
        Evaluates classifier performance on unseen test data.
        """
        if self.classifier is None:
            raise RuntimeError("Model is not trained yet.")

        X_test, y_clf_test, _ = self.prepare_feature_matrix(test_df, is_train=False)
        if y_clf_test is None or len(y_clf_test) == 0:
            return {}

        preds = self.classifier.predict(X_test)
        probs = self.classifier.predict_proba(X_test)[:, 1]

        eval_metrics = {
            "test_accuracy": float(accuracy_score(y_clf_test, preds)),
            "test_precision": float(precision_score(y_clf_test, preds, zero_division=0)),
            "test_recall": float(recall_score(y_clf_test, preds, zero_division=0)),
            "test_f1": float(f1_score(y_clf_test, preds, zero_division=0))
        }
        print(f"[+] Layer 1 ML Model Test Accuracy: {eval_metrics['test_accuracy']:.2%} (Target >= 65%)")
        return eval_metrics

    def predict_rebalance(self, feature_row: pd.Series, current_weights: Dict[str, float]) -> Tuple[bool, Dict[str, float], float]:
        """
        Infers whether to rebalance and calculates new target portfolio weights.
        Returns: (should_rebalance, new_weights, rebalance_probability)
        """
        if self.classifier is None:
            # Fallback to threshold
            return False, current_weights, 0.0

        # Construct single sample feature vector
        feat_dict = feature_row.to_dict()
        X_vec = np.array([[feat_dict.get(col, 0.0) for col in self.feature_columns]])

        prob = float(self.classifier.predict_proba(X_vec)[0, 1])
        should_rebal = bool(prob > 0.50)

        new_weights = current_weights.copy()
        if should_rebal:
            if self.regressor is not None:
                deltas = self.regressor.predict(X_vec)[0]
                temp_weights = {}
                for idx, asset in enumerate(self.tradable_assets):
                    temp_weights[asset] = max(0.01, current_weights.get(asset, 0.0) + deltas[idx])
                # Normalize
                tot = sum(temp_weights.values())
                new_weights = {k: v / tot for k, v in temp_weights.items()}
            else:
                new_weights = self.target_weights.copy()

        return should_rebal, new_weights, prob
