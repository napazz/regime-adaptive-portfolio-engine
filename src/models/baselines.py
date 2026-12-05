"""
Baseline Portfolio Rebalancing Strategies (Section 7.1).
Implements standard comparative benchmarks:
1. Buy-and-Hold (Control group: initial allocation maintained without rebalancing).
2. Threshold-Based (Rebalances only when any asset drift exceeds +/- 5%).
3. Time-Based (Rebalances strictly on a periodic monthly schedule, every 30 days).
"""

import numpy as np
from typing import Dict, List, Tuple
from config.settings import DEFAULT_TARGET_WEIGHTS, DRIFT_THRESHOLD, REBALANCE_FREQUENCY_DAYS


class BaselineStrategyEngine:
    """
    Standard rebalancing heuristics for backtest comparison.
    """

    def __init__(
        self,
        target_weights: Dict[str, float] = None,
        drift_threshold: float = DRIFT_THRESHOLD,
        rebalance_interval_days: int = REBALANCE_FREQUENCY_DAYS
    ):
        self.target_weights = target_weights or DEFAULT_TARGET_WEIGHTS
        self.drift_threshold = drift_threshold
        self.rebalance_interval_days = rebalance_interval_days

    def buy_and_hold_decision(self, day_index: int, current_weights: Dict[str, float]) -> Tuple[bool, Dict[str, float]]:
        """
        Never rebalances.
        """
        return False, current_weights

    def threshold_based_decision(self, current_weights: Dict[str, float], custom_threshold: float = None) -> Tuple[bool, Dict[str, float]]:
        """
        Rebalances back to target weights whenever any asset deviates by more than drift_threshold.
        """
        threshold = custom_threshold if custom_threshold is not None else self.drift_threshold
        should_rebal = False
        
        for asset, target_w in self.target_weights.items():
            curr_w = current_weights.get(asset, 0.0)
            if abs(curr_w - target_w) > threshold:
                should_rebal = True
                break

        if should_rebal:
            return True, self.target_weights.copy()
        return False, current_weights

    def time_based_decision(self, day_index: int, current_weights: Dict[str, float]) -> Tuple[bool, Dict[str, float]]:
        """
        Rebalances strictly every N days (e.g. 30 days).
        """
        if day_index > 0 and (day_index % self.rebalance_interval_days == 0):
            return True, self.target_weights.copy()
        return False, current_weights
