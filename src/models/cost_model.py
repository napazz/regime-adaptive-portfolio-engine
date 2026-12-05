"""
Transaction Cost Modeling (Section 7.1.1).
Calculates realistic execution friction incorporating:
1. Flat-fee model (fixed 0.10% / 10 bps per trade).
2. Dynamic Volatility & Regime-Scaled model:
   Cost = Traded Volume * Base Fee * (1 + k * volatility_30d) * Regime Multiplier
   Where Crisis regime gas/slippage surges higher than quiet Bull/Sideways markets.
"""

from typing import Dict, Optional
from config.settings import (
    BASE_TRANSACTION_FEE,
    VOLATILITY_FEE_SCALING_K,
    REGIME_FEE_MULTIPLIERS
)


class TransactionCostModel:
    """
    Simulates real-world execution friction, DEX slippage, and CEX trading fees.
    """

    def __init__(
        self,
        base_fee: float = BASE_TRANSACTION_FEE,
        vol_k: float = VOLATILITY_FEE_SCALING_K,
        regime_multipliers: Optional[Dict[str, float]] = None
    ):
        self.base_fee = base_fee
        self.vol_k = vol_k
        self.regime_multipliers = regime_multipliers or REGIME_FEE_MULTIPLIERS

    def compute_flat_cost(self, trade_volume_usd: float) -> float:
        """
        Calculates flat-fee cost (0.10% of traded notional).
        """
        return trade_volume_usd * self.base_fee

    def compute_scaled_cost(
        self,
        trade_volume_usd: float,
        volatility_30d: float = 0.30,
        regime: str = "Bull Market"
    ) -> float:
        """
        Calculates dynamic transaction friction:
        Fee Rate = base_fee * (1 + k * vol_30d) * regime_multiplier
        """
        reg_mult = self.regime_multipliers.get(regime, 1.0)
        # Normalize volatility impact
        vol_factor = 1.0 + self.vol_k * max(0.0, volatility_30d)
        effective_fee_rate = self.base_fee * vol_factor * reg_mult
        return trade_volume_usd * effective_fee_rate

    def get_effective_fee_rate(self, volatility_30d: float = 0.30, regime: str = "Bull Market", dynamic: bool = True) -> float:
        """
        Returns the percentage fee rate for a given market condition.
        """
        if not dynamic:
            return self.base_fee
        reg_mult = self.regime_multipliers.get(regime, 1.0)
        vol_factor = 1.0 + self.vol_k * max(0.0, volatility_30d)
        return self.base_fee * vol_factor * reg_mult


if __name__ == "__main__":
    cm = TransactionCostModel()
    trade = 10000.0  # $10,000 rebalance
    print(f"Flat fee on ${trade:,.2f}: ${cm.compute_flat_cost(trade):.2f}")
    print(f"Bull fee (vol=25%): ${cm.compute_scaled_cost(trade, 0.25, 'Bull Market'):.2f}")
    print(f"Crisis fee (vol=75%): ${cm.compute_scaled_cost(trade, 0.75, 'Crisis'):.2f}")
