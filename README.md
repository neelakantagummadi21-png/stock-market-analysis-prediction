# STOCK MARKET ANALYSIS & PREDICTION
### Using Statistical, Machine Learning and Deep Learning Techniques

![Dashboard Overview](deliverables/assets/fig_dashboard_overview.png)

An end-to-end Data Science & Machine Learning web application that automatically retrieves live stock market data for **Indian (NSE/BSE)** and **International (NASDAQ, NYSE, LSE, TSE, HKEX, TSX, ASX, XETRA)** equities, performs technical analysis, trains **11 Statistical, ML, and Deep Learning models**, combines them via **two Ensemble strategies**, benchmarks accuracy strictly on unseen chronological test splits, logs predictions to SQLite for **real-world historical verification**, and generates a grounded **AI Financial Market Analyst** brief.

> Developed for **A.V. College of Arts, Science & Commerce (Autonomous) — R25 MDS-308 Mini Project** (M.Sc. Data Science, Sem III, 2026–2027).

---

## Academic Deliverables

| Deliverable | Format | Details |
| :--- | :---: | :--- |
| [Project Report (Editable)](deliverables/STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.docx) | `.docx` | 51 pages · 39 chapters + 5 appendices · Auto-updated TOC |
| [Project Report (Print-Ready)](deliverables/STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.pdf) | `.pdf` | Exact 50 A4 pages · 22 figures & 25 tables |
| [Presentation Deck (Editable)](deliverables/STOCK_MARKET_ANALYSIS_AND_PREDICTION_PRESENTATION.pptx) | `.pptx` | 20 widescreen slides · Speaker notes on every slide |
| [Slides PDF Backup](deliverables/PRESENTATION_SLIDES_BACKUP.pdf) | `.pdf` | Instant preview of all 20 slides |

---

## System Architecture

![System Architecture](deliverables/assets/fig_system_architecture.png)

---

## Key Features

- **Zero CSV Uploads:** Enter any company name or ticker symbol (e.g., `NVIDIA`, `NVDA`, `Reliance`, `TCS`, `Infosys`, `Apple`) and historical OHLCV + fundamentals are fetched automatically via `yfinance`.
- **Multi-Exchange Coverage:** Built-in fuzzy catalog + live Yahoo Finance Search API covering NSE, BSE, NASDAQ, NYSE, LSE, TSE, HKEX, TSX, ASX, and XETRA.
- **Technical Analysis Suite:** SMA (10/20/50/100/200), EMA (9/12/20/26/50), RSI (14), MACD (12/26/9), Bollinger Bands, ATR, Stochastic Oscillator, ADX, OBV, Volatility, Support/Resistance, and an objective technical scorecard.
- **11 Base Forecasting Models + 2 Ensembles:**
  - **Statistical:** `ARIMA` (AIC order selection on log prices with leak-free Kalman filter state appending)
  - **Machine Learning:** `Linear Regression (Ridge)`, `Random Forest`, `XGBoost`, `LightGBM`, `SVR`
  - **Deep Learning (PyTorch):** `LSTM`, `GRU`, `BiLSTM (Attention)`, `CNN-LSTM`, `Transformer`
  - **Ensembles:** `Inverse-RMSE Weighted Average` + `Regularized Ridge Meta-Model (positive convex weights)` with empirical **90% uncertainty intervals**
- **Multi-Horizon Forecasting:** Next Trading Day (`1D`), `5D`, `10D`, and `30D` horizons.
- **Leak-Free ML Engineering:** Chronological `70% / 15% / 15%` Train / Validation / Test splits, scalers fit strictly on training data, stationary forward-return targets reconstructed to prices, and benchmarking against a **Naive Random Walk baseline**.
- **Historical Prediction Verification:** Saves forecasts to SQLite (`data/stock_ai.db`) and checks due predictions against actual market closing prices to measure realized MAE, MAPE, and Directional Accuracy over time.
- **AI Financial Market Analyst:** Deterministic natural-language brief derived exclusively from actual model predictions, inter-model consensus, technical indicators, and risk metrics.

---

## Dashboard Pages

1. **Home Dashboard** — Indian & International market index overview with sparklines, featured movers, recent searches, and quick launch.
2. **Stock Search** — Fuzzy & live ticker lookup, exchange filter, fundamentals, preprocessing report, CSV export.
3. **Stock Analysis** — Candlestick charts, overlays (SMA/EMA/Bollinger Bands), volume, RSI/MACD oscillators, technical scorecard, return distribution.
4. **AI Prediction** — Model suite selector, training depth presets, ensemble forecast fan chart with 90% confidence bands, individual predictions matrix, AI Financial Market Analyst card.
5. **Model Comparison** — Head-to-head matchups (`ARIMA vs XGBoost`, `RF vs LSTM`, `GRU vs Transformer`), ensemble weight charts, DL convergence curves, ML feature importances, ARIMA diagnostics.
6. **Performance Evaluation** — MAE, RMSE, MAPE, Directional Accuracy, R², Mean Bias, Naive Baseline comparison, error residual histograms, multi-horizon leaderboard.
7. **Prediction History** — SQLite log browser, one-click verification against realized Yahoo Finance closing prices, realized error timeline, CSV export.
8. **Watchlist** — Saved Indian & Global stocks with live quotes, 1D/1M moves, mini sparklines, notes, and quick analyze actions.

---

## Project Structure

```
stock-market-analysis-prediction/
├── app.py                          # Main Streamlit entrypoint & sidebar routing
├── StockAI_Demo.ipynb              # 10-cell Jupyter Notebook (with embedded dashboard)
├── run.bat                         # One-click Windows launcher
├── requirements.txt                # Python dependencies
├── README.md
├── data/
│   └── stock_ai.db                 # SQLite DB (auto-created locally, gitignored)
├── deliverables/
│   ├── STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.docx
│   ├── STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.pdf
│   ├── STOCK_MARKET_ANALYSIS_AND_PREDICTION_PRESENTATION.pptx
│   ├── PRESENTATION_SLIDES_BACKUP.pdf
│   ├── assets/                     # Diagrams, live charts & illustrations
│   └── build_*.py / generate_*.py  # Reproducible report & slide build scripts
├── tests/
│   └── smoke_test.py               # End-to-end verification script
└── src/
    ├── config.py                   # Catalog, exchanges, horizons, colors
    ├── database.py                 # SQLite persistence layer
    ├── stock_identifier.py         # Module 1: Stock Identification
    ├── data_collector.py           # Module 2: Automatic Data Collection
    ├── preprocessing.py            # Module 3: Cleaning, Feature Eng., Splits
    ├── technical_analysis.py       # Module 4: Technical Indicators & Signals
    ├── models/
    │   ├── statistical_models.py   # ARIMA with AIC order search
    │   ├── ml_models.py            # Module 5: 5 Tabular ML Models
    │   ├── dl_models.py            # Module 6: 5 PyTorch Deep Learning Models
    │   └── ensemble.py             # Module 7: Weighted & Ridge Meta-Model Ensembles
    ├── evaluation.py               # Module 8: Metrics & Naive Baseline
    ├── ai_analyst.py               # Deterministic AI Financial Market Analyst
    ├── verification.py             # Historical Prediction Verification
    ├── pipeline.py                 # End-to-End Orchestrator
    ├── charts.py                   # Interactive Plotly Charts
    └── ui/                         # 8 Modular Streamlit Dashboard Pages
```

---

## Sample Benchmark Results (Live NVDA 3Y Run)

![Actual vs Predicted NVDA](deliverables/assets/fig_actual_vs_pred.png)

*Preliminary unseen chronological test split (106 samples, 5-trading-day horizon, Fast preset): `Transformer` achieved RMSE **\$12.54** (MAPE **5.06%**, Directional Accuracy **55.7%**), beating the Naive Random Walk baseline RMSE of **\$13.01**. Additional tickers and optional `XGBoost` results can be generated locally.*

---

## Running Locally

```bash
git clone https://github.com/neelakantagummadi21-png/stock-market-analysis-prediction.git
cd stock-market-analysis-prediction
pip install -r requirements.txt
streamlit run app.py
```

The application opens at `http://localhost:8501` (or double-click `run.bat` on Windows).

### Running in JupyterLab / Jupyter Notebook

```bash
jupyter lab
```

Open `StockAI_Demo.ipynb` and run Cells 1–9 (Cell 9 embeds the live Streamlit dashboard directly inside Jupyter via `IFrame`).

> **Notes:**
> - Deep Learning architectures (`LSTM`, `GRU`, `BiLSTM`, `CNN-LSTM`, `Transformer`) are implemented in **PyTorch**, which supports Python 3.14 natively on Windows and automatically uses CUDA if available (otherwise CPU).
> - `XGBoost` is optional and auto-detected at runtime — if skipped during install, run `pip install xgboost` to enable the 11th base model.
> - **Disclaimer:** Model outputs are probabilistic estimates for research and educational use only — not financial advice.
