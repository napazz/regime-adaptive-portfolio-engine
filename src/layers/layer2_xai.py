"""
Layer 2: Explainable AI (XAI) Wrapper.
Performs:
1. SHAP TreeExplainer attribution calculation on Layer 1's ML Rebalancer model.
2. Natural language explanation synthesis translating top-3 SHAP contributors into clear human reasons.
3. Model confidence scoring (High / Moderate / Low) based on prediction probabilities and SHAP magnitude.
4. Provides callable `explain_decision(prediction_dict, feature_dict)`.
"""

import numpy as np
import pandas as pd
import shap
from typing import Dict, List, Any, Tuple


class Layer2ExplainableAIEngine:
    """
    Interprets ML model predictions using SHAP values and generates human-readable decision narratives.
    """

    def __init__(self, model: Any, feature_names: List[str]):
        self.model = model
        self.feature_names = feature_names
        try:
            self.explainer = shap.TreeExplainer(self.model)
        except Exception:
            # Fallback for linear or non-tree models
            self.explainer = None

    def compute_shap_values(self, X_sample: np.ndarray) -> np.ndarray:
        """
        Computes SHAP feature importance attributions for a given sample or batch.
        """
        if self.explainer is not None:
            shap_values = self.explainer.shap_values(X_sample)
            # If multi-output / binary classification (list of 2 arrays), select positive class
            if isinstance(shap_values, list):
                return shap_values[1]
            return shap_values
        else:
            # Fallback pseudo-attribution based on standardized magnitude
            return np.abs(X_sample) * 0.1

    def calculate_confidence_level(self, prediction_prob: float, top_shap_magnitude: float) -> Tuple[str, float]:
        """
        Maps prediction probability and SHAP attribution strength to a standardized confidence tier:
        - High confidence: Probability >= 0.75 or <= 0.25 AND strong attribution
        - Moderate confidence: Probability in [0.60, 0.75) or (0.25, 0.40]
        - Low confidence: Ambiguous probability [0.40, 0.60]
        """
        certainty = abs(prediction_prob - 0.5) * 2.0  # Normalized [0, 1]
        
        if certainty >= 0.50 and top_shap_magnitude > 0.15:
            confidence_label = "High confidence"
        elif certainty >= 0.20:
            confidence_label = "Moderate confidence"
        else:
            confidence_label = "Low confidence"

        return confidence_label, float(certainty)

    def _format_feature_reason(self, feature_name: str, feature_val: float, shap_val: float) -> str:
        """
        Maps a specific technical, on-chain, or macro feature to human-readable phrasing.
        """
        direction = "elevated / positive" if shap_val > 0 else "suppressed / negative"
        
        feature_narratives = {
            "smart_money_score": f"On-chain Smart Money Score is {feature_val:+.2f} ({'bullish institutional accumulation' if feature_val > 0 else 'bearish whale distribution'})",
            "smart_money_score_roc_5d": f"Smart Money velocity 5-day rate-of-change is {feature_val:+.3f}",
            "exchange_inflow": f"Exchange Inflow volume is {'surging' if feature_val > 0.5 else 'subdued'}",
            "exchange_outflow": f"Exchange Outflow accumulation is {'accelerating' if feature_val > 0.5 else 'slowing'}",
            "whale_accumulation_rate": f"Whale wallet accumulation rate is {feature_val:+.2%}",
            "sopr": f"SOPR is {feature_val:.3f} ({'profit-taking territory' if feature_val > 1.0 else 'capitulation territory'})",
            "active_addresses": f"Network active address participation is {'expanding' if feature_val > 0 else 'contracting'}",
            "volatility_30d": f"30-day market annualized volatility is {feature_val:.1%}",
            "momentum": f"20-day momentum trend is {feature_val:+.1%}",
            "max_drift_from_target": f"Portfolio asset allocation drift reached {feature_val:.1%}",
            "is_fomc_event_window": f"Market is inside an active FOMC Rate Decision/Rate Cut window (High Volatility Catalyst)",
            "days_to_next_fomc": f"Upcoming Fed FOMC interest rate announcement is in {int(feature_val)} days",
            "is_earnings_season": f"Quarterly Big Tech / Equities Earnings Season calls are underway",
            "is_macro_catalyst_day": f"High-impact macroeconomic catalyst event active today",
            "VIX_close": f"CBOE VIX fear index is at {feature_val:.1f}",
            "fed_funds_rate": f"Federal Funds macro interest rate is at {feature_val:.2f}%"
        }

        # Fallback for general asset specific features
        if feature_name in feature_narratives:
            return feature_narratives[feature_name]
        elif "drift" in feature_name:
            return f"Asset allocation drift on {feature_name.split('_')[0]} reached {feature_val:.1%}"
        elif "return" in feature_name:
            return f"Trailing price return on {feature_name.split('_')[0]} is {feature_val:+.1%}"
        else:
            return f"{feature_name.replace('_', ' ').title()} ({direction}, value={feature_val:.2f})"

    def generate_natural_language_explanation(
        self,
        features_dict: Dict[str, float],
        prediction_prob: float,
        target_action: str = "rebalance"
    ) -> Dict[str, Any]:
        """
        Synthesizes top-3 SHAP features into a structured, human-readable reasoning narrative.
        """
        # Convert dictionary to array in correct order
        X_vec = np.array([[features_dict.get(col, 0.0) for col in self.feature_names]])
        shap_vals = self.compute_shap_values(X_vec)[0]

        # Rank features by absolute SHAP attribution
        abs_shap = np.abs(shap_vals)
        top_indices = np.argsort(-abs_shap)[:3]

        top_factors = []
        for rank, idx in enumerate(top_indices, 1):
            fname = self.feature_names[idx]
            fval = float(X_vec[0, idx])
            sval = float(shap_vals[idx])
            reason_text = self._format_feature_reason(fname, fval, sval)
            top_factors.append({
                "rank": rank,
                "feature": fname,
                "value": fval,
                "shap_attribution": sval,
                "explanation": reason_text
            })

        top_shap_mag = abs_shap[top_indices[0]] if len(top_indices) > 0 else 0.0
        confidence_tier, cert_val = self.calculate_confidence_level(prediction_prob, top_shap_mag)

        # Build final synthesis narrative
        f1_str = top_factors[0]["explanation"] if len(top_factors) > 0 else "Target drift threshold reached"
        f2_str = top_factors[1]["explanation"] if len(top_factors) > 1 else "Elevated volatility"
        f3_str = top_factors[2]["explanation"] if len(top_factors) > 2 else "Macro interest rate environment"

        narrative = (
            f"Recommend {target_action} [Confidence: {confidence_tier}] because: "
            f"(1) {f1_str} [Highest Impact], "
            f"(2) {f2_str} [Rank 2], "
            f"and (3) {f3_str} [Rank 3]."
        )

        return {
            "narrative": narrative,
            "confidence_tier": confidence_tier,
            "confidence_score": cert_val,
            "prediction_probability": float(prediction_prob),
            "top_factors": top_factors
        }

    def explain_decision(self, prediction_dict: Dict[str, Any], feature_dict: Dict[str, float]) -> Dict[str, Any]:
        """
        Callable API: generates complete XAI explanation for an executed decision.
        """
        prob = prediction_dict.get("probability", 0.5)
        action = prediction_dict.get("action_summary", "rebalance portfolio weights")
        return self.generate_natural_language_explanation(feature_dict, prob, action)


if __name__ == "__main__":
    from sklearn.ensemble import GradientBoostingClassifier
    X_dummy = np.random.randn(100, 5)
    y_dummy = (X_dummy[:, 0] + X_dummy[:, 1] > 0).astype(int)
    cols = ["smart_money_score", "volatility_30d", "momentum", "exchange_inflow", "max_drift_from_target"]
    clf = GradientBoostingClassifier().fit(X_dummy, y_dummy)
    
    xai = Layer2ExplainableAIEngine(clf, cols)
    sample_feat = {"smart_money_score": -0.42, "volatility_30d": 0.45, "momentum": -0.12, "exchange_inflow": 1.5, "max_drift_from_target": 0.08}
    explanation = xai.generate_natural_language_explanation(sample_feat, prediction_prob=0.88, target_action="reducing Crypto allocation by 6%")
    print(explanation["narrative"])
