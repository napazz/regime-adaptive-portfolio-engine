import os
"""
Layer 4: Early-Warning System (Enhanced with Forward Data Prediction).
Performs:
1. Multi-layer signal synthesis combining:
   - Reactive: Layer 1's Smart Money velocity (RoC) & Layer 3's posterior Crisis probability.
   - Proactive / Predictive (Option A + B): 5-day Forward Realized Volatility forecast and Forward Crisis Transition probability.
2. Emits proactive risk-mitigation alerts with natural-language rationale from Layer 2 XAI.
3. Evaluates advance warning lead times (in days) against historical crashes:
   - COVID-19 Crash (Feb-Mar 2020)
   - FTX Exchange Collapse (Nov 2022)
   - 2023 Fed Aggressive Rate Hike Shock
4. Provides callable `check_early_warning(date)`.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
from config.settings import (
    SMART_MONEY_ROC_THRESHOLD,
    CRISIS_PROBABILITY_THRESHOLD,
    HISTORICAL_CRISIS_EVENTS
)
from src.layers.layer2_xai import Layer2ExplainableAIEngine
from src.models.forward_risk_predictor import ForwardRiskPredictor


class Layer4EarlyWarningEngine:
    """
    Early-warning anomaly detection engine alerting on imminent market stress
    using both reactive multi-layer synthesis and forward machine-learning risk predictions.
    """

    def __init__(
        self,
        roc_threshold: float = SMART_MONEY_ROC_THRESHOLD,
        crisis_prob_threshold: float = CRISIS_PROBABILITY_THRESHOLD,
        xai_engine: Optional[Layer2ExplainableAIEngine] = None,
        risk_predictor: Optional[ForwardRiskPredictor] = None
    ):
        self.roc_threshold = roc_threshold
        self.crisis_prob_threshold = crisis_prob_threshold
        self.xai_engine = xai_engine
        self.risk_predictor = risk_predictor
        self.df_with_alerts: Optional[pd.DataFrame] = None
        self.historical_eval_results: Dict[str, Any] = {}

    def compute_early_warning_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Evaluates trigger logic across daily time series:
        - Reactive trigger: Smart Money RoC < roc_threshold AND prob_regime_crisis > crisis_prob_threshold
        - Predictive trigger: Forward Volatility >= threshold OR Forward Crisis Transition Prob >= 0.45
        - Combined alert: Fires if either reactive OR predictive triggers fire.
        """
        df = df.copy()
        
        # Ensure 5-day rate of change is present
        if "smart_money_score_roc_5d" not in df.columns and "smart_money_score" in df.columns:
            df["smart_money_score_roc_5d"] = df["smart_money_score"].diff(5).fillna(0) / 5.0

        roc_series = df.get("smart_money_score_roc_5d", pd.Series(0.0, index=df.index))
        crisis_prob_series = df.get("prob_regime_crisis", pd.Series(0.0, index=df.index))

        # 1. Reactive trigger
        reactive_condition = (roc_series < self.roc_threshold) & (crisis_prob_series > self.crisis_prob_threshold)
        df["reactive_alert"] = reactive_condition.astype(int)

        # 2. Predictive trigger (Option A + B)
        if "pred_forward_crisis_prob_5d" not in df.columns or "pred_forward_vol_5d" not in df.columns:
            try:
                predictor = self.risk_predictor or ForwardRiskPredictor()
                if not predictor.is_fitted:
                    predictor.fit(df)
                df = predictor.predict(df)
            except Exception as e:
                print(f"[!] Warning: Could not run ForwardRiskPredictor in Layer 4: {e}")
                df["pred_forward_crisis_prob_5d"] = crisis_prob_series
                df["pred_forward_vol_5d"] = df.get("volatility_30d", 0.0)
                df["pred_risk_level"] = "MODERATE"
                df["proactive_early_warning_alert"] = reactive_condition.astype(int)

        proactive_condition = df.get("proactive_early_warning_alert", pd.Series(0, index=df.index)) == 1

        # Combined trigger: Either Proactive (Predictive) OR Reactive
        combined_trigger = reactive_condition | proactive_condition
        df["early_warning_alert"] = combined_trigger.astype(int)

        # Alert source classification
        alert_modes = []
        for r_on, p_on in zip(reactive_condition, proactive_condition):
            if r_on and p_on:
                alert_modes.append("DUAL_CONFIRMED")
            elif p_on:
                alert_modes.append("PROACTIVE_PREDICTIVE")
            elif r_on:
                alert_modes.append("REACTIVE")
            else:
                alert_modes.append("NONE")
        df["early_warning_mode"] = alert_modes

        # Alert intensity score (0.0 to 1.0)
        norm_roc = np.clip(-roc_series / (abs(self.roc_threshold) * 2.0), 0.0, 1.0)
        norm_prob = np.clip(crisis_prob_series, 0.0, 1.0)
        pred_prob = np.clip(df.get("pred_forward_crisis_prob_5d", crisis_prob_series), 0.0, 1.0)
        
        df["early_warning_severity"] = np.clip(
            0.35 * norm_roc + 0.35 * norm_prob + 0.30 * pred_prob, 0.0, 1.0
        )

        self.df_with_alerts = df
        return df

    def evaluate_historical_lead_times(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validates early-warning detection performance against 3 historical crisis events (Section 8.2).
        Measures exact lead time (days in advance of crash peak/trough) for both
        Reactive-only detection and Proactive Predictive detection.
        """
        df_eval = df.copy()
        df_eval["date_dt"] = pd.to_datetime(df_eval["date"])
        results = {}

        for event_key, event_info in HISTORICAL_CRISIS_EVENTS.items():
            start_dt = pd.to_datetime(event_info["start"])
            trough_dt = pd.to_datetime(event_info["trough"])
            end_dt = pd.to_datetime(event_info["end"])

            # Filter window
            window = df_eval[(df_eval["date_dt"] >= start_dt) & (df_eval["date_dt"] <= end_dt)]
            
            # Predictive / Combined alerts
            alerts_pred = window[window["early_warning_alert"] == 1]
            if not alerts_pred.empty:
                first_pred_date = alerts_pred["date_dt"].iloc[0]
                lead_days_pred = (trough_dt - first_pred_date).days
                first_pred_str = alerts_pred["date"].iloc[0]
                detected_pred = True
            else:
                first_pred_str = "None"
                lead_days_pred = 0
                detected_pred = False

            # Reactive-only alerts
            alerts_react = window[window["reactive_alert"] == 1]
            if not alerts_react.empty:
                first_react_date = alerts_react["date_dt"].iloc[0]
                lead_days_react = (trough_dt - first_react_date).days
                first_react_str = alerts_react["date"].iloc[0]
                detected_react = True
            else:
                first_react_str = "None"
                lead_days_react = 0
                detected_react = False

            results[event_key] = {
                "event_name": event_info["name"],
                "crash_trough_date": event_info["trough"],
                "detected": detected_pred,
                "first_alert_date": first_pred_str,
                "lead_days_in_advance": int(lead_days_pred),
                "reactive_lead_days": int(lead_days_react),
                "lead_time_gain_days": int(max(0, lead_days_pred - lead_days_react)),
                "total_alerts_fired": int(len(alerts_pred))
            }
            print(f"[+] Layer 4 Lead-Time on {event_info['name']}: {lead_days_pred} days advance warning "
                  f"(Reactive: {lead_days_react}d, Gain: +{max(0, lead_days_pred - lead_days_react)}d)")

        self.historical_eval_results = results
        return results

    def check_early_warning(self, date_str: str, features_dict: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Callable API: checks early warning status for a specific date and attaches XAI rationale.
        """
        if self.df_with_alerts is None:
            raise RuntimeError("Layer 4 engine has not computed alerts yet.")

        match = self.df_with_alerts[self.df_with_alerts["date"] == date_str]
        if match.empty:
            return {"alert": False, "severity": 0.0, "reason": "No data for date"}

        row = match.iloc[0]
        is_alert = bool(row.get("early_warning_alert", 0) == 1)
        severity = float(row.get("early_warning_severity", 0.0))
        crisis_prob = float(row.get("prob_regime_crisis", 0.0))
        sm_roc = float(row.get("smart_money_score_roc_5d", 0.0))
        pred_vol_5d = float(row.get("pred_forward_vol_5d", 0.0))
        pred_crisis_5d = float(row.get("pred_forward_crisis_prob_5d", 0.0))
        mode = str(row.get("early_warning_mode", "NONE"))

        # Generate XAI explanation if available
        if self.xai_engine is not None and features_dict is not None and is_alert:
            xai_res = self.xai_engine.generate_natural_language_explanation(
                features_dict,
                prediction_prob=crisis_prob,
                target_action="DEFENSIVE EMERGENCY HEDGE (Shift to Commodities & Stable Assets)"
            )
            explanation = xai_res["narrative"]
        else:
            if mode == "PROACTIVE_PREDICTIVE":
                explanation = (
                    f"Proactive Predictive Alert: Forward Volatility Forecast ({pred_vol_5d:.2%}) "
                    f"and Forward Crisis Transition Prob ({pred_crisis_5d:.1%}) signal high imminent stress. "
                    f"Pre-emptive defensive rotation initiated."
                )
            else:
                explanation = (
                    f"Emergency Risk Alert: Smart Money velocity plunged ({sm_roc:+.3f}) "
                    f"while Crisis regime probability elevated to {crisis_prob:.1%}."
                )

        return {
            "date": date_str,
            "alert": is_alert,
            "mode": mode,
            "severity": severity,
            "crisis_probability": crisis_prob,
            "pred_forward_vol_5d": pred_vol_5d,
            "pred_forward_crisis_prob_5d": pred_crisis_5d,
            "smart_money_roc_5d": sm_roc,
            "action": "DEFENSIVE_REBALANCE" if is_alert else "NORMAL",
            "explanation": explanation
        }

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Runs signal synthesis and historical crash evaluation.
        """
        print("[*] Executing Layer 4: Early-Warning System Pipeline (with Predictive Forecasting)...")
        df_alerts = self.compute_early_warning_signals(df)
        self.evaluate_historical_lead_times(df_alerts)
        return df_alerts


if __name__ == "__main__":
    master_csv = "data/processed/final_featured_master_table.csv"
    if os.path.exists(master_csv):
        df_master = pd.read_csv(master_csv, low_memory=False)
        l4 = Layer4EarlyWarningEngine()
        l4_df = l4.fit_transform(df_master)
        print("\nSample Proactive Predictive Alerts:")
        print(l4_df[l4_df["early_warning_mode"] == "PROACTIVE_PREDICTIVE"][
            ["date", "early_warning_mode", "pred_forward_vol_5d", "pred_forward_crisis_prob_5d", "early_warning_severity"]
        ].head(5))
    else:
        print(f"Error: {master_csv} not found.")
