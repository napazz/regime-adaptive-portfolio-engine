"""
Reinforcement Learning Rebalancer Agent (Section 7.6 Stretch Goal).
Frames dynamic rebalancing as a Markov Decision Process (MDP):
- State: Current portfolio weights, volatility, momentum, smart_money_score, and regime.
- Action: Discrete / Continuous weight delta vector.
- Reward: Daily portfolio return - Volatility penalty - Volatility-scaled transaction friction.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional
from config.settings import DEFAULT_TARGET_WEIGHTS, TRADABLE_ASSETS
from src.models.cost_model import TransactionCostModel


class PortfolioRebalanceEnv:
    """
    Simulation Environment for RL Agent Portfolio Allocation.
    """

    def __init__(self, df: pd.DataFrame, target_weights: Dict[str, float] = None, cost_model: Optional[TransactionCostModel] = None):
        self.df = df.reset_index(drop=True)
        self.target_weights = target_weights or DEFAULT_TARGET_WEIGHTS
        self.assets = list(self.target_weights.keys())
        self.n_assets = len(self.assets)
        self.cost_model = cost_model or TransactionCostModel()
        self.current_step = 0
        self.max_steps = len(self.df) - 1
        self.portfolio_weights = np.array([self.target_weights[a] for a in self.assets])
        self.initial_capital = 100000.0
        self.portfolio_value = self.initial_capital

    def reset(self) -> np.ndarray:
        """
        Resets environment to step 0.
        """
        self.current_step = 0
        self.portfolio_weights = np.array([self.target_weights[a] for a in self.assets])
        self.portfolio_value = self.initial_capital
        return self._get_observation()

    def _get_observation(self) -> np.ndarray:
        """
        State: [weights (N), volatility_30d, momentum, smart_money_score, regime_cluster_id]
        """
        row = self.df.iloc[self.current_step]
        vol = float(row.get("volatility_30d", 0.30))
        mom = float(row.get("momentum", 0.0))
        sm_score = float(row.get("smart_money_score", 0.0))
        regime_id = float(row.get("regime_cluster_id", 0))

        obs = np.concatenate([
            self.portfolio_weights,
            [vol, mom, sm_score, regime_id]
        ])
        return obs

    def step(self, action_weights: np.ndarray) -> Tuple[np.ndarray, float, bool, Dict[str, Any]]:
        """
        Executes rebalance action, computes asset returns, transaction costs, and reward.
        """
        # Normalize action weights to sum 1
        action_weights = np.clip(action_weights, 0.01, 1.0)
        new_weights = action_weights / np.sum(action_weights)

        # Compute rebalance turnover & cost
        weight_shift = np.sum(np.abs(new_weights - self.portfolio_weights)) / 2.0
        trade_volume = weight_shift * self.portfolio_value
        
        row = self.df.iloc[self.current_step]
        vol = float(row.get("volatility_30d", 0.30))
        regime = str(row.get("regime", "Bull Market"))

        tx_cost = self.cost_model.compute_scaled_cost(trade_volume, volatility_30d=vol, regime=regime)

        # Asset returns for next step
        next_row = self.df.iloc[self.current_step + 1]
        asset_rets = []
        for a in self.assets:
            p_curr = row.get(f"{a}_close_raw", row.get(f"{a}_close", 1.0))
            p_next = next_row.get(f"{a}_close_raw", next_row.get(f"{a}_close", 1.0))
            ret = (p_next - p_curr) / (p_curr if p_curr > 0 else 1.0)
            asset_rets.append(ret)

        asset_rets = np.array(asset_rets)
        gross_return = np.dot(new_weights, asset_rets)
        net_return_val = (self.portfolio_value * (1 + gross_return)) - tx_cost
        
        # Reward: net return minus risk penalty
        reward = gross_return - (tx_cost / self.portfolio_value) - 0.5 * (vol ** 2)

        self.portfolio_value = net_return_val
        self.portfolio_weights = new_weights
        self.current_step += 1
        done = bool(self.current_step >= self.max_steps)

        info = {
            "portfolio_value": self.portfolio_value,
            "tx_cost": tx_cost,
            "gross_return": gross_return,
            "net_return": gross_return - (tx_cost / self.portfolio_value)
        }

        obs = self._get_observation() if not done else np.zeros(self.n_assets + 4)
        return obs, reward, done, info


class RLAgentRebalancer:
    """
    Policy gradient / heuristic Q-policy rebalancer utilizing on-chain and regime features.
    """

    def __init__(self, target_weights: Dict[str, float] = None):
        self.target_weights = target_weights or DEFAULT_TARGET_WEIGHTS
        self.assets = list(self.target_weights.keys())
        self.n_assets = len(self.assets)
        self.base_weights = np.array([self.target_weights[a] for a in self.assets])

    def act(self, obs: np.ndarray) -> np.ndarray:
        """
        Policy: dynamically adapts baseline target weights based on Smart Money Score and Volatility state.
        """
        current_w = obs[:self.n_assets]
        vol = obs[self.n_assets]
        mom = obs[self.n_assets + 1]
        sm_score = obs[self.n_assets + 2]

        adapted_w = self.base_weights.copy()
        # Crypto indices in asset list: BTC, ETH, SOL
        crypto_indices = [i for i, a in enumerate(self.assets) if a in ["BTC", "ETH", "SOL"]]
        commodity_indices = [i for i, a in enumerate(self.assets) if a in ["GLD", "SLV", "USO", "UNG", "CPER"]]

        if sm_score > 0.3:
            # Bullish Smart Money: tilt into Crypto
            for c_idx in crypto_indices:
                adapted_w[c_idx] *= 1.25
        elif sm_score < -0.3 or vol > 0.45:
            # Bearish / High Vol: hedge into Gold and Commodities
            for c_idx in crypto_indices:
                adapted_w[c_idx] *= 0.60
            for g_idx in commodity_indices:
                adapted_w[g_idx] *= 1.40

        return adapted_w / np.sum(adapted_w)
