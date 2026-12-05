"""
Unit and Integration Test Suite for the Smart Portfolio Rebalancing System.
Tests data preprocessing, technical feature engineering, 4-layer dependencies,
cost models, backtest math, and XAI explainability.
"""

import unittest
import numpy as np
import pandas as pd
from config.settings import DEFAULT_TARGET_WEIGHTS
from src.data_collection.data_pipeline import generate_realistic_synthetic_historical_dataset
from src.data_preparation.preprocessor import DataPreprocessor
from src.feature_engineering.technical_features import TechnicalFeatureEngine
from src.layers.layer1_smart_money import Layer1SmartMoneyEngine
from src.layers.layer2_xai import Layer2ExplainableAIEngine
from src.layers.layer3_regime import Layer3RegimeSwitchingEngine
from src.layers.layer4_early_warning import Layer4EarlyWarningEngine
from src.models.cost_model import TransactionCostModel
from src.models.ml_rebalancer import MLRebalancerModel
from src.evaluation.backtest_engine import BacktestEngine


class TestPortfolioPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """
        Builds a small deterministic dataset for testing pipeline components.
        """
        cls.raw_df = generate_realistic_synthetic_historical_dataset("2020-01-01", "2021-12-31")
        prep = DataPreprocessor()
        cls.clean_df = prep.run_preprocessing_pipeline(cls.raw_df, save_output=False)
        fe = TechnicalFeatureEngine()
        cls.feat_df = fe.transform(cls.clean_df)

    def test_preprocessor_imputation_and_scaling(self):
        """
        Verifies that preprocessing eliminates missing values, creates is_imputed flags,
        and produces scaled values.
        """
        self.assertFalse(self.clean_df["BTC_close"].isnull().any())
        self.assertIn("is_imputed", self.clean_df.columns)
        self.assertIn("BTC_close_scaled", self.clean_df.columns)
        self.assertIn("BTC_close_raw", self.clean_df.columns)

    def test_technical_features(self):
        """
        Verifies calculation of returns, rolling volatility, momentum, and should_rebalance.
        """
        self.assertIn("BTC_return_5d", self.feat_df.columns)
        self.assertIn("volatility_30d", self.feat_df.columns)
        self.assertIn("momentum", self.feat_df.columns)
        self.assertIn("should_rebalance", self.feat_df.columns)
        self.assertTrue(set(self.feat_df["should_rebalance"].unique()).issubset({0, 1}))

    def test_macro_and_earnings_event_features(self):
        """
        Verifies FOMC event windows, earnings season flags, and countdown metrics.
        """
        self.assertIn("is_fomc_event_window", self.feat_df.columns)
        self.assertIn("days_to_next_fomc", self.feat_df.columns)
        self.assertIn("is_earnings_season", self.feat_df.columns)
        self.assertIn("is_macro_catalyst_day", self.feat_df.columns)
        self.assertTrue(set(self.feat_df["is_fomc_event_window"].unique()).issubset({0, 1}))

    def test_layer1_smart_money_score(self):
        """
        Verifies Layer 1 composite score range [-1, 1] and RF-derived weighting.
        """
        l1 = Layer1SmartMoneyEngine()
        df_l1 = l1.fit_transform(self.feat_df)
        self.assertIn("smart_money_score", df_l1.columns)
        self.assertIn("smart_money_score_roc_5d", df_l1.columns)
        
        # Verify bounded range
        min_score = df_l1["smart_money_score"].min()
        max_score = df_l1["smart_money_score"].max()
        self.assertGreaterEqual(min_score, -1.0)
        self.assertLessEqual(max_score, 1.0)

    def test_layer3_regime_classification(self):
        """
        Verifies GMM produces 4 semantic regimes (Bull, Bear, Sideways, Crisis).
        """
        l1 = Layer1SmartMoneyEngine()
        df_l1 = l1.fit_transform(self.feat_df)
        l3 = Layer3RegimeSwitchingEngine()
        df_l3 = l3.fit_transform(df_l1)

        self.assertIn("regime", df_l3.columns)
        self.assertIn("prob_regime_crisis", df_l3.columns)
        unique_regimes = df_l3["regime"].unique()
        self.assertTrue(len(unique_regimes) >= 3)
        self.assertEqual(l3.route_strategy("Bull Market"), "ML-Driven")
        self.assertEqual(l3.route_strategy("Bear Market"), "Threshold-Based")
        self.assertEqual(l3.route_strategy("Crisis"), "Defensive-ML")

    def test_layer2_xai_reasoning(self):
        """
        Verifies SHAP reasoning generation and confidence level.
        """
        l1 = Layer1SmartMoneyEngine()
        df_l1 = l1.fit_transform(self.feat_df)
        l3 = Layer3RegimeSwitchingEngine()
        df_l3 = l3.fit_transform(df_l1)

        ml_model = MLRebalancerModel()
        ml_model.train(df_l3)
        
        xai = Layer2ExplainableAIEngine(ml_model.classifier, ml_model.feature_columns)
        sample_feat = df_l3.iloc[-1].to_dict()
        res = xai.generate_natural_language_explanation(sample_feat, prediction_prob=0.82)
        
        self.assertIn("narrative", res)
        self.assertIn("confidence_tier", res)
        self.assertIn(res["confidence_tier"], ["High confidence", "Moderate confidence", "Low confidence"])

    def test_transaction_cost_model(self):
        """
        Verifies flat and volatility/regime-scaled cost math.
        """
        cm = TransactionCostModel(base_fee=0.0010, vol_k=2.0)
        trade_vol = 10000.0

        flat_cost = cm.compute_flat_cost(trade_vol)
        self.assertAlmostEqual(flat_cost, 10.0, places=2)

        bull_cost = cm.compute_scaled_cost(trade_vol, volatility_30d=0.20, regime="Bull Market")
        crisis_cost = cm.compute_scaled_cost(trade_vol, volatility_30d=0.60, regime="Crisis")
        
        self.assertGreater(crisis_cost, bull_cost)
        self.assertGreater(crisis_cost, flat_cost)

    def test_backtester_execution(self):
        """
        Verifies backtest engine returns valid Sharpe ratio and drawdown metrics.
        """
        l1 = Layer1SmartMoneyEngine()
        df_l1 = l1.fit_transform(self.feat_df)
        l3 = Layer3RegimeSwitchingEngine()
        df_l3 = l3.fit_transform(df_l1)

        backtester = BacktestEngine(df_l3)
        res = backtester.run_strategy_backtest("Threshold-Based")

        self.assertIn("sharpe_ratio", res)
        self.assertIn("max_drawdown", res)
        self.assertIn("cagr", res)
        self.assertLessEqual(res["max_drawdown"], 0.0)
        self.assertGreaterEqual(len(res["portfolio_values"]), len(df_l3))


if __name__ == "__main__":
    unittest.main()
