"""
Live System Execution & Fault-Tolerant Degraded Mode Handler (Section 10).
Manages:
- Real-time decision inference pipeline across all 4 layers.
- Degraded mode fallback: If on-chain feeds (Glassnode/Dune) fail or time out,
  the system safely routes to Threshold-Based strategy with an audit warning rather than failing silently or crashing.
"""

import time
import pandas as pd
from typing import Dict, Any, Optional
from config.settings import DEFAULT_TARGET_WEIGHTS
from src.layers.layer1_smart_money import Layer1SmartMoneyEngine
from src.layers.layer2_xai import Layer2ExplainableAIEngine
from src.layers.layer3_regime import Layer3RegimeSwitchingEngine
from src.layers.layer4_early_warning import Layer4EarlyWarningEngine
from src.models.ml_rebalancer import MLRebalancerModel


class LiveRebalancingSystem:
    """
    Production-grade inference and decision management system.
    """

    def __init__(
        self,
        l1_engine: Layer1SmartMoneyEngine,
        l2_engine: Layer2ExplainableAIEngine,
        l3_engine: Layer3RegimeSwitchingEngine,
        l4_engine: Layer4EarlyWarningEngine,
        ml_model: MLRebalancerModel,
        target_weights: Dict[str, float] = None
    ):
        self.l1 = l1_engine
        self.l2 = l2_engine
        self.l3 = l3_engine
        self.l4 = l4_engine
        self.ml_model = ml_model
        self.target_weights = target_weights or DEFAULT_TARGET_WEIGHTS

    def evaluate_live_step(
        self,
        current_date: str,
        feature_row: pd.Series,
        current_portfolio_weights: Dict[str, float],
        simulate_onchain_failure: bool = False
    ) -> Dict[str, Any]:
        """
        Executes real-time evaluation across the 4-layer stack.
        """
        is_degraded = False
        degraded_reason = ""

        # Check on-chain feed status
        if simulate_onchain_failure or "smart_money_score" not in feature_row or pd.isna(feature_row.get("smart_money_score")):
            is_degraded = True
            degraded_reason = "On-chain data feed unreachable or stale. Routing to Degraded Mode (Threshold-Based)."
            smart_money_score = 0.0
            current_regime = "Unknown (Degraded)"
            routed_strategy = "Threshold-Based"
        else:
            smart_money_score = float(feature_row["smart_money_score"])
            current_regime = str(feature_row.get("regime", self.l3.get_regime(current_date)))
            routed_strategy = self.l3.route_strategy(current_regime, is_degraded=False)

        # Layer 4: Early-Warning check
        early_warning = self.l4.check_early_warning(current_date, feature_row.to_dict()) if not is_degraded else {"alert": False, "severity": 0.0}

        # Decision Routing
        if early_warning.get("alert"):
            # Emergency defensive rebalance
            should_rebalance = True
            action_type = "EMERGENCY_DEFENSIVE_REBALANCE"
            # Tilt away from crypto into commodities/gold
            defensive_w = {k: v for k, v in self.target_weights.items()}
            defensive_w["GLD"] = defensive_w.get("GLD", 0.12) * 1.5
            defensive_w["BTC"] = defensive_w.get("BTC", 0.20) * 0.70
            tot = sum(defensive_w.values())
            new_target_weights = {k: v / tot for k, v in defensive_w.items()}
            prediction_prob = 0.95
        elif routed_strategy == "ML-Driven":
            should_rebalance, new_target_weights, prediction_prob = self.ml_model.predict_rebalance(feature_row, current_portfolio_weights)
            action_type = "ML_OPTIMAL_REBALANCE" if should_rebalance else "HOLD"
        else:
            # Threshold or Time based
            max_drift = max([abs(current_portfolio_weights.get(a, 0.0) - self.target_weights[a]) for a in self.target_weights])
            should_rebalance = max_drift > 0.05
            new_target_weights = self.target_weights.copy() if should_rebalance else current_portfolio_weights
            prediction_prob = 0.80 if should_rebalance else 0.20
            action_type = "THRESHOLD_REBALANCE" if should_rebalance else "HOLD"

        # Layer 2: Explainable AI Decision Narrative
        decision_info = {
            "probability": prediction_prob,
            "action_summary": f"executing {action_type} on {current_date}"
        }
        xai_result = self.l2.explain_decision(decision_info, feature_row.to_dict())

        return {
            "date": current_date,
            "is_degraded": is_degraded,
            "degraded_reason": degraded_reason,
            "regime": current_regime,
            "routed_strategy": routed_strategy,
            "smart_money_score": smart_money_score,
            "early_warning_alert": early_warning.get("alert", False),
            "should_rebalance": should_rebalance,
            "action_type": action_type,
            "target_weights": new_target_weights,
            "explanation": xai_result["narrative"],
            "confidence_tier": xai_result["confidence_tier"],
            "confidence_score": xai_result["confidence_score"]
        }
