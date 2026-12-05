"""
Portfolio Backtesting Engine (Section 8.1).
Simulates realistic portfolio evolution across all strategies:
1. Buy-and-Hold (Control group)
2. Threshold-Based (5% drift)
3. Time-Based (Monthly)
4. Layer 1 ML-Driven Rebalancer
5. Layer 3 Regime-Adaptive Strategy Switching
6. Reinforcement Learning (RL) Policy Rebalancer

Computes:
- Sharpe Ratio (Annualized, risk-free rate = 2.0%)
- Maximum Drawdown (MDD)
- Annualized Return (CAGR)
- Calmar Ratio
- Total Transaction Costs & Turnover
- Win Rate & Rebalance Event Logs
Under both Flat-Fee and Volatility/Regime-Scaled Friction.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional
from config.settings import DEFAULT_TARGET_WEIGHTS, TRADABLE_ASSETS
from src.models.cost_model import TransactionCostModel
from src.models.baselines import BaselineStrategyEngine
from src.models.ml_rebalancer import MLRebalancerModel
from src.layers.layer3_regime import Layer3RegimeSwitchingEngine
from src.models.rl_agent import RLAgentRebalancer


class BacktestEngine:
    """
    Multi-asset portfolio simulation and performance attribution engine.
    """

    def __init__(
        self,
        df: pd.DataFrame,
        target_weights: Dict[str, float] = None,
        initial_capital: float = 100000.0,
        risk_free_rate: float = 0.02,
        cost_model: Optional[TransactionCostModel] = None
    ):
        self.df = df.copy().sort_values("date").reset_index(drop=True)
        self.target_weights = target_weights or DEFAULT_TARGET_WEIGHTS
        self.assets = list(self.target_weights.keys())
        self.initial_capital = initial_capital
        self.risk_free_rate = risk_free_rate
        self.cost_model = cost_model or TransactionCostModel()

    def _get_asset_prices_on_day(self, row: pd.Series) -> np.ndarray:
        prices = []
        for a in self.assets:
            p = row.get(f"{a}_close_raw", row.get(f"{a}_close", 1.0))
            prices.append(float(p))
        return np.array(prices)

    def run_strategy_backtest(
        self,
        strategy_name: str,
        ml_model: Optional[MLRebalancerModel] = None,
        regime_engine: Optional[Layer3RegimeSwitchingEngine] = None,
        rl_agent: Optional[RLAgentRebalancer] = None,
        use_dynamic_costs: bool = True
    ) -> Dict[str, Any]:
        """
        Executes daily backtest simulation for a specified strategy.
        """
        n_days = len(self.df)
        portfolio_values = np.zeros(n_days)
        portfolio_values[0] = self.initial_capital

        daily_returns = np.zeros(n_days)
        rebalance_events = []
        total_tx_costs = 0.0
        rebalance_count = 0

        # Current holdings (dollar value per asset)
        initial_weights = np.array([self.target_weights[a] for a in self.assets])
        current_dollar_holdings = self.initial_capital * initial_weights

        baseline_engine = BaselineStrategyEngine(self.target_weights)

        for t in range(n_days):
            row = self.df.iloc[t]
            curr_date = str(row["date"])
            curr_vol = float(row.get("volatility_30d", 0.30))
            curr_regime = str(row.get("regime", "Bull Market"))

            # Update holding values based on asset price changes
            if t > 0:
                prev_row = self.df.iloc[t - 1]
                prev_prices = self._get_asset_prices_on_day(prev_row)
                curr_prices = self._get_asset_prices_on_day(row)
                price_ratios = curr_prices / np.maximum(prev_prices, 1e-8)
                current_dollar_holdings = current_dollar_holdings * price_ratios

            current_total_value = np.sum(current_dollar_holdings)
            current_weights_arr = current_dollar_holdings / max(current_total_value, 1e-8)
            current_weights_dict = {self.assets[i]: float(current_weights_arr[i]) for i in range(len(self.assets))}

            # Determine strategy action
            should_rebalance = False
            desired_weights_dict = current_weights_dict.copy()

            if strategy_name == "Buy-and-Hold":
                should_rebalance, desired_weights_dict = baseline_engine.buy_and_hold_decision(t, current_weights_dict)

            elif strategy_name == "Threshold-Based":
                should_rebalance, desired_weights_dict = baseline_engine.threshold_based_decision(current_weights_dict)

            elif strategy_name == "Time-Based":
                should_rebalance, desired_weights_dict = baseline_engine.time_based_decision(t, current_weights_dict)

            elif strategy_name == "ML-Driven":
                if ml_model is not None:
                    should_rebalance, desired_weights_dict, _ = ml_model.predict_rebalance(row, current_weights_dict)
                else:
                    should_rebalance, desired_weights_dict = baseline_engine.threshold_based_decision(current_weights_dict)

            elif strategy_name == "Regime-Adaptive":
                # Layer 3 Dynamic Routing
                regime_label = regime_engine.get_regime(curr_date) if regime_engine else curr_regime
                routed_sub_strategy = regime_engine.route_strategy(regime_label) if regime_engine else "Threshold-Based"

                if routed_sub_strategy == "ML-Driven" and ml_model is not None:
                    should_rebalance, desired_weights_dict, _ = ml_model.predict_rebalance(row, current_weights_dict)
                elif routed_sub_strategy == "Defensive-ML":
                    # Crisis regime: tight threshold (2.5%) and defensive tilt into Commodities/Gold
                    should_rebalance, desired_weights_dict = baseline_engine.threshold_based_decision(current_weights_dict, custom_threshold=0.025)
                    if should_rebalance:
                        # Defensive rebalance tilt
                        defensive_w = {k: v for k, v in self.target_weights.items()}
                        defensive_w["GLD"] = defensive_w.get("GLD", 0.12) * 1.5
                        defensive_w["BTC"] = defensive_w.get("BTC", 0.20) * 0.75
                        tot = sum(defensive_w.values())
                        desired_weights_dict = {k: v / tot for k, v in defensive_w.items()}
                elif routed_sub_strategy == "Time-Based":
                    should_rebalance, desired_weights_dict = baseline_engine.time_based_decision(t, current_weights_dict)
                else:
                    should_rebalance, desired_weights_dict = baseline_engine.threshold_based_decision(current_weights_dict)

            elif strategy_name == "RL-Agent":
                if rl_agent is not None:
                    obs = np.concatenate([
                        current_weights_arr,
                        [curr_vol, float(row.get("momentum", 0.0)), float(row.get("smart_money_score", 0.0)), float(row.get("regime_cluster_id", 0))]
                    ])
                    target_w_arr = rl_agent.act(obs)
                    desired_weights_dict = {self.assets[i]: float(target_w_arr[i]) for i in range(len(self.assets))}
                    drift_mag = np.max(np.abs(target_w_arr - current_weights_arr))
                    should_rebalance = bool(drift_mag > 0.04)
                else:
                    should_rebalance, desired_weights_dict = baseline_engine.threshold_based_decision(current_weights_dict)

            # Execute Rebalance & Deduct Friction Costs
            if should_rebalance and t > 0:
                desired_weights_arr = np.array([desired_weights_dict.get(a, self.target_weights[a]) for a in self.assets])
                desired_weights_arr = desired_weights_arr / np.sum(desired_weights_arr)
                
                # Turnover volume
                turnover_ratio = np.sum(np.abs(desired_weights_arr - current_weights_arr)) / 2.0
                trade_volume = turnover_ratio * current_total_value

                if use_dynamic_costs:
                    cost = self.cost_model.compute_scaled_cost(trade_volume, volatility_30d=curr_vol, regime=curr_regime)
                else:
                    cost = self.cost_model.compute_flat_cost(trade_volume)

                total_tx_costs += cost
                rebalance_count += 1
                current_total_value -= cost
                
                # Re-allocate dollar holdings
                current_dollar_holdings = current_total_value * desired_weights_arr

                rebalance_events.append({
                    "date": curr_date,
                    "strategy": strategy_name,
                    "trade_volume": trade_volume,
                    "cost": cost,
                    "regime": curr_regime,
                    "portfolio_value": current_total_value
                })

            portfolio_values[t] = current_total_value
            if t > 0:
                daily_returns[t] = (portfolio_values[t] - portfolio_values[t - 1]) / max(portfolio_values[t - 1], 1e-8)

        # Performance Metrics Computation
        total_return = (portfolio_values[-1] - self.initial_capital) / self.initial_capital
        years = max(n_days / 365.0, 0.1)
        cagr = (1.0 + total_return) ** (1.0 / years) - 1.0

        daily_rf = self.risk_free_rate / 365.0
        excess_returns = daily_returns[1:] - daily_rf
        ann_vol = np.std(daily_returns[1:]) * np.sqrt(365)
        sharpe = (np.mean(excess_returns) * 365) / (ann_vol if ann_vol > 0 else 1.0)

        # Drawdown
        running_max = np.maximum.accumulate(portfolio_values)
        drawdowns = (portfolio_values - running_max) / running_max
        max_drawdown = float(np.min(drawdowns))

        calmar = cagr / abs(max_drawdown) if abs(max_drawdown) > 0 else 0.0

        return {
            "strategy": strategy_name,
            "cost_model": "Volatility/Regime Scaled" if use_dynamic_costs else "Flat 0.10%",
            "final_value": float(portfolio_values[-1]),
            "total_return": float(total_return),
            "cagr": float(cagr),
            "annualized_volatility": float(ann_vol),
            "sharpe_ratio": float(sharpe),
            "max_drawdown": float(max_drawdown),
            "calmar_ratio": float(calmar),
            "rebalance_count": int(rebalance_count),
            "total_transaction_costs": float(total_tx_costs),
            "portfolio_values": portfolio_values,
            "daily_returns": daily_returns,
            "rebalance_events": rebalance_events
        }

    def backtest_all_strategies(
        self,
        ml_model: Optional[MLRebalancerModel] = None,
        regime_engine: Optional[Layer3RegimeSwitchingEngine] = None,
        rl_agent: Optional[RLAgentRebalancer] = None
    ) -> pd.DataFrame:
        """
        Runs full comparison across all strategies under both flat-fee and dynamic cost models.
        """
        strategies = ["Buy-and-Hold", "Threshold-Based", "Time-Based", "ML-Driven", "Regime-Adaptive", "RL-Agent"]
        summary_rows = []

        print("================================================================================")
        print("           PORTFOLIO BACKTESTING SUITE (RESEARCH QUESTION Q1)                   ")
        print("================================================================================")

        for cost_type, use_dyn in [("Dynamic Scaled", True), ("Flat 0.10%", False)]:
            for strat in strategies:
                res = self.run_strategy_backtest(
                    strat,
                    ml_model=ml_model,
                    regime_engine=regime_engine,
                    rl_agent=rl_agent,
                    use_dynamic_costs=use_dyn
                )
                summary_rows.append({
                    "Strategy": strat,
                    "Cost Model": cost_type,
                    "CAGR": f"{res['cagr']:.2%}",
                    "Sharpe Ratio": f"{res['sharpe_ratio']:.2f}",
                    "Max Drawdown": f"{res['max_drawdown']:.2%}",
                    "Calmar Ratio": f"{res['calmar_ratio']:.2f}",
                    "Rebalances": res["rebalance_count"],
                    "Total Costs ($)": f"${res['total_transaction_costs']:,.2f}"
                })

        summary_df = pd.DataFrame(summary_rows)
        return summary_df
