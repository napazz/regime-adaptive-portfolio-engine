"""
Data Preprocessing Module (CRISP-DM Phase 3).
Performs:
1. Daily calendar resampling and date index alignment.
2. Missing value handling:
   - Gaps < 3 days: Forward-fill.
   - Gaps >= 3 days: Forward-fill with `is_imputed` boolean flag (never dropping rows to preserve daily time indices).
3. Z-score scaling for all modeling features while preserving raw unscaled columns for human-readable dashboard display.
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from typing import Tuple, List, Dict
from config.settings import (
    START_DATE,
    END_DATE,
    TRADABLE_ASSETS,
    INDICATOR_ASSETS,
    ONCHAIN_METRICS,
    MACRO_METRICS,
    DATA_PROCESSED_DIR
)


class DataPreprocessor:
    """
    Standardizes raw multi-asset financial, on-chain, and macroeconomic time series.
    """

    def __init__(self, start_date: str = START_DATE, end_date: str = END_DATE):
        self.start_date = start_date
        self.end_date = end_date
        self.scalers: Dict[str, StandardScaler] = {}
        self.feature_columns: List[str] = []

    def resample_and_align_calendar(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Forces regular daily calendar frequency from start_date to end_date.
        """
        df = df.copy()
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").drop_duplicates(subset=["date"])
        
        full_date_idx = pd.date_range(start=self.start_date, end=self.end_date, freq="D")
        df = df.set_index("date").reindex(full_date_idx)
        df.index.name = "date"
        return df.reset_index()

    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handles gaps:
        - Tracks length of consecutive NaNs.
        - If gap >= 3 days, sets `is_imputed = True`.
        - Forward-fills and then backward-fills initial boundary NaNs.
        """
        df = df.copy()
        df["is_imputed"] = False

        numeric_cols = [c for c in df.columns if c not in ["date", "is_imputed"]]

        for col in numeric_cols:
            is_null = df[col].isnull()
            # Calculate consecutive missing counts
            blocks = (~is_null).cumsum()
            gap_lengths = is_null.groupby(blocks).transform("sum")
            long_gaps = is_null & (gap_lengths >= 3)
            if long_gaps.any():
                df["is_imputed"] = df["is_imputed"] | long_gaps

            # Forward fill then backward fill
            df[col] = df[col].ffill().bfill()

        return df

    def standardize_features(self, df: pd.DataFrame, fit_until_date: str = "2023-12-31") -> Tuple[pd.DataFrame, Dict[str, StandardScaler]]:
        """
        Standardizes numeric features using Z-score (StandardScaler) fit on the training period
        to prevent lookahead bias. Preserves original raw values with `_raw` prefix.
        """
        df = df.copy()
        train_mask = pd.to_datetime(df["date"]) <= pd.to_datetime(fit_until_date)

        numeric_cols = [c for c in df.columns if c not in ["date", "is_imputed"] and not c.endswith("_raw")]

        for col in numeric_cols:
            # Preserve raw column
            df[f"{col}_raw"] = df[col].copy()

            # Fit scaler on train split
            scaler = StandardScaler()
            train_vals = df.loc[train_mask, [col]].values
            if len(train_vals) > 0:
                scaler.fit(train_vals)
                df[f"{col}_scaled"] = scaler.transform(df[[col]].values)
                self.scalers[col] = scaler

        return df, self.scalers

    def run_preprocessing_pipeline(
        self,
        raw_df: pd.DataFrame,
        fit_until_date: str = "2023-12-31",
        save_output: bool = True
    ) -> pd.DataFrame:
        """
        Full preprocessing pipeline execution.
        Set save_output=False in unit tests to avoid overwriting production datasets.
        """
        print("[*] Resampling to strict daily frequency...")
        aligned_df = self.resample_and_align_calendar(raw_df)

        print("[*] Handling missing values and marking imputation flags...")
        imputed_df = self.handle_missing_values(aligned_df)

        print(f"[*] Applying Z-score standardization (fitted on training data <= {fit_until_date})...")
        processed_df, _ = self.standardize_features(imputed_df, fit_until_date=fit_until_date)

        if save_output:
            out_path = DATA_PROCESSED_DIR / "cleaned_preprocessed_data.csv"
            processed_df.to_csv(out_path, index=False)
            print(f"[+] Saved cleaned & scaled dataset to {out_path} ({len(processed_df)} rows)")
        return processed_df


if __name__ == "__main__":
    from src.data_collection.data_pipeline import run_full_data_pipeline
    raw = run_full_data_pipeline()
    prep = DataPreprocessor()
    df = prep.run_preprocessing_pipeline(raw)
    print(df.head())
