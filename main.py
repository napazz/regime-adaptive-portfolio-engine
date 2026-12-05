"""
Main Application CLI & End-to-End Capstone Execution Pipeline.
AI-Powered Smart Portfolio Rebalancing System.
Suranaree University of Technology — Digital Arts & Science.

Usage:
    python main.py --run-all
    python main.py --collect-data
    python main.py --train-models
    python main.py --backtest
    python main.py --export-dashboard
"""

import os
import sys
import argparse
import pandas as pd
import numpy as np

# Force UTF-8 console output (prevents cp874 encoding errors on Thai Windows)
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from config.settings import (
    DATA_PROCESSED_DIR,
    REPORTS_DIR,
    DEFAULT_TARGET_WEIGHTS
)
from src.data_collection.data_pipeline import run_full_data_pipeline
from src.data_preparation.preprocessor import DataPreprocessor
from src.data_preparation.master_merger import MasterMerger
from src.feature_engineering.technical_features import TechnicalFeatureEngine
from src.feature_engineering.time_split import TimeSeriesSplitter
from src.layers.layer1_smart_money import Layer1SmartMoneyEngine
from src.layers.layer2_xai import Layer2ExplainableAIEngine
from src.layers.layer3_regime import Layer3RegimeSwitchingEngine
from src.layers.layer4_early_warning import Layer4EarlyWarningEngine
from src.models.ml_rebalancer import MLRebalancerModel
from src.models.rl_agent import RLAgentRebalancer
from src.models.cost_model import TransactionCostModel
from src.evaluation.backtest_engine import BacktestEngine
from src.evaluation.statistical_tests import BlockBootstrapEngine
from src.evaluation.ablation_study import AblationStudyEngine
from src.evaluation.event_validation import EventValidationEngine
from src.deployment.live_system import LiveRebalancingSystem
from src.deployment.export_dashboard import export_system_data_to_json


def run_full_capstone_pipeline(force_live_data: bool = True, custom_csv_path: str = None):
    """
    Executes all CRISP-DM stages and 4 innovation layers in strict sequence.
    Defaults to importing 100% REAL historical market price data.
    """
    print("=" * 80)
    print("  AI-POWERED SMART PORTFOLIO REBALANCING SYSTEM — FULL PIPELINE RUN")
    print("=" * 80)

    # ---------------------------------------------------------
    # STAGE 1: Data Collection & Preparation (CRISP-DM Phases 2 & 3)
    # ---------------------------------------------------------
    print("\n[PHASE 1] Data Collection & Ingestion...")
    raw_df = run_full_data_pipeline(force_live=force_live_data, custom_csv_path=custom_csv_path)

    print("\n[PHASE 2] Data Preprocessing, Imputation Tracking & Scaling...")
    preprocessor = DataPreprocessor()
    clean_df = preprocessor.run_preprocessing_pipeline(raw_df)

    merger = MasterMerger(clean_df)
    merger.save_master_dataset()
    merger.compute_static_correlation_matrix()

    # ---------------------------------------------------------
    # STAGE 2: Feature Engineering & Time-Based Split (CRISP-DM Phase 4)
    # ---------------------------------------------------------
    print("\n[PHASE 3] Feature Engineering & Indicator Computation...")
    fe = TechnicalFeatureEngine()
    feat_df = fe.transform(clean_df)

    # ---------------------------------------------------------
    # STAGE 3: Layer 1 — On-Chain Smart Money Signal
    # ---------------------------------------------------------
    print("\n[PHASE 4] Building Layer 1: On-Chain Smart Money Signal...")
    l1_engine = Layer1SmartMoneyEngine()
    l1_df = l1_engine.fit_transform(feat_df)

    # ---------------------------------------------------------
    # STAGE 4: Layer 3 — Regime-Adaptive Strategy Classification
    # ---------------------------------------------------------
    print("\n[PHASE 5] Building Layer 3: Regime Classification (GMM 4-Regime)...")
    l3_engine = Layer3RegimeSwitchingEngine()
    l3_df = l3_engine.fit_transform(l1_df)

    # Compute correlation shifts across regimes for Research Question Q3
    merger_regime = MasterMerger(l3_df)
    merger_regime.compute_regime_correlation_shifts(l3_df["regime"])

    # ---------------------------------------------------------
    # STAGE 5: Modeling — Train Layer 1 ML Rebalancer
    # ---------------------------------------------------------
    print("\n[PHASE 6] Training ML Rebalancer Models...")
    splitter = TimeSeriesSplitter()
    train_df, val_df, test_df = splitter.split_train_val_test(l3_df)

    ml_model = MLRebalancerModel()
    ml_model.train(train_df)
    eval_metrics = ml_model.evaluate(test_df)

    # ---------------------------------------------------------
    # STAGE 6: Layer 2 — Explainable AI (SHAP Wrapper)
    # ---------------------------------------------------------
    print("\n[PHASE 7] Building Layer 2: Explainable AI Engine...")
    l2_engine = Layer2ExplainableAIEngine(ml_model.classifier, ml_model.feature_columns)

    # ---------------------------------------------------------
    # STAGE 7: Layer 4 — Early-Warning Anomaly Trigger
    # ---------------------------------------------------------
    print("\n[PHASE 8] Building Layer 4: Early-Warning System...")
    l4_engine = Layer4EarlyWarningEngine(xai_engine=l2_engine)
    master_final_df = l4_engine.fit_transform(l3_df)

    # Save final featured master table
    master_final_df.to_csv(DATA_PROCESSED_DIR / "final_featured_master_table.csv", index=False)

    # ---------------------------------------------------------
    # STAGE 8: Evaluation Suite (Q1, Q2, Q3 & Historical Crashes)
    # ---------------------------------------------------------
    print("\n[PHASE 9] Quantitative Backtesting & Evaluation Suite...")
    cost_model = TransactionCostModel()
    backtester = BacktestEngine(master_final_df, cost_model=cost_model)
    rl_agent = RLAgentRebalancer()

    # Detailed backtest per strategy
    strategies = ["Buy-and-Hold", "Threshold-Based", "Time-Based", "ML-Driven", "Regime-Adaptive", "RL-Agent"]
    backtest_detailed_results = {}
    strategy_returns_map = {}

    for strat in strategies:
        res = backtester.run_strategy_backtest(
            strat,
            ml_model=ml_model,
            regime_engine=l3_engine,
            rl_agent=rl_agent,
            use_dynamic_costs=True
        )
        backtest_detailed_results[strat] = res
        strategy_returns_map[strat] = res["daily_returns"]

    # Comparative Backtest Table
    summary_table = backtester.backtest_all_strategies(
        ml_model=ml_model,
        regime_engine=l3_engine,
        rl_agent=rl_agent
    )
    print("\n--- Strategy Performance Comparison (Section 8.1 / Q1) ---")
    print(summary_table.to_string(index=False))

    # Section 8.5: Block Bootstrap Resampling
    print("\n[*] Running Block Bootstrap Resampling (1,000 runs) for 95% Confidence Intervals...")
    bootstrap_engine = BlockBootstrapEngine(block_size=21, n_bootstraps=1000)
    bootstrap_df = bootstrap_engine.generate_statistical_comparison_table(strategy_returns_map)
    print(bootstrap_df.to_string(index=False))

    # Section 8.2: Historical Crisis Lead-Time Validation
    print("\n[*] Validating Layer 4 Early Warning on Historical Crashes...")
    event_validator = EventValidationEngine(master_final_df)
    lead_time_df = event_validator.generate_lead_time_report()
    print(lead_time_df.to_string(index=False))

    # Section 8.3 & 8.4: Ablation Studies (Q2 & Layer 1 Validation)
    ablation_engine = AblationStudyEngine(train_df, test_df)
    q2_ablation_df = ablation_engine.run_q2_feature_ablation()
    print("\n--- Q2 Feature Ablation (Price-Only vs Full) ---")
    print(q2_ablation_df.to_string(index=False))

    l1_ablation_df = ablation_engine.run_layer1_composite_ablation()
    print("\n--- Layer 1 Composite vs Raw Ingredients Ablation ---")
    print(l1_ablation_df.to_string(index=False))

    # ---------------------------------------------------------
    # STAGE 9: Live System Deployment Step & Fault Tolerance Check
    # ---------------------------------------------------------
    print("\n[PHASE 10] Testing Live Rebalancing System & Degraded Mode Fallback...")
    live_system = LiveRebalancingSystem(
        l1_engine=l1_engine,
        l2_engine=l2_engine,
        l3_engine=l3_engine,
        l4_engine=l4_engine,
        ml_model=ml_model
    )
    latest_row = master_final_df.iloc[-1]
    curr_weights = DEFAULT_TARGET_WEIGHTS.copy()
    
    # Test normal inference
    live_decision = live_system.evaluate_live_step(
        current_date=str(latest_row["date"]),
        feature_row=latest_row,
        current_portfolio_weights=curr_weights,
        simulate_onchain_failure=False
    )
    print(f"\n[+] Live Rebalance Step Executed for {live_decision['date']}:")
    print(f"    Action: {live_decision['action_type']} | Regime: {live_decision['regime']}")
    print(f"    Confidence: {live_decision['confidence_tier']} ({live_decision['confidence_score']:.1%})")
    print(f"    XAI Narrative: {live_decision['explanation']}")

    # Test degraded fallback mode
    degraded_decision = live_system.evaluate_live_step(
        current_date=str(latest_row["date"]),
        feature_row=latest_row,
        current_portfolio_weights=curr_weights,
        simulate_onchain_failure=True
    )
    print(f"\n[+] Degraded Mode Fault-Tolerance Test:")
    print(f"    Is Degraded: {degraded_decision['is_degraded']} | Reason: {degraded_decision['degraded_reason']}")
    print(f"    Routed Fallback Strategy: {degraded_decision['routed_strategy']}")

    # ---------------------------------------------------------
    # STAGE 10: Export to Dashboard Frontend
    # ---------------------------------------------------------
    print("\n[PHASE 11] Exporting System Artifacts to Dashboard...")
    export_path = export_system_data_to_json(
        df_master=master_final_df,
        backtest_results=backtest_detailed_results,
        lead_time_df=lead_time_df,
        ablation_q2_df=q2_ablation_df,
        bootstrap_df=bootstrap_df,
        l1_weights=l1_engine.weights,
        latest_decision=live_decision
    )

    # ---------------------------------------------------------
    # STAGE 11: Write Markdown Evaluation Report
    # ---------------------------------------------------------
    def safe_to_md(df_obj):
        try:
            return df_obj.to_markdown(index=False)
        except Exception:
            return df_obj.to_string(index=False)

    report_file = REPORTS_DIR / "evaluation_summary.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("# Capstone Project Final Evaluation Report\n\n")
        f.write("## 1. Research Question Q1: Strategy Performance Comparison\n\n")
        f.write(safe_to_md(summary_table) + "\n\n")
        f.write("### 95% Confidence Intervals via Block Bootstrap Resampling (1,000 Runs)\n\n")
        f.write(safe_to_md(bootstrap_df) + "\n\n")
        f.write("## 2. Research Question Q2: Predictive Value of On-Chain & Macro Signals\n\n")
        f.write(safe_to_md(q2_ablation_df) + "\n\n")
        f.write("### Layer 1 Composite Smart Money Score vs Raw Metrics\n\n")
        f.write(safe_to_md(l1_ablation_df) + "\n\n")
        f.write("## 3. Layer 4 Early-Warning Historical Crash Lead-Time Validation\n\n")
        f.write(safe_to_md(lead_time_df) + "\n\n")

    print(f"\n[+] Final evaluation report generated at {report_file}")
    print("\n" + "=" * 80)
    print("  ALL PIPELINE PHASES COMPLETED SUCCESSFULLY")
    print("=" * 80)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI-Powered Smart Portfolio Rebalancer Pipeline Driver")
    parser.add_argument("--run-all", action="store_true", default=True, help="Execute end-to-end CRISP-DM pipeline")
    parser.add_argument("--custom-csv", type=str, default=None, help="Path to custom CSV file containing real historical price data")
    parser.add_argument("--synthetic", action="store_true", help="Force offline synthetic data generation (disable real market fetch)")
    args = parser.parse_args()

    use_live_real = not args.synthetic
    run_full_capstone_pipeline(force_live_data=use_live_real, custom_csv_path=args.custom_csv)
