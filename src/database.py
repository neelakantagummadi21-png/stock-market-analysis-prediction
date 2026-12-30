"""SQLite persistence layer for prediction history, verification, watchlist, and runs."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

from src.config import DB_PATH


@contextmanager
def get_connection():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create tables if they do not exist and seed default watchlist items."""
    with get_connection() as conn:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                prediction_date TEXT NOT NULL,
                target_date TEXT NOT NULL,
                yf_symbol TEXT NOT NULL,
                company_name TEXT,
                exchange TEXT,
                currency TEXT,
                horizon_days INTEGER NOT NULL,
                model_name TEXT NOT NULL,
                base_close REAL NOT NULL,
                predicted_price REAL NOT NULL,
                lower_bound REAL,
                upper_bound REAL,
                predicted_return_pct REAL,
                actual_price REAL,
                abs_error REAL,
                pct_error REAL,
                direction_correct INTEGER,
                status TEXT NOT NULL DEFAULT 'PENDING',
                verified_at TEXT,
                run_id TEXT
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS analysis_runs (
                run_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                yf_symbol TEXT NOT NULL,
                company_name TEXT,
                exchange TEXT,
                currency TEXT,
                period TEXT,
                preset TEXT,
                ensemble_method TEXT,
                best_model TEXT,
                metrics_json TEXT,
                analyst_summary TEXT
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS watchlist (
                yf_symbol TEXT PRIMARY KEY,
                company_name TEXT NOT NULL,
                symbol TEXT NOT NULL,
                exchange TEXT NOT NULL,
                sector TEXT,
                region TEXT,
                added_at TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                yf_symbol TEXT NOT NULL,
                company_name TEXT,
                exchange TEXT,
                searched_at TEXT NOT NULL
            )
            """
        )

        # Seed a few iconic Indian & international stocks if watchlist is empty
        cur.execute("SELECT COUNT(*) FROM watchlist")
        if cur.fetchone()[0] == 0:
            now = datetime.now().isoformat(timespec="seconds")
            defaults = [
                ("NVDA", "NVIDIA", "NVDA", "NASDAQ", "Semiconductors", "International", now, "AI chip leader"),
                ("AAPL", "Apple", "AAPL", "NASDAQ", "Technology", "International", now, "Core global tech"),
                ("RELIANCE.NS", "Reliance Industries", "RELIANCE", "NSE", "Energy & Telecom", "India", now, "India large-cap benchmark"),
                ("TCS.NS", "Tata Consultancy Services", "TCS", "NSE", "IT Services", "India", now, "India IT bellwether"),
            ]
            cur.executemany(
                """
                INSERT OR IGNORE INTO watchlist
                (yf_symbol, company_name, symbol, exchange, sector, region, added_at, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                defaults,
            )


def save_predictions_batch(rows: List[Dict[str, Any]], run_meta: Optional[Dict[str, Any]] = None) -> int:
    """Insert a batch of prediction records (and optional analysis run metadata)."""
    if not rows:
        return 0
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        cur = conn.cursor()
        if run_meta:
            cur.execute(
                """
                INSERT OR REPLACE INTO analysis_runs
                (run_id, created_at, yf_symbol, company_name, exchange, currency, period,
                 preset, ensemble_method, best_model, metrics_json, analyst_summary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_meta["run_id"],
                    now,
                    run_meta["yf_symbol"],
                    run_meta.get("company_name", ""),
                    run_meta.get("exchange", ""),
                    run_meta.get("currency", "USD"),
                    run_meta.get("period", "5y"),
                    run_meta.get("preset", "Balanced"),
                    run_meta.get("ensemble_method", "Weighted Average"),
                    run_meta.get("best_model", ""),
                    json.dumps(run_meta.get("metrics", {})),
                    run_meta.get("analyst_summary", ""),
                ),
            )

        payload = [
            (
                now,
                r["prediction_date"],
                r["target_date"],
                r["yf_symbol"],
                r.get("company_name", ""),
                r.get("exchange", ""),
                r.get("currency", "USD"),
                int(r["horizon_days"]),
                r["model_name"],
                float(r["base_close"]),
                float(r["predicted_price"]),
                float(r["lower_bound"]) if r.get("lower_bound") is not None else None,
                float(r["upper_bound"]) if r.get("upper_bound") is not None else None,
                float(r.get("predicted_return_pct", 0.0)),
                r.get("actual_price"),
                r.get("abs_error"),
                r.get("pct_error"),
                r.get("direction_correct"),
                r.get("status", "PENDING"),
                r.get("verified_at"),
                r.get("run_id"),
            )
            for r in rows
        ]
        cur.executemany(
            """
            INSERT INTO predictions
            (created_at, prediction_date, target_date, yf_symbol, company_name, exchange,
             currency, horizon_days, model_name, base_close, predicted_price, lower_bound,
             upper_bound, predicted_return_pct, actual_price, abs_error, pct_error,
             direction_correct, status, verified_at, run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            payload,
        )
    return len(rows)


def get_predictions_df(
    yf_symbol: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 500,
) -> pd.DataFrame:
    """Retrieve logged predictions as a pandas DataFrame."""
    query = "SELECT * FROM predictions WHERE 1=1"
    params: List[Any] = []
    if yf_symbol:
        query += " AND yf_symbol = ?"
        params.append(yf_symbol)
    if status and status != "ALL":
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_pending_predictions() -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM predictions WHERE status = 'PENDING' ORDER BY target_date ASC")
        return [dict(row) for row in cur.fetchall()]


def update_prediction_verification(
    pred_id: int,
    actual_price: float,
    abs_error: float,
    pct_error: float,
    direction_correct: int,
) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE predictions
            SET actual_price = ?, abs_error = ?, pct_error = ?,
                direction_correct = ?, status = 'VERIFIED', verified_at = ?
            WHERE id = ?
            """,
            (float(actual_price), float(abs_error), float(pct_error), int(direction_correct), now, pred_id),
        )


def delete_prediction(pred_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM predictions WHERE id = ?", (pred_id,))


def clear_all_predictions() -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM predictions")


def add_to_watchlist(
    yf_symbol: str,
    company_name: str,
    symbol: str,
    exchange: str,
    sector: str = "",
    region: str = "",
    notes: str = "",
) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO watchlist
            (yf_symbol, company_name, symbol, exchange, sector, region, added_at, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (yf_symbol, company_name, symbol, exchange, sector, region, now, notes),
        )


def remove_from_watchlist(yf_symbol: str) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM watchlist WHERE yf_symbol = ?", (yf_symbol,))


def is_in_watchlist(yf_symbol: str) -> bool:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM watchlist WHERE yf_symbol = ?", (yf_symbol,))
        return cur.fetchone() is not None


def get_watchlist_df() -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM watchlist ORDER BY added_at DESC", conn)


def update_watchlist_notes(yf_symbol: str, notes: str) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE watchlist SET notes = ? WHERE yf_symbol = ?", (notes, yf_symbol))


def record_search(yf_symbol: str, company_name: str, exchange: str) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO search_history (yf_symbol, company_name, exchange, searched_at)
            VALUES (?, ?, ?, ?)
            """,
            (yf_symbol, company_name, exchange, now),
        )


def get_recent_searches(limit: int = 8) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT yf_symbol, company_name, exchange, MAX(searched_at) AS last_searched
            FROM search_history
            GROUP BY yf_symbol
            ORDER BY last_searched DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(row) for row in cur.fetchall()]


def get_analysis_runs_df(limit: int = 50) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT run_id, created_at, yf_symbol, company_name, exchange, currency, period, preset, ensemble_method, best_model FROM analysis_runs ORDER BY created_at DESC LIMIT ?",
            conn,
            params=(limit,),
        )


# Initialize database on module import
init_db()
