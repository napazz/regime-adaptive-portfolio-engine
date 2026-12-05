# AI-Powered Smart Portfolio Rebalancing System
**Digital Arts and Science Capstone Project — Suranaree University of Technology**

An autonomous multi-asset portfolio rebalancing architecture across **Cryptocurrency** (BTC, ETH, SOL), **Equities & FX** (SPY, DXY, VIX), and **Commodities** (GLD, SLV, USO, UNG, CPER).

Unlike conventional static robo-advisors, this system implements **4 systemic innovation layers**, where each layer strictly depends on and consumes the outputs of the layer beneath it.

---

## 1. System Architecture — 4 Interdependent Layers

```
┌─────────────────────────────────────────────────────────────┐
│ Layer 4: EARLY-WARNING SYSTEM                               │
│ Combines signals from Layers 1-3 -> Proactive Crash Alert   │
│ Velocity RoC (Layer 1) + Crisis Posterior (Layer 3) + XAI   │
└──────────────────────────────▲──────────────────────────────┘
┌──────────────────────────────┴──────────────────────────────┐
│ Layer 3: REGIME-ADAPTIVE STRATEGY SWITCHING                 │
│ Detects market regime (Bull/Bear/Sideways/Crisis) via GMM   │
│ using Layer 1's Smart Money Score, then routes strategy     │
└──────────────────────────────▲──────────────────────────────┘
┌──────────────────────────────┴──────────────────────────────┐
│ Layer 2: EXPLAINABLE AI (XAI)                               │
│ SHAP TreeExplainer on Layer 1's model -> generates natural- │
│ language reasoning & confidence score for every decision    │
└──────────────────────────────▲──────────────────────────────┘
┌──────────────────────────────┴──────────────────────────────┐
│ Layer 1: ON-CHAIN SMART MONEY SIGNAL                        │
│ Foundation — K-Means wallet clustering + Random Forest      │
│ feature-weighted composite score (Exchange Flow, SOPR, etc.)│
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Research Questions (Locked Business Objectives)

1. **Q1: Which rebalancing strategy delivers the best risk-adjusted return?**
   - Compares *Buy-and-Hold*, *Threshold-Based* (5% drift), *Time-Based* (Monthly), *Layer 1 ML-Driven*, and *Layer 3 Regime-Adaptive*.
   - Rigorously tested under both flat fees (0.10%) and dynamic volatility/regime-scaled transaction cost models, backed by 1,000 block bootstrap resamples for 95% Confidence Intervals.
2. **Q2: Which factors most influence the rebalance decision?**
   - Empirical feature ablation comparing Price-Only models against Price + On-Chain + Macro models.
   - Validation of the composite Smart Money Score against raw SOPR and Exchange Netflow alone.
3. **Q3: How does correlation between asset classes shift across market regimes?**
   - Dynamic correlation matrices computed across Bull, Bear, Sideways, and Crisis regimes (COVID Crash, FTX Collapse, Rate Hike cycles).

---

## 3. Project Structure

```
smart_portfolio_rebalancer/
├── config/
│   ├── __init__.py
│   └── settings.py               # Central asset tickers, date ranges, regime configs, fee parameters
├── data/
│   ├── raw/                      # Downloaded / raw CSV files
│   └── processed/                # Cleaned, resampled, scaled, and merged datasets
├── src/
│   ├── data_collection/
│   │   ├── collect_crypto.py     # CoinGecko / Yahoo Finance collector
│   │   ├── collect_traditional.py# yfinance (SPY, DXY, VIX, GLD, SLV, USO, UNG, CPER)
│   │   ├── collect_onchain.py    # Glassnode on-chain metrics (Inflow, SOPR, Active Addr)
│   │   ├── collect_macro.py      # FRED macro metrics (Fed Funds, CPI, 10Y Yield)
│   │   ├── dune_queries.sql      # Dune Analytics DeFi SQL queries
│   │   └── data_pipeline.py      # Master orchestrator & historical fallback synthesizer
│   ├── data_preparation/
│   │   ├── preprocessor.py       # Daily resampling, missing gap flags (is_imputed), Z-score scaling
│   │   └── master_merger.py      # Master wide DataFrame alignment & correlation analysis
│   ├── feature_engineering/
│   │   ├── technical_features.py # Return windows (5d, 10d, 20d), 30d rolling vol, momentum, drift
│   │   └── time_split.py         # Time-based & Walk-Forward cross-validation splitters
│   ├── layers/
│   │   ├── layer1_smart_money.py # K-Means wallet clustering & RF-weighted Composite Smart Money Score
│   │   ├── layer2_xai.py         # SHAP TreeExplainer, NL explanation generator, confidence scoring
│   │   ├── layer3_regime.py      # GMM 4-regime classifier, centroid semantic labeling & strategy router
│   │   └── layer4_early_warning.py# Smart money RoC + Crisis probability early-warning trigger
│   ├── models/
│   │   ├── baselines.py          # Buy-and-Hold, Threshold-Based (5% drift), Time-Based (monthly)
│   │   ├── cost_model.py         # Volatility & regime-scaled transaction fee model
│   │   ├── ml_rebalancer.py      # XGBoost / Gradient Boosting classifier & delta regressor
│   │   └── rl_agent.py           # Custom Gym Environment & Policy Rebalancing Agent
│   ├── evaluation/
│   │   ├── backtest_engine.py    # Multi-asset portfolio simulator (Sharpe, Drawdown, Calmar, Turnover)
│   │   ├── statistical_tests.py  # Block bootstrap resampling & 95% confidence intervals
│   │   ├── ablation_study.py     # Q2 & Composite vs Raw metric ablation experiments
│   │   └── event_validation.py   # Historical crash lead-time validation (COVID, FTX, Rate Hikes)
│   └── deployment/
│       ├── live_system.py        # System runner with degraded mode handling (on-chain failure fallback)
│       └── export_dashboard.py   # Formats real evaluation outputs into JSON for dashboard prototype
├── dashboard/
│   ├── index.html                # Standalone 5-page interactive dashboard
│   └── dashboard_data.json       # Live exported model and backtest artifacts
├── reports/                      # Generated evaluation markdown and correlation tables
├── tests/
│   └── test_pipeline.py          # Unit & integration test suite
├── main.py                       # Master CLI pipeline driver
└── requirements.txt              # Project dependencies
```

---

## 4. Quick Start & Execution

### 1. Setup Environment
```bash
pip install -r requirements.txt
```

### 2. Run the Full End-to-End Pipeline
```bash
python main.py --run-all
```
This single command executes:
1. Data collection & ingestion (with seamless offline calibrated historical generation when API keys are not provided).
2. Daily calendar alignment, gap imputation tracking (`is_imputed`), and Z-score standardization.
3. Feature engineering (technical momentum, volatility, target drift).
4. Layer 1 Smart Money Score calculation via K-Means and Random Forest feature importance.
5. Layer 3 GMM 4-regime classification (Bull, Bear, Sideways, Crisis).
6. Layer 1 ML rebalancer training.
7. Layer 2 SHAP explainability narrative generation.
8. Layer 4 early-warning signal synthesis and lead-time evaluation.
9. Portfolio backtesting across all 6 strategies under flat and dynamic fees.
10. Block bootstrap resampling (1,000 runs) with 95% Confidence Intervals.
11. Q2 and Layer 1 ablation studies.
12. Live inference testing with degraded-mode fault tolerance verification.
13. Exporting all artifacts to `dashboard/dashboard_data.json`.

### 3. Run Unit Tests
```bash
python -m unittest discover -s tests -v
```

### 4. Launch the Interactive Dashboard
Open `dashboard/index.html` in any web browser to view the 5-page UI populated with real model and backtest data.

---

## 5. Key Innovations & Methodological Safeguards

- **No Data Leakage:** Z-score scalers and GMM regime models are fit strictly on training splits ($\le$ 2023-12-31) and applied out-of-sample.
- **Realistic Friction:** Incorporates a volatility & regime-scaled fee model ($Cost = Vol \times Base \times (1 + k \cdot \sigma_{30d}) \times RegimeMultiplier$).
- **Statistically Defensible:** 95% Confidence Intervals via block bootstrap resampling prevent overstating single backtest path results.
- **Explainable & Trustworthy:** Every single rebalance recommendation produces natural-language SHAP rationales accompanied by a confidence indicator.
- **Fault-Tolerant Degraded Mode:** If on-chain data feeds go offline, Layer 3 automatically falls back to conservative Threshold-Based rebalancing with an audit flag.
