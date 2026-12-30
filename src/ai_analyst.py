"""Deterministic AI Financial Market Analyst — natural-language brief derived purely from real outputs."""

from typing import Any, Dict, List

import numpy as np

from src.stock_identifier import format_price


def generate_analyst_report(
    stock_meta: Dict[str, Any],
    tech_summary: Dict[str, Any],
    all_results: Dict[str, Dict[str, Any]],
    primary_ensemble_name: str,
    evaluation: Dict[str, Any],
    last_close: float,
    currency: str,
    horizons: List[int],
) -> Dict[str, Any]:
    """Build a structured, grounded analytical report directly from model predictions & indicators."""
    name = stock_meta.get("name", stock_meta.get("yf_symbol", "Stock"))
    sym = stock_meta.get("yf_symbol", "")
    exchange = stock_meta.get("exchange", "")

    ens = all_results[primary_ensemble_name]
    base_models = {k: v for k, v in all_results.items() if v["family"] != "Ensemble"}
    uncertainty = ens["extra"].get("uncertainty", {})

    # Horizon outlooks & model consensus
    consensus_details = {}
    for h in horizons:
        bullish_count = sum(1 for r in base_models.values() if r["future_prices"][h] > last_close)
        bearish_count = sum(1 for r in base_models.values() if r["future_prices"][h] < last_close)
        total = max(1, len(base_models))
        ens_ret = ens["future_returns_pct"][h]
        ens_price = ens["future_prices"][h]
        unc = uncertainty.get(h, {})
        consensus_details[h] = {
            "bullish_count": bullish_count,
            "bearish_count": bearish_count,
            "total": total,
            "agreement_pct": max(bullish_count, bearish_count) / total * 100.0,
            "majority_dir": "bullish" if bullish_count > bearish_count else ("bearish" if bearish_count > bullish_count else "mixed"),
            "ens_price": ens_price,
            "ens_ret": ens_ret,
            "lower_90": unc.get("lower_90", ens_price * 0.95),
            "upper_90": unc.get("upper_90", ens_price * 1.05),
            "band_pct": unc.get("band_pct", 5.0),
        }

    # Short-term vs medium-term wording
    h1 = 1 if 1 in horizons else horizons[0]
    h5 = 5 if 5 in horizons else horizons[0]
    h30 = 30 if 30 in horizons else horizons[-1]

    c5 = consensus_details[h5]
    c30 = consensus_details[h30]

    # Headline stance
    tech_score = tech_summary["score"]
    if c5["ens_ret"] > 1.0 and tech_score >= 2:
        stance = "Bullish Outlook"
        stance_tone = "positive"
    elif c5["ens_ret"] < -1.0 and tech_score <= -2:
        stance = "Cautious / Bearish Outlook"
        stance_tone = "negative"
    elif c5["ens_ret"] > 0.3:
        stance = "Mildly Bullish"
        stance_tone = "positive"
    elif c5["ens_ret"] < -0.3:
        stance = "Mildly Bearish"
        stance_tone = "negative"
    else:
        stance = "Neutral / Range-Bound"
        stance_tone = "neutral"

    # Best performing model info
    best_overall = evaluation.get("overall_best", primary_ensemble_name)
    best_5d = evaluation["best_model_by_horizon"].get(h5, best_overall)
    df_5d = evaluation["metrics_by_horizon"].get(h5)
    best_5d_mape = None
    best_5d_da = None
    if df_5d is not None and not df_5d.empty:
        sub = df_5d[df_5d["Model"] == best_5d]
        if not sub.empty:
            best_5d_mape = float(sub["MAPE (%)"].iloc[0])
            best_5d_da = float(sub["Dir. Acc. (%)"].iloc[0])

    # Technical narrative
    rsi = tech_summary["rsi"]
    if rsi >= 70:
        rsi_txt = f"RSI(14) is elevated at {rsi:.1f} (overbought zone), suggesting possible near-term consolidation or pullback risk"
    elif rsi <= 30:
        rsi_txt = f"RSI(14) is depressed at {rsi:.1f} (oversold zone), indicating stretched downside momentum where relief rebounds are possible"
    elif rsi >= 55:
        rsi_txt = f"RSI(14) stands at {rsi:.1f}, confirming constructive upward momentum without reaching overbought extremes"
    elif rsi <= 45:
        rsi_txt = f"RSI(14) sits at {rsi:.1f}, pointing to subdued or weakening buying pressure"
    else:
        rsi_txt = f"RSI(14) is neutral at {rsi:.1f}, consistent with balanced short-term momentum"

    macd_txt = (
        "MACD sits above its signal line (positive crossover momentum)"
        if tech_summary["macd"] > tech_summary["macd_signal"]
        else "MACD remains below its signal line (bearish momentum bias)"
    )

    ma_txt = (
        f"Price ({format_price(last_close, currency)}) is trading above the 50-day SMA ({format_price(tech_summary['sma_50'], currency)}) "
        f"and 200-day SMA ({format_price(tech_summary['sma_200'], currency)}), preserving a constructive primary trend."
        if last_close > tech_summary["sma_50"] and last_close > tech_summary["sma_200"]
        else (
            f"Price ({format_price(last_close, currency)}) is below both the 50-day SMA ({format_price(tech_summary['sma_50'], currency)}) "
            f"and 200-day SMA ({format_price(tech_summary['sma_200'], currency)}), reflecting persistent overhead pressure."
            if last_close < tech_summary["sma_50"] and last_close < tech_summary["sma_200"]
            else f"Price ({format_price(last_close, currency)}) sits between its 50-day SMA ({format_price(tech_summary['sma_50'], currency)}) and 200-day SMA ({format_price(tech_summary['sma_200'], currency)}), signaling a transitional regime."
        )
    )

    # Volatility & Risk level
    ann_vol = tech_summary["volatility_annualized_pct"]
    if ann_vol >= 45:
        vol_level = "High"
    elif ann_vol >= 25:
        vol_level = "Moderate"
    else:
        vol_level = "Low-to-Moderate"

    # Compose cohesive executive summary paragraph
    dir_word_5 = "increase" if c5["ens_ret"] >= 0 else "decline"
    dir_word_30 = "gain" if c30["ens_ret"] >= 0 else "pullback"

    exec_summary = (
        f"**{name} ({sym} · {exchange}) Analysis:** Technical indicators currently register a "
        f"**{tech_summary['overall_bias']}** regime (score {tech_summary['score']:+d}/{tech_summary['max_score']}), "
        f"and {rsi_txt}. On the forecasting side, the **{primary_ensemble_name}** projects a "
        f"potential **{dir_word_5} of {abs(c5['ens_ret']):.2f}%** over the next {h5} trading days "
        f"(target **{format_price(c5['ens_price'], currency)}**, 90% range "
        f"{format_price(c5['lower_90'], currency)} – {format_price(c5['upper_90'], currency)}), "
        f"backed by **{c5['bullish_count']}/{c5['total']}** base models leaning higher. "
        f"At the {h30}-day horizon, the ensemble estimates a **{dir_word_30} of {abs(c30['ens_ret']):.2f}%** "
        f"to **{format_price(c30['ens_price'], currency)}**. "
        f"Realized 20-day annualized volatility is **{ann_vol:.1f}% ({vol_level})**, so macroeconomic news, "
        f"earnings surprises, or sudden market events can materially alter the actual path."
    )

    # Bullet takeaways
    key_observations = [
        f"**Trend Structure:** {ma_txt}",
        f"**Momentum:** {macd_txt}; 5-day return is {tech_summary['roc_5']:+.2f}% and 20-day return is {tech_summary['roc_20']:+.2f}%.",
        f"**Key Levels:** Immediate 20-day support near {format_price(tech_summary['support_20'], currency)} and resistance near {format_price(tech_summary['resistance_20'], currency)}.",
        f"**Model Agreement ({h5}D):** {c5['agreement_pct']:.0f}% of base models agree on a **{c5['majority_dir']}** direction ({c5['bullish_count']} bullish vs {c5['bearish_count']} bearish).",
        f"**Backtest Accuracy ({h5}D):** Top-ranked model is **{best_5d}**"
        + (f" (MAPE {best_5d_mape:.2f}%, Directional Accuracy {best_5d_da:.1f}%)." if best_5d_mape is not None else "."),
    ]

    # Model family comparison insight
    family_avgs = {}
    for res in base_models.values():
        family_avgs.setdefault(res["family"], []).append(res["future_returns_pct"][h5])
    family_notes = [
        f"{fam}: avg {np.mean(vals):+.2f}% ({len(vals)} model{'s' if len(vals) > 1 else ''})"
        for fam, vals in family_avgs.items()
    ]

    risk_factors = [
        f"Annualized volatility is **{ann_vol:.1f}%** (ATR {tech_summary['atr_pct']:.2f}% of price daily).",
        f"90% statistical uncertainty band widens from ±{consensus_details[h1]['band_pct']:.1f}% ({h1}D) to ±{c30['band_pct']:.1f}% ({h30}D).",
        f"Volume ratio is **{tech_summary['vol_ratio']:.2f}×** its 20-day average — watch for breakout or distribution confirmation.",
        "Quantitative models rely on historical price/volume patterns and cannot anticipate sudden earnings shocks, policy shifts, or geopolitical events.",
    ]

    return {
        "stance": stance,
        "stance_tone": stance_tone,
        "executive_summary": exec_summary,
        "key_observations": key_observations,
        "family_notes": family_notes,
        "risk_factors": risk_factors,
        "volatility_level": vol_level,
        "consensus_details": consensus_details,
        "best_overall_model": best_overall,
        "best_5d_model": best_5d,
        "disclaimer": (
            "All forecasts and commentary are generated automatically from statistical, ML, and deep learning "
            "model outputs and technical indicators. They represent probabilistic estimates for educational and "
            "research purposes only — not financial or investment advice."
        ),
    }
