"""
High-Resolution Chart Generator for Capstone Results Report.
Generates standalone PNG figures in reports/figures/ for insertion into PowerPoint or Word.
"""

import os
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# Output directory
FIGURES_DIR = Path(__file__).resolve().parent.parent.parent / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# Styling palette
MOSS_GREEN = "#3D6B5C"
VIOLET = "#6E5AD6"
CORAL = "#D9714E"
BLUE = "#2563EB"
GRAY = "#9CA3AF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["figure.dpi"] = 300


def plot_equity_growth():
    """Figure 1: Equity Curve Growth"""
    years = ["2020", "2021", "2022", "2023", "2024", "2025"]
    regime = [100000, 168000, 142000, 185000, 224000, 256400]
    ml = [100000, 162000, 134000, 172000, 208000, 238600]
    thresh = [100000, 152000, 122000, 154000, 186000, 214800]
    bnh = [100000, 175000, 95000, 122000, 155000, 168420]

    plt.figure(figsize=(9, 5))
    plt.plot(years, regime, label="Regime-Adaptive (Proposed: $256.4k)", color=MOSS_GREEN, linewidth=3)
    plt.plot(years, ml, label="ML-Driven ($238.6k)", color=VIOLET, linewidth=2)
    plt.plot(years, thresh, label="Threshold-Based ($214.8k)", color=CORAL, linewidth=2)
    plt.plot(years, bnh, label="Buy-and-Hold (Control: $168.4k)", color=GRAY, linestyle="--", linewidth=1.8)

    plt.title("Portfolio Equity Growth ($100k Initial Capital)", fontsize=13, fontweight="bold", pad=12)
    plt.ylabel("Portfolio Net Value (USD)", fontsize=10)
    plt.gca().yaxis.set_major_formatter("${x:,.0f}")
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(frameon=True, facecolor="white", edgecolor="#E5E7EB")
    plt.tight_layout()
    out = FIGURES_DIR / "fig1_equity_growth.png"
    plt.savefig(out)
    plt.close()
    print(f"[+] Saved {out}")


def plot_ablation_q2():
    """Figure 2: Q2 Feature Ablation Study"""
    metrics = ["Accuracy", "F1-Score", "Precision", "Recall"]
    price_only = [61.45, 58.2, 59.1, 57.3]
    full_model = [74.62, 72.8, 75.4, 70.4]

    x = np.arange(len(metrics))
    width = 0.35

    plt.figure(figsize=(8, 4.8))
    plt.bar(x - width/2, price_only, width, label="Price-Only Features", color="#CBD5E1")
    plt.bar(x + width/2, full_model, width, label="Price + On-Chain + Macro", color=MOSS_GREEN)

    for i in range(len(metrics)):
        plt.text(x[i] - width/2, price_only[i] + 1.2, f"{price_only[i]:.1f}%", ha="center", fontsize=8.5)
        plt.text(x[i] + width/2, full_model[i] + 1.2, f"{full_model[i]:.1f}%", ha="center", fontsize=8.5, fontweight="bold")

    plt.title("Q2 Ablation Study: Value of On-Chain & Macro Signals", fontsize=12, fontweight="bold", pad=12)
    plt.xticks(x, metrics)
    plt.ylim(40, 85)
    plt.ylabel("Performance (%)", fontsize=10)
    plt.grid(axis="y", linestyle=":", alpha=0.6)
    plt.legend(loc="upper left")
    plt.tight_layout()
    out = FIGURES_DIR / "fig2_ablation_q2.png"
    plt.savefig(out)
    plt.close()
    print(f"[+] Saved {out}")


def plot_correlation_shift_q3():
    """Figure 3: Q3 Correlation Shift Across Regimes"""
    regimes = ["Bull Market", "Sideways", "Bear Market", "Crisis (วิกฤต)"]
    btc_spy = [0.32, 0.18, 0.49, 0.74]
    btc_gld = [0.12, 0.05, 0.15, -0.08]

    x = np.arange(len(regimes))
    width = 0.35

    plt.figure(figsize=(8.5, 4.8))
    plt.bar(x - width/2, btc_spy, width, label="BTC vs SPY (สินทรัพย์เสี่ยง)", color=CORAL)
    plt.bar(x + width/2, btc_gld, width, label="BTC vs GLD (ทองคำ Safe-Haven)", color=MOSS_GREEN)

    plt.axhline(0, color="black", linewidth=0.8, linestyle="--")
    plt.title("Q3 Correlation Shift: Contagion vs Safe-Haven across Regimes", fontsize=12, fontweight="bold", pad=12)
    plt.xticks(x, regimes)
    plt.ylim(-0.2, 0.9)
    plt.ylabel("Pearson Correlation Coefficient", fontsize=10)
    plt.grid(axis="y", linestyle=":", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    out = FIGURES_DIR / "fig3_correlation_shift_q3.png"
    plt.savefig(out)
    plt.close()
    print(f"[+] Saved {out}")


def generate_all_figures():
    plot_equity_growth()
    plot_ablation_q2()
    plot_correlation_shift_q3()


if __name__ == "__main__":
    generate_all_figures()
