"""Historical Prediction Verification — checks past predictions against actual realized market prices."""

from datetime import datetime, timedelta
from typing import Any, Dict, List

import pandas as pd

from src.data_collector import fetch_historical_range
from src.database import get_pending_predictions, update_prediction_verification


def verify_pending_predictions() -> Dict[str, Any]:
    """Compare all pending predictions whose target date has arrived against actual closing prices."""
    pending: List[Dict[str, Any]] = get_pending_predictions()
    if not pending:
        return {"checked": 0, "verified": 0, "still_pending": 0, "errors": 0, "details": []}

    today = datetime.now().date()
    due_items = []
    still_pending = 0

    for item in pending:
        try:
            tgt = datetime.strptime(item["target_date"], "%Y-%m-%d").date()
        except Exception:
            continue
        if tgt <= today:
            due_items.append(item)
        else:
            still_pending += 1

    if not due_items:
        return {"checked": len(pending), "verified": 0, "still_pending": still_pending, "errors": 0, "details": []}

    # Group by symbol to minimize yfinance calls
    by_symbol: Dict[str, List[Dict[str, Any]]] = {}
    for item in due_items:
        by_symbol.setdefault(item["yf_symbol"], []).append(item)

    verified_count = 0
    error_count = 0
    details = []

    for sym, items in by_symbol.items():
        min_date = min(datetime.strptime(i["target_date"], "%Y-%m-%d").date() for i in items)
        max_date = max(datetime.strptime(i["target_date"], "%Y-%m-%d").date() for i in items)
        start_s = (min_date - timedelta(days=5)).strftime("%Y-%m-%d")
        end_s = (max_date + timedelta(days=6)).strftime("%Y-%m-%d")

        try:
            hist = fetch_historical_range(sym, start=start_s, end=end_s)
        except Exception:
            error_count += len(items)
            continue

        if hist.empty or "Close" not in hist.columns:
            still_pending += len(items)
            continue

        closes = hist["Close"].dropna()
        for item in items:
            tgt_ts = pd.Timestamp(item["target_date"])
            # Find the trading day on or immediately after target_date (handles weekends/holidays)
            on_or_after = closes[closes.index >= tgt_ts]
            if on_or_after.empty:
                still_pending += 1
                continue

            actual_date = on_or_after.index[0]
            # Only verify if actual date is within 7 days of target date
            if (actual_date - tgt_ts).days > 7:
                still_pending += 1
                continue

            actual_price = float(on_or_after.iloc[0])
            pred_price = float(item["predicted_price"])
            base_close = float(item["base_close"])

            abs_error = abs(pred_price - actual_price)
            pct_error = (abs_error / max(abs(actual_price), 1e-6)) * 100.0
            actual_dir = 1 if actual_price >= base_close else -1
            pred_dir = 1 if pred_price >= base_close else -1
            dir_correct = 1 if actual_dir == pred_dir else 0

            update_prediction_verification(
                pred_id=int(item["id"]),
                actual_price=actual_price,
                abs_error=abs_error,
                pct_error=pct_error,
                direction_correct=dir_correct,
            )
            verified_count += 1
            details.append(
                {
                    "symbol": sym,
                    "model": item["model_name"],
                    "target_date": item["target_date"],
                    "predicted": pred_price,
                    "actual": actual_price,
                    "pct_error": pct_error,
                    "direction_correct": bool(dir_correct),
                }
            )

    return {
        "checked": len(pending),
        "verified": verified_count,
        "still_pending": still_pending,
        "errors": error_count,
        "details": details,
    }
