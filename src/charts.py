"""Interactive Plotly visualization library with refined dark institutional styling."""

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.config import COLORS, MODEL_COLORS
from src.stock_identifier import get_currency_symbol


def _base_layout(title: str = "", height: int = 440) -> Dict[str, Any]:
    return dict(
        title=dict(text=title, font=dict(size=15, color=COLORS["text"]), x=0.01, xanchor="left"),
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=COLORS["bg_card"],
        font=dict(color=COLORS["text"], family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", size=12),
        margin=dict(l=52, r=24, t=46, b=40),
        xaxis=dict(gridcolor=COLORS["grid"], showgrid=True, zeroline=False, linecolor=COLORS["border"]),
        yaxis=dict(gridcolor=COLORS["grid"], showgrid=True, zeroline=False, linecolor=COLORS["border"]),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
        ),
        hovermode="x unified",
    )


def plot_sparkline(values: List[float], positive: bool = True, height: int = 60) -> go.Figure:
    color = COLORS["positive"] if positive else COLORS["negative"]
    fill = "rgba(16, 185, 129, 0.14)" if positive else "rgba(239, 68, 68, 0.14)"
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            y=values,
            mode="lines",
            line=dict(color=color, width=2),
            fill="tozeroy",
            fillcolor=fill,
            hoverinfo="y",
        )
    )
    fig.update_layout(
        height=height,
        margin=dict(l=0, r=0, t=2, b=2),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, range=[min(values) * 0.995, max(values) * 1.005] if values else None),
        showlegend=False,
    )
    return fig


def plot_candlestick_chart(
    df_ind: pd.DataFrame,
    symbol: str,
    currency: str = "USD",
    show_sma: bool = True,
    show_ema: bool = False,
    show_bb: bool = True,
    height: int = 560,
) -> go.Figure:
    curr_sym = get_currency_symbol(currency)
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=[0.74, 0.26],
    )

    fig.add_trace(
        go.Candlestick(
            x=df_ind.index,
            open=df_ind["Open"],
            high=df_ind["High"],
            low=df_ind["Low"],
            close=df_ind["Close"],
            name=symbol,
            increasing_line_color=COLORS["positive"],
            decreasing_line_color=COLORS["negative"],
            increasing_fillcolor=COLORS["positive"],
            decreasing_fillcolor=COLORS["negative"],
        ),
        row=1,
        col=1,
    )

    if show_bb and "BB_Upper" in df_ind.columns:
        fig.add_trace(
            go.Scatter(
                x=df_ind.index,
                y=df_ind["BB_Upper"],
                name="BB Upper",
                line=dict(color="rgba(129, 140, 248, 0.55)", width=1, dash="dot"),
            ),
            row=1,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df_ind.index,
                y=df_ind["BB_Lower"],
                name="BB Lower",
                line=dict(color="rgba(129, 140, 248, 0.55)", width=1, dash="dot"),
                fill="tonexty",
                fillcolor="rgba(129, 140, 248, 0.07)",
            ),
            row=1,
            col=1,
        )

    if show_sma:
        for col, color, label in [
            ("SMA_20", "#38BDF8", "SMA 20"),
            ("SMA_50", "#F59E0B", "SMA 50"),
            ("SMA_200", "#F472B6", "SMA 200"),
        ]:
            if col in df_ind.columns:
                fig.add_trace(
                    go.Scatter(x=df_ind.index, y=df_ind[col], name=label, line=dict(color=color, width=1.6)),
                    row=1,
                    col=1,
                )

    if show_ema:
        for col, color, label in [("EMA_12", "#34D399", "EMA 12"), ("EMA_26", "#C084FC", "EMA 26")]:
            if col in df_ind.columns:
                fig.add_trace(
                    go.Scatter(x=df_ind.index, y=df_ind[col], name=label, line=dict(color=color, width=1.4, dash="dash")),
                    row=1,
                    col=1,
                )

    # Volume bars colored by session direction
    if "Volume" in df_ind.columns:
        vol_colors = np.where(df_ind["Close"] >= df_ind["Open"], "rgba(16,185,129,0.55)", "rgba(239,68,68,0.55)")
        fig.add_trace(
            go.Bar(x=df_ind.index, y=df_ind["Volume"], name="Volume", marker_color=vol_colors),
            row=2,
            col=1,
        )
        if "Vol_SMA_20" in df_ind.columns:
            fig.add_trace(
                go.Scatter(x=df_ind.index, y=df_ind["Vol_SMA_20"], name="Vol SMA 20", line=dict(color="#FBBF24", width=1.3)),
                row=2,
                col=1,
            )

    layout = _base_layout(f"{symbol} — Price Action, Overlays & Volume", height=height)
    layout["xaxis_rangeslider_visible"] = False
    layout["yaxis"]["title"] = f"Price ({curr_sym})"
    layout["yaxis2"] = dict(title="Volume", gridcolor=COLORS["grid"], showgrid=True)
    layout["xaxis2"] = dict(gridcolor=COLORS["grid"], showgrid=True)
    fig.update_layout(**layout)
    return fig


def plot_rsi_macd(df_ind: pd.DataFrame, height: int = 420) -> go.Figure:
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        subplot_titles=("RSI (14) — Momentum Oscillator", "MACD (12, 26, 9) — Trend Convergence"),
    )

    fig.add_trace(
        go.Scatter(x=df_ind.index, y=df_ind["RSI_14"], name="RSI 14", line=dict(color="#38BDF8", width=2)),
        row=1,
        col=1,
    )
    fig.add_hline(y=70, line_dash="dash", line_color="rgba(239,68,68,0.7)", row=1, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="rgba(16,185,129,0.7)", row=1, col=1)
    fig.add_hrect(y0=30, y1=70, fillcolor="rgba(148,163,184,0.05)", line_width=0, row=1, col=1)

    hist_colors = np.where(df_ind["MACD_Hist"] >= 0, "rgba(16,185,129,0.65)", "rgba(239,68,68,0.65)")
    fig.add_trace(
        go.Bar(x=df_ind.index, y=df_ind["MACD_Hist"], name="Histogram", marker_color=hist_colors),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Scatter(x=df_ind.index, y=df_ind["MACD"], name="MACD", line=dict(color="#818CF8", width=1.8)),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Scatter(x=df_ind.index, y=df_ind["MACD_Signal"], name="Signal", line=dict(color="#F59E0B", width=1.5)),
        row=2,
        col=1,
    )

    layout = _base_layout("", height=height)
    layout["yaxis"] = dict(range=[0, 100], gridcolor=COLORS["grid"])
    layout["yaxis2"] = dict(gridcolor=COLORS["grid"])
    layout["xaxis2"] = dict(gridcolor=COLORS["grid"])
    fig.update_layout(**layout)
    return fig


def plot_forecast_fan_chart(
    df_hist: pd.DataFrame,
    run_output: Dict[str, Any],
    selected_models: Optional[List[str]] = None,
    lookback_days: int = 90,
    height: int = 500,
) -> go.Figure:
    """Plot recent historical closing prices + multi-horizon Ensemble fan chart + individual models."""
    curr_sym = get_currency_symbol(run_output["currency"])
    hist_tail = df_hist.tail(lookback_days)
    last_date = pd.Timestamp(run_output["last_date"])
    last_close = run_output["last_close"]
    horizons = run_output["horizons"]
    horizon_dates = [pd.Timestamp(run_output["horizon_dates"][h]) for h in horizons]
    ens_name = run_output["primary_ensemble"]
    ens = run_output["all_results"][ens_name]
    uncertainty = ens["extra"].get("uncertainty", {})

    fig = go.Figure()

    # Historical Close
    fig.add_trace(
        go.Scatter(
            x=hist_tail.index,
            y=hist_tail["Close"],
            mode="lines",
            name="Historical Close",
            line=dict(color=COLORS["text"], width=2.2),
        )
    )

    # Forecast x-axis starting at anchor point (last_date, last_close)
    fc_x = [last_date] + horizon_dates
    fc_y = [last_close] + [ens["future_prices"][h] for h in horizons]
    upper_90 = [last_close] + [uncertainty.get(h, {}).get("upper_90", ens["future_prices"][h]) for h in horizons]
    lower_90 = [last_close] + [uncertainty.get(h, {}).get("lower_90", ens["future_prices"][h]) for h in horizons]

    # 90% uncertainty band
    fig.add_trace(
        go.Scatter(
            x=fc_x,
            y=upper_90,
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=fc_x,
            y=lower_90,
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor="rgba(244, 114, 182, 0.16)",
            name="90% Uncertainty Range",
            hoverinfo="skip",
        )
    )

    # Optional individual model overlays
    if selected_models:
        for m in selected_models:
            if m == ens_name or m not in run_output["all_results"]:
                continue
            r = run_output["all_results"][m]
            m_y = [last_close] + [r["future_prices"][h] for h in horizons]
            fig.add_trace(
                go.Scatter(
                    x=fc_x,
                    y=m_y,
                    mode="lines+markers",
                    name=m,
                    line=dict(color=MODEL_COLORS.get(m, "#94A3B8"), width=1.4, dash="dot"),
                    marker=dict(size=5),
                    opacity=0.82,
                )
            )

    # Highlighted Ensemble trajectory
    fig.add_trace(
        go.Scatter(
            x=fc_x,
            y=fc_y,
            mode="lines+markers",
            name=ens_name,
            line=dict(color=COLORS["ensemble"], width=3.2),
            marker=dict(size=9, symbol="diamond", line=dict(width=1.5, color="#FFFFFF")),
        )
    )

    # Vertical line at forecast origin
    fig.add_vline(x=last_date, line_dash="dash", line_color=COLORS["muted"], opacity=0.6)

    layout = _base_layout(
        f"{run_output['stock_meta']['yf_symbol']} — AI Forecast Trajectory & 90% Uncertainty Band",
        height=height,
    )
    layout["yaxis"]["title"] = f"Price ({curr_sym})"
    fig.update_layout(**layout)
    return fig


def plot_backtest_comparison(
    all_results: Dict[str, Dict[str, Any]],
    models_to_plot: List[str],
    horizon: int,
    currency: str = "USD",
    height: int = 440,
) -> go.Figure:
    """Overlay actual vs predicted prices on the unseen chronological test split."""
    curr_sym = get_currency_symbol(currency)
    fig = go.Figure()

    valid = [m for m in models_to_plot if m in all_results]
    if not valid:
        return fig

    min_len = min(len(all_results[m]["test_actual"][horizon]) for m in valid)
    ref = all_results[valid[0]]
    dates = ref["test_dates"][horizon][-min_len:]
    actual = ref["test_actual"][horizon][-min_len:]

    fig.add_trace(
        go.Scatter(
            x=dates,
            y=actual,
            mode="lines",
            name="Actual Price",
            line=dict(color="#FFFFFF", width=2.4),
        )
    )

    for m in valid:
        r = all_results[m]
        preds = r["test_preds"][horizon][-min_len:]
        is_ens = r["family"] == "Ensemble"
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=preds,
                mode="lines",
                name=m,
                line=dict(
                    color=MODEL_COLORS.get(m, "#38BDF8"),
                    width=2.6 if is_ens else 1.6,
                    dash="solid" if is_ens else "dot",
                ),
            )
        )

    layout = _base_layout(f"Unseen Test Set: Actual vs Predicted ({horizon}-Day Horizon)", height=height)
    layout["yaxis"]["title"] = f"Price ({curr_sym})"
    fig.update_layout(**layout)
    return fig


def plot_horizon_model_bars(
    all_results: Dict[str, Dict[str, Any]],
    horizon: int,
    last_close: float,
    currency: str = "USD",
    height: int = 400,
) -> go.Figure:
    curr_sym = get_currency_symbol(currency)
    names = list(all_results.keys())
    prices = [all_results[n]["future_prices"][horizon] for n in names]
    rets = [all_results[n]["future_returns_pct"][horizon] for n in names]
    colors = [
        COLORS["ensemble"] if all_results[n]["family"] == "Ensemble"
        else (COLORS["positive"] if r >= 0 else COLORS["negative"])
        for n, r in zip(names, rets)
    ]

    fig = go.Figure(
        go.Bar(
            x=names,
            y=prices,
            marker_color=colors,
            text=[f"{curr_sym}{p:,.2f}<br>({r:+.2f}%)" for p, r in zip(prices, rets)],
            textposition="outside",
            textfont=dict(size=10, color=COLORS["text"]),
        )
    )
    fig.add_hline(
        y=last_close,
        line_dash="dash",
        line_color=COLORS["primary"],
        annotation_text=f"Current: {curr_sym}{last_close:,.2f}",
        annotation_position="top left",
    )

    p_min = min(prices + [last_close])
    p_max = max(prices + [last_close])
    pad = max((p_max - p_min) * 0.28, last_close * 0.02)

    layout = _base_layout(f"Model Predictions Comparison — {horizon} Trading Day Horizon", height=height)
    layout["yaxis"]["range"] = [max(0, p_min - pad), p_max + pad]
    layout["yaxis"]["title"] = f"Predicted Price ({curr_sym})"
    layout["xaxis"]["tickangle"] = -25
    layout["showlegend"] = False
    fig.update_layout(**layout)
    return fig


def plot_metric_bars(df_metrics: pd.DataFrame, metric_col: str, title: str, lower_is_better: bool = True, height: int = 380) -> go.Figure:
    sorted_df = df_metrics.sort_values(metric_col, ascending=lower_is_better)
    bar_colors = [
        COLORS["ensemble"] if "Ensemble" in str(m)
        else (COLORS["muted"] if m == "Naive Baseline" else MODEL_COLORS.get(m, COLORS["primary"]))
        for m in sorted_df["Model"]
    ]
    fig = go.Figure(
        go.Bar(
            x=sorted_df[metric_col],
            y=sorted_df["Model"],
            orientation="h",
            marker_color=bar_colors,
            text=[f"{v:.2f}" for v in sorted_df[metric_col]],
            textposition="auto",
        )
    )
    layout = _base_layout(title, height=height)
    layout["yaxis"]["autorange"] = "reversed"
    layout["margin"]["l"] = 150
    layout["showlegend"] = False
    fig.update_layout(**layout)
    return fig


def plot_ensemble_weights(weights: Dict[str, float], horizon: int, height: int = 340) -> go.Figure:
    sorted_items = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)
    labels = [k for k, _ in sorted_items]
    vals = [v * 100.0 for _, v in sorted_items]
    colors = [MODEL_COLORS.get(k, COLORS["primary"]) for k in labels]

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=vals,
            marker_color=colors,
            text=[f"{v:.1f}%" for v in vals],
            textposition="outside",
        )
    )
    layout = _base_layout(f"Ensemble Model Weights ({horizon}D Horizon)", height=height)
    layout["yaxis"]["title"] = "Weight (%)"
    layout["yaxis"]["range"] = [0, max(vals) * 1.25 if vals else 100]
    layout["xaxis"]["tickangle"] = -25
    layout["showlegend"] = False
    fig.update_layout(**layout)
    return fig


def plot_dl_loss_curves(all_results: Dict[str, Dict[str, Any]], height: int = 360) -> go.Figure:
    fig = go.Figure()
    for name, res in all_results.items():
        if res["family"] != "Deep Learning":
            continue
        val_losses = res["extra"].get("val_losses", [])
        if val_losses:
            fig.add_trace(
                go.Scatter(
                    x=list(range(1, len(val_losses) + 1)),
                    y=val_losses,
                    mode="lines",
                    name=f"{name} (val)",
                    line=dict(color=MODEL_COLORS.get(name, COLORS["primary"]), width=2),
                )
            )
    layout = _base_layout("Deep Learning Validation Loss Convergence (Huber Loss)", height=height)
    layout["xaxis"]["title"] = "Epoch"
    layout["yaxis"]["title"] = "Validation Loss"
    fig.update_layout(**layout)
    return fig


def plot_feature_importances(importances: Dict[str, float], model_name: str, top_n: int = 15, height: int = 390) -> go.Figure:
    items = sorted(importances.items(), key=lambda kv: kv[1], reverse=True)[:top_n]
    feats = [k for k, _ in items]
    vals = [v * 100.0 for _, v in items]
    fig = go.Figure(
        go.Bar(
            x=vals,
            y=feats,
            orientation="h",
            marker_color=COLORS["primary"],
            text=[f"{v:.1f}%" for v in vals],
            textposition="auto",
        )
    )
    layout = _base_layout(f"Top {top_n} Predictive Features ({model_name})", height=height)
    layout["yaxis"]["autorange"] = "reversed"
    layout["xaxis"]["title"] = "Relative Importance (%)"
    layout["margin"]["l"] = 140
    layout["showlegend"] = False
    fig.update_layout(**layout)
    return fig


def plot_residuals_histogram(actual: np.ndarray, predicted: np.ndarray, model_name: str, currency: str = "USD", height: int = 340) -> go.Figure:
    curr_sym = get_currency_symbol(currency)
    residuals = np.asarray(predicted) - np.asarray(actual)
    fig = go.Figure(
        go.Histogram(
            x=residuals,
            nbinsx=28,
            marker_color=COLORS["accent"],
            opacity=0.82,
            name="Error (Pred − Actual)",
        )
    )
    fig.add_vline(x=0, line_dash="dash", line_color=COLORS["positive"])
    layout = _base_layout(f"Prediction Error Distribution — {model_name}", height=height)
    layout["xaxis"]["title"] = f"Error ({curr_sym})"
    layout["yaxis"]["title"] = "Frequency"
    layout["showlegend"] = False
    fig.update_layout(**layout)
    return fig


def plot_verified_accuracy_timeline(df_verified: pd.DataFrame, height: int = 360) -> go.Figure:
    if df_verified.empty:
        return go.Figure()
    df_p = df_verified.sort_values("target_date").copy()
    fig = go.Figure()
    for m_name, grp in df_p.groupby("model_name"):
        fig.add_trace(
            go.Scatter(
                x=grp["target_date"],
                y=grp["pct_error"],
                mode="lines+markers",
                name=m_name,
                line=dict(color=MODEL_COLORS.get(m_name, COLORS["primary"]), width=2),
            )
        )
    layout = _base_layout("Historical Verification — Absolute Percentage Error Over Time", height=height)
    layout["yaxis"]["title"] = "Error (%)"
    layout["xaxis"]["title"] = "Target Date"
    fig.update_layout(**layout)
    return fig
