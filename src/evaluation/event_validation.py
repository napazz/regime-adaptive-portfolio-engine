"""
Historical Crisis Event Validation Engine (Section 8.2).
Evaluates the Layer 4 early-warning system against major historical crashes:
1. COVID-19 Crash (Feb-Apr 2020)
2. FTX Exchange Collapse (Oct-Dec 2022)
3. 2023 Fed Aggressive Rate Hike Shock
Quantifies lead time (in days) prior to the market trough.
"""

import pandas as pd
from typing import Dict, Any
from config.settings import HISTORICAL_CRISIS_EVENTS


class EventValidationEngine:
    """
    Measures advance alert lead times for historical market anomalies.
    """

    def __init__(self, df_with_alerts: pd.DataFrame):
        self.df = df_with_alerts.copy()
        if "date" in self.df.columns:
            self.df["date_dt"] = pd.to_datetime(self.df["date"])

    def generate_lead_time_report(self) -> pd.DataFrame:
        """
        Calculates exact detection dates and lead times in days.
        """
        rows = []
        for event_key, event_info in HISTORICAL_CRISIS_EVENTS.items():
            start_dt = pd.to_datetime(event_info["start"])
            trough_dt = pd.to_datetime(event_info["trough"])
            end_dt = pd.to_datetime(event_info["end"])

            window = self.df[(self.df["date_dt"] >= start_dt) & (self.df["date_dt"] <= end_dt)]
            alerts = window[window.get("early_warning_alert", 0) == 1]

            if not alerts.empty:
                first_alert_dt = alerts["date_dt"].iloc[0]
                first_alert_str = alerts["date"].iloc[0]
                lead_days = (trough_dt - first_alert_dt).days
                detected = "✅ Detected Early"
            else:
                first_alert_str = "None"
                lead_days = 0
                detected = "❌ Not Detected"

            rows.append({
                "Crisis Event": event_info["name"],
                "Crash Trough Date": event_info["trough"],
                "First Alert Triggered": first_alert_str,
                "Advance Lead Time (Days)": f"{lead_days} days ahead",
                "Detection Status": detected,
                "Total Warnings Fired": len(alerts)
            })

        return pd.DataFrame(rows)
