"""
Time-Based Train/Validation/Test Splitter & Walk-Forward Cross-Validation.
Enforces strict chronological partitioning to eliminate lookahead bias in financial time series.
"""

import pandas as pd
from typing import Tuple, List, Generator
from config.settings import (
    TRAIN_START,
    TRAIN_END,
    VAL_START,
    VAL_END,
    TEST_START,
    TEST_END
)


class TimeSeriesSplitter:
    """
    Chronological partitioning and walk-forward cross-validation for time series models.
    """

    def __init__(
        self,
        train_start: str = TRAIN_START,
        train_end: str = TRAIN_END,
        val_start: str = VAL_START,
        val_end: str = VAL_END,
        test_start: str = TEST_START,
        test_end: str = TEST_END
    ):
        self.train_start = train_start
        self.train_end = train_end
        self.val_start = val_start
        self.val_end = val_end
        self.test_start = test_start
        self.test_end = test_end

    def split_train_val_test(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Splits DataFrame into Train (2020-2023), Validation (2024-H1), and Test (2024-H2 to 2025).
        """
        df = df.copy()
        df["date"] = pd.to_datetime(df["date"])

        train_df = df[(df["date"] >= self.train_start) & (df["date"] <= self.train_end)].copy()
        val_df = df[(df["date"] >= self.val_start) & (df["date"] <= self.val_end)].copy()
        test_df = df[(df["date"] >= self.test_start) & (df["date"] <= self.test_end)].copy()

        print(f"[+] Time split completed:")
        print(f"    Train: {len(train_df)} rows ({self.train_start} -> {self.train_end})")
        print(f"    Val:   {len(val_df)} rows ({self.val_start} -> {self.val_end})")
        print(f"    Test:  {len(test_df)} rows ({self.test_start} -> {self.test_end})")

        return train_df, val_df, test_df

    def walk_forward_splits(
        self,
        df: pd.DataFrame,
        initial_train_days: int = 730,  # 2 years
        test_window_days: int = 90,     # 1 quarter
        step_days: int = 90
    ) -> Generator[Tuple[pd.DataFrame, pd.DataFrame, int], None, None]:
        """
        Generates expanding-window walk-forward train and test splits for rigorous backtesting.
        """
        df = df.copy().sort_values("date").reset_index(drop=True)
        total_days = len(df)
        split_idx = 1

        for end_train_idx in range(initial_train_days, total_days - test_window_days + 1, step_days):
            train_split = df.iloc[:end_train_idx].copy()
            test_split = df.iloc[end_train_idx : end_train_idx + test_window_days].copy()
            yield train_split, test_split, split_idx
            split_idx += 1


if __name__ == "__main__":
    import numpy as np
    dummy_dates = pd.date_range("2020-01-01", "2025-12-31", freq="D")
    dummy_df = pd.DataFrame({"date": dummy_dates, "val": np.random.randn(len(dummy_dates))})
    splitter = TimeSeriesSplitter()
    tr, v, te = splitter.split_train_val_test(dummy_df)
    for t_s, te_s, idx in splitter.walk_forward_splits(dummy_df, 730, 90, 90):
        print(f"Fold {idx}: Train {len(t_s)} | Test {len(te_s)}")
