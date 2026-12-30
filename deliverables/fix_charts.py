"""Fix chart title margin and create a crisp dark-theme dashboard layout figure using real NVDA data."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

OUT = Path(r"C:\Users\neela\.gemini\antigravity\scratch\universal-stock-ai\deliverables\assets")
sk = OUT / "screenshot_home_dashboard.png"
if sk.exists():
    sk.unlink()

data = json.loads((OUT / "real_results.json").read_text(encoding="utf-8"))
df_eval = pd.DataFrame(data["eval_5d"])

NAVY, INDIGO, EMERALD, ROSE, GRAY = "#0F172A", "#4F46E5", "#059669", "#E11D48", "#64748B"

# 1. Fixed fig_model_metrics_chart.png (no title clipping)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.8), dpi=220)
s1 = df_eval.sort_values("RMSE", ascending=True)
bar_c = [ROSE if "Ensemble" in str(m) else (GRAY if m == "Naive Baseline" else INDIGO) for m in s1["Model"]]
ax1.barh(s1["Model"], s1["RMSE"], color=bar_c, alpha=0.88)
ax1.invert_yaxis()
ax1.set_title("5-Day RMSE (Lower is Better)", fontsize=10, fontweight="bold", color=NAVY)
ax1.set_xlabel("RMSE (USD)")
for i, v in enumerate(s1["RMSE"]):
    ax1.text(v + 0.25, i, f"${v:.2f}", va="center", fontsize=7.4, color=NAVY)
ax1.set_xlim(0, s1["RMSE"].max() + 3.8)
ax1.grid(axis="x", alpha=0.3, ls="--")

s2 = df_eval[df_eval["Model"] != "Naive Baseline"].sort_values("Dir. Acc. (%)", ascending=False)
bar_c2 = [ROSE if "Ensemble" in str(m) else EMERALD for m in s2["Model"]]
ax2.barh(s2["Model"], s2["Dir. Acc. (%)"], color=bar_c2, alpha=0.88)
ax2.invert_yaxis()
ax2.axvline(50, color=GRAY, ls="--", lw=1.0)
ax2.set_title("5-Day Directional Accuracy (%)", fontsize=10, fontweight="bold", color=NAVY)
ax2.set_xlabel("Directional Accuracy (%)")
for i, v in enumerate(s2["Dir. Acc. (%)"]):
    ax2.text(v + 0.7, i, f"{v:.1f}%", va="center", fontsize=7.4, color=NAVY)
ax2.set_xlim(0, max(72, s2["Dir. Acc. (%)"].max() + 14))
ax2.grid(axis="x", alpha=0.3, ls="--")

fig.suptitle("Out-of-Sample Model Performance — NVDA (5-Day Horizon, Unseen Test Split)",
             fontsize=11.6, fontweight="bold", color=NAVY, y=0.97)
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(OUT / "fig_model_metrics_chart.png", dpi=220, facecolor="white")
plt.close(fig)

# 2. Dashboard Interface Layout Overview (real NVDA values)
fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=220)
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)
ax.axis("off")
fig.patch.set_facecolor("#0B0F19")

# Sidebar
ax.add_patch(FancyBboxPatch((1.5, 2), 20, 56, boxstyle="round,pad=0.3,rounding_size=1.2",
                            facecolor="#0D121D", edgecolor="#1E293B", lw=1.2))
ax.text(11.5, 54.2, "STOCK MARKET\nANALYSIS & PREDICTION", ha="center", va="center",
        fontsize=7.8, fontweight="bold", color="#F8FAFC")
ax.text(11.5, 49.7, "Statistical • ML • DL", ha="center", va="center", fontsize=6.4, color="#38BDF8")

nav = ["Home Dashboard", "Stock Search", "Stock Analysis", "AI Prediction",
       "Model Comparison", "Performance Eval", "Prediction History", "Watchlist"]
for i, n in enumerate(nav):
    yy = 45.2 - i * 4.0
    fc = "#1E293B" if i == 3 else "none"
    ec = "#38BDF8" if i == 3 else "none"
    ax.add_patch(FancyBboxPatch((3, yy - 1.4), 17, 2.9, boxstyle="round,pad=0.1,rounding_size=0.6",
                                facecolor=fc, edgecolor=ec, lw=0.8))
    ax.text(4.2, yy, f"●  {n}" if i == 3 else f"○  {n}", va="center", fontsize=7.0,
            color="#F8FAFC" if i == 3 else "#94A3B8", fontweight="bold" if i == 3 else "normal")

# Active stock card
ax.add_patch(FancyBboxPatch((3, 4.5), 17, 8.6, boxstyle="round,pad=0.2,rounding_size=0.8",
                            facecolor="#131926", edgecolor="#232D42", lw=1))
ax.text(4.2, 11.4, "ACTIVE STOCK", fontsize=5.8, color="#38BDF8", fontweight="bold")
ax.text(4.2, 9.2, "NVDA  (NASDAQ)", fontsize=7.8, color="#F8FAFC", fontweight="bold")
ax.text(4.2, 6.8, f"${data['last_close']:.2f}  •  3Y Data", fontsize=7.1, color="#10B981", fontweight="bold")

# Main hero bar
ax.add_patch(FancyBboxPatch((23.5, 49.5), 74.5, 8.5, boxstyle="round,pad=0.3,rounding_size=1.2",
                            facecolor="#131D33", edgecolor="#2B3956", lw=1.2))
ax.text(26, 55.2, "STOCK MARKET ANALYSIS & PREDICTION", fontsize=11.2, fontweight="bold", color="#F8FAFC")
ax.text(26, 51.9, "Using Statistical, Machine Learning and Deep Learning Techniques  |  Live YFinance API  •  SQLite Audit",
        fontsize=7.0, color="#94A3B8")

# 4 Forecast KPI cards
fc_items = [
    ("1D Forecast", data["forecasts"]["1"]),
    ("5D Forecast", data["forecasts"]["5"]),
    ("10D Forecast", data["forecasts"]["10"]),
    ("30D Forecast", data["forecasts"]["30"]),
]
for i, (lbl, fd) in enumerate(fc_items):
    xx = 23.5 + i * 19.0
    ax.add_patch(FancyBboxPatch((xx, 39.2), 17.5, 8.5, boxstyle="round,pad=0.2,rounding_size=0.9",
                                facecolor="#131926", edgecolor="#232D42", lw=1.0))
    ax.text(xx + 1.4, 45.8, lbl.upper(), fontsize=6.4, color="#8B98B1", fontweight="bold")
    ax.text(xx + 1.4, 42.8, f"${fd['price']:.2f}", fontsize=10.8, color="#F8FAFC", fontweight="bold")
    c_ret = "#10B981" if fd["ret_pct"] >= 0 else "#EF4444"
    ax.text(xx + 1.4, 40.4, f"{fd['ret_pct']:+.2f}% (90% CI)", fontsize=6.5, color=c_ret, fontweight="bold")

# Analyst Brief Card
ax.add_patch(FancyBboxPatch((23.5, 29.0), 74.5, 8.6, boxstyle="round,pad=0.2,rounding_size=0.9",
                            facecolor="#131B2E", edgecolor="#F472B6", lw=1.2))
ax.text(26, 35.6, "AI Financial Market Analyst — Deterministic Report", fontsize=8.8, fontweight="bold", color="#F472B6")
ax.text(26, 32.7,
        f"NVDA Stance: {data['analyst_stance']}  |  Technical Bias: {data['tech_summary']['bias']}  |  "
        f"RSI(14): {data['tech_summary']['rsi']:.1f}  |  Ann. Vol: {data['tech_summary']['vol_ann_pct']:.1f}%",
        fontsize=7.3, color="#E2E8F0")
ax.text(26, 30.3,
        "Generated strictly from live ML/DL model consensus, empirical 90% uncertainty ranges & technical indicators.",
        fontsize=6.6, color="#94A3B8")

# Bottom twin panels
ax.add_patch(FancyBboxPatch((23.5, 3.2), 46.0, 24.0, boxstyle="round,pad=0.2,rounding_size=0.9",
                            facecolor="#131926", edgecolor="#232D42", lw=1.0))
ax.text(26, 25.0, "Interactive Plotly Fan Chart (Historical + 1D/5D/10D/30D Ensemble)",
        fontsize=7.7, fontweight="bold", color="#E2E8F0")
xs = np.linspace(26, 55.5, 35)
ys = 11.5 + np.sin(xs * 0.45) * 2.8 + np.linspace(0, 4.2, 35)
ax.plot(xs, ys, color="#38BDF8", lw=2.0)
fx = np.array([55.5, 58.5, 61.5, 64.5, 67.5])
fy = np.array([ys[-1], ys[-1] + 0.3, ys[-1] - 0.3, ys[-1] + 0.2, ys[-1] + 2.6])
ax.fill_between(fx, fy - np.array([0, 1.1, 2.1, 3.0, 4.6]), fy + np.array([0, 1.1, 2.1, 3.0, 4.6]),
                color="#F472B6", alpha=0.22)
ax.plot(fx, fy, color="#F472B6", lw=2.2, marker="D", markersize=3.8)
ax.axvline(55.5, ymin=0.12, ymax=0.38, color="#64748B", ls="--", lw=0.9)

ax.add_patch(FancyBboxPatch((71.2, 3.2), 26.8, 24.0, boxstyle="round,pad=0.2,rounding_size=0.9",
                            facecolor="#131926", edgecolor="#232D42", lw=1.0))
ax.text(73.2, 25.0, "Top Models (5D RMSE)", fontsize=7.8, fontweight="bold", color="#E2E8F0")
top5 = data["eval_5d"][:5]
for i, row in enumerate(top5):
    yy = 21.0 - i * 3.5
    bar_w = min(22.0, max(5.5, (row["RMSE"] / 16.0) * 19.0))
    ax.text(73.2, yy + 0.9, f"{row['Model']} — ${row['RMSE']:.2f}", fontsize=6.4, color="#CBD5E1")
    ax.add_patch(FancyBboxPatch((73.2, yy - 0.9), bar_w, 1.2,
                                boxstyle="round,pad=0.05,rounding_size=0.3",
                                facecolor="#10B981" if i == 0 else "#818CF8", edgecolor="none"))

ax.text(60.5, 1.1,
        "Illustrative Streamlit Dashboard Layout (http://localhost:8501) — Real NVDA Run Metrics Displayed",
        ha="center", fontsize=6.5, color="#64748B", style="italic")

fig.tight_layout(pad=0.2)
fig.savefig(OUT / "fig_dashboard_overview.png", dpi=220, facecolor="#0B0F19")
plt.close(fig)
print("OK_FIXED_AND_OVERVIEW")
