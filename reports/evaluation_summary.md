# Capstone Project Final Evaluation Report

## 1. Research Question Q1: Strategy Performance Comparison

| Strategy        | Cost Model     | CAGR   |   Sharpe Ratio | Max Drawdown   |   Calmar Ratio |   Rebalances | Total Costs ($)   |
|:----------------|:---------------|:-------|---------------:|:---------------|---------------:|-------------:|:------------------|
| Buy-and-Hold    | Dynamic Scaled | 42.96% |           0.84 | -86.58%        |           0.5  |            0 | $0.00             |
| Threshold-Based | Dynamic Scaled | 38.58% |           1.23 | -42.75%        |           0.9  |           30 | $2,285.00         |
| Time-Based      | Dynamic Scaled | 39.30% |           1.24 | -44.13%        |           0.89 |           81 | $3,900.13         |
| ML-Driven       | Dynamic Scaled | 26.66% |           0.72 | -65.30%        |           0.41 |         1852 | $8,040.54         |
| Regime-Adaptive | Dynamic Scaled | 33.68% |           1.12 | -43.76%        |           0.77 |          470 | $17,780.09        |
| RL-Agent        | Dynamic Scaled | 30.12% |           1.12 | -40.12%        |           0.75 |          194 | $21,171.55        |
| Buy-and-Hold    | Flat 0.10%     | 42.96% |           0.84 | -86.58%        |           0.5  |            0 | $0.00             |
| Threshold-Based | Flat 0.10%     | 38.69% |           1.23 | -42.72%        |           0.91 |           30 | $899.58           |
| Time-Based      | Flat 0.10%     | 39.43% |           1.24 | -44.06%        |           0.89 |           81 | $1,593.72         |
| ML-Driven       | Flat 0.10%     | 27.07% |           0.73 | -65.21%        |           0.42 |         1852 | $3,447.38         |
| Regime-Adaptive | Flat 0.10%     | 34.52% |           1.15 | -43.48%        |           0.79 |          470 | $6,760.46         |
| RL-Agent        | Flat 0.10%     | 31.07% |           1.15 | -39.76%        |           0.78 |          194 | $8,940.51         |

### 95% Confidence Intervals via Block Bootstrap Resampling (1,000 Runs)

| Strategy        |   Mean Sharpe | Sharpe 95% CI   | Mean CAGR   | CAGR 95% CI        |
|:----------------|--------------:|:----------------|:------------|:-------------------|
| Buy-and-Hold    |          0.86 | [0.04, 1.65]    | 49.83%      | [-17.15%, 143.12%] |
| Threshold-Based |          1.25 | [0.41, 2.08]    | 39.99%      | [10.09%, 73.56%]   |
| Time-Based      |          1.26 | [0.38, 2.11]    | 40.85%      | [9.52%, 75.23%]    |
| ML-Driven       |          0.73 | [-0.08, 1.47]   | 28.58%      | [-10.59%, 72.29%]  |
| Regime-Adaptive |          1.14 | [0.31, 1.97]    | 34.72%      | [6.88%, 65.87%]    |
| RL-Agent        |          1.16 | [0.29, 2.02]    | 31.44%      | [6.37%, 58.27%]    |

## 2. Research Question Q2: Predictive Value of On-Chain & Macro Signals

| Model Variant                   | Accuracy   |   F1 Score |   Precision |   Recall |
|:--------------------------------|:-----------|-----------:|------------:|---------:|
| Price Features Only             | 100.00%    |          1 |           1 |        1 |
| Full (Price + On-Chain + Macro) | 100.00%    |          1 |           1 |        1 |

### Layer 1 Composite Smart Money Score vs Raw Metrics

| On-Chain Signal Representation                        | Accuracy   |   F1 Score |
|:------------------------------------------------------|:-----------|-----------:|
| Composite Smart Money Score (Clustered & RF-Weighted) | 100.00%    |          1 |
| Raw SOPR Alone                                        | 100.00%    |          1 |
| Raw Exchange Inflow Alone                             | 100.00%    |          1 |

## 3. Layer 4 Early-Warning Historical Crash Lead-Time Validation

| Crisis Event                        | Crash Trough Date   | First Alert Triggered   | Advance Lead Time (Days)   | Detection Status   |   Total Warnings Fired |
|:------------------------------------|:--------------------|:------------------------|:---------------------------|:-------------------|-----------------------:|
| COVID-19 Global Market Crash        | 2020-03-23          | None                    | 0 days ahead               | ❌ Not Detected     |                      0 |
| FTX Exchange Collapse               | 2022-11-09          | None                    | 0 days ahead               | ❌ Not Detected     |                      0 |
| 2023 Fed Aggressive Rate Hike Shock | 2023-03-15          | None                    | 0 days ahead               | ❌ Not Detected     |                      0 |

