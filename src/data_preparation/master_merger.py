"""
Master Data Merger and Exploratory Correlation Engine.
Aligns Crypto, Equities, FX, Commodities, On-Chain, and Macro metrics into a single wide DataFrame.
Computes static and rolling correlation matrices to address Research Question Q3.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any
from config.settings import (
    TRADABLE_ASSETS,
    INDICATOR_ASSETS,
    DATA_PROCESSED_DIR,
    REPORTS_DIR
)


class MasterMerger:
    """
    Manages final merged datasets and computes cross-asset correlation dynamics.
    """

    def __init__(self, processed_df: pd.DataFrame):
        self.df = processed_df.copy()
        if "date" in self.df.columns:
            self.df["date"] = pd.to_datetime(self.df["date"])
            self.df = self.df.sort_values("date").reset_index(drop=True)

    def get_price_returns_df(self) -> pd.DataFrame:
        """
        Extracts daily percentage returns for all tradable and indicator assets.
        """
        returns_dict = {"date": self.df["date"]}
        for asset in TRADABLE_ASSETS + INDICATOR_ASSETS:
            col = f"{asset}_close_raw" if f"{asset}_close_raw" in self.df.columns else f"{asset}_close"
            if col in self.df.columns:
                returns_dict[asset] = self.df[col].pct_change().fillna(0)
        return pd.DataFrame(returns_dict)

    def compute_static_correlation_matrix(self) -> pd.DataFrame:
        """
        Computes overall static correlation matrix across all assets.
        """
        ret_df = self.get_price_returns_df().drop(columns=["date"])
        corr = ret_df.corr()
        out_path = REPORTS_DIR / "static_correlation_matrix.csv"
        corr.to_csv(out_path)
        print(f"[+] Static correlation matrix saved to {out_path}")
        return corr

    def compute_regime_correlation_shifts(self, regime_series: pd.Series) -> Dict[str, pd.DataFrame]:
        """
        Computes cross-asset correlation matrices separated by market regime (Bull, Bear, Sideways, Crisis).
        Directly addresses Research Question Q3.
        """
        ret_df = self.get_price_returns_df().copy()
        ret_df["regime"] = regime_series.values

        regime_corrs = {}
        for regime in ret_df["regime"].dropna().unique():
            subset = ret_df[ret_df["regime"] == regime].drop(columns=["date", "regime"])
            if len(subset) > 10:
                corr_matrix = subset.corr()
                regime_corrs[str(regime)] = corr_matrix
                out_path = REPORTS_DIR / f"correlation_matrix_regime_{regime}.csv"
                corr_matrix.to_csv(out_path)

        print(f"[+] Computed regime-specific correlation matrices for {list(regime_corrs.keys())}")
        return regime_corrs

    def save_master_dataset(self) -> pd.DataFrame:
        """
        Saves the processed master dataset to data/processed/merged_master_data.csv.
        """
        out_path = DATA_PROCESSED_DIR / "merged_master_data.csv"
        self.df.to_csv(out_path, index=False)
        print(f"[+] Saved master aligned dataset to {out_path} ({len(self.df)} rows, {len(self.df.columns)} columns)")
        return self.df


if __name__ == "__main__":
    from src.data_collection.data_pipeline import run_full_data_pipeline
    from src.data_preparation.preprocessor import DataPreprocessor

    raw_df = run_full_data_pipeline()
    prep = DataPreprocessor()
    clean_df = prep.run_preprocessing_pipeline(raw_df)
    merger = MasterMerger(clean_df)
    merger.save_master_dataset()
    merger.compute_static_correlation_matrix()
