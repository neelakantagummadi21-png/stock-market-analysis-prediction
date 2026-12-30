"""Module 1: Stock Identification — matches company names or tickers to exchanges."""

from difflib import SequenceMatcher
from typing import Dict, List, Optional

import yfinance as yf

from src.config import CURRENCY_SYMBOLS, EXCHANGES, STOCK_CATALOG


def _exchange_from_yf_symbol(yf_symbol: str, raw_exchange: str = "") -> str:
    upper = yf_symbol.upper()
    if upper.endswith(".NS"):
        return "NSE"
    if upper.endswith(".BO"):
        return "BSE"
    if upper.endswith(".L"):
        return "LSE"
    if upper.endswith(".T"):
        return "TSE"
    if upper.endswith(".HK"):
        return "HKEX"
    if upper.endswith(".TO"):
        return "TSX"
    if upper.endswith(".AX"):
        return "ASX"
    if upper.endswith(".DE"):
        return "XETRA"

    raw = (raw_exchange or "").upper()
    if raw in ("NMS", "NGM", "NCM", "NASDAQ"):
        return "NASDAQ"
    if raw in ("NYQ", "NYSE", "PCX", "ASE"):
        return "NYSE"
    if raw in ("NSI", "NSE"):
        return "NSE"
    if raw in ("BSE", "BOM"):
        return "BSE"
    if raw in ("LSE", "LON"):
        return "LSE"
    if raw in ("JPX", "TYO"):
        return "TSE"
    return raw_exchange or "NASDAQ"


def build_yf_symbol(symbol: str, exchange: str) -> str:
    """Attach the Yahoo Finance suffix for the selected exchange if not already present."""
    clean = symbol.strip().upper()
    if "." in clean:
        return clean
    suffix = EXCHANGES.get(exchange, {}).get("suffix", "")
    return f"{clean}{suffix}"


def get_currency_symbol(currency_code: str) -> str:
    return CURRENCY_SYMBOLS.get(currency_code, f"{currency_code} ")


def format_price(value: float, currency_code: str = "USD") -> str:
    if value is None:
        return "N/A"
    sym = get_currency_symbol(currency_code)
    if currency_code == "JPY":
        return f"{sym}{value:,.0f}"
    return f"{sym}{value:,.2f}"


def search_catalog(query: str, exchange_filter: str = "ALL", limit: int = 12) -> List[Dict]:
    """Fuzzy search the built-in catalog by company name, symbol, or sector."""
    q = (query or "").strip().lower()
    results = []

    for item in STOCK_CATALOG:
        if exchange_filter != "ALL" and item["exchange"] != exchange_filter:
            continue
        if not q:
            results.append((1.0, item))
            continue

        name_l = item["name"].lower()
        sym_l = item["symbol"].lower()
        yf_l = item["yf_symbol"].lower()
        sector_l = item["sector"].lower()

        if q == sym_l or q == yf_l:
            score = 10.0
        elif sym_l.startswith(q) or name_l.startswith(q):
            score = 8.0
        elif q in sym_l or q in name_l or q in yf_l:
            score = 6.0
        elif q in sector_l:
            score = 4.0
        else:
            sim_name = SequenceMatcher(None, q, name_l).ratio()
            sim_sym = SequenceMatcher(None, q, sym_l).ratio()
            score = max(sim_name, sim_sym) * 5.0

        if score >= 2.2:
            results.append((score, item))

    results.sort(key=lambda x: x[0], reverse=True)
    return [dict(item) for _, item in results[:limit]]


def search_yfinance_online(query: str, limit: int = 8) -> List[Dict]:
    """Live search using yfinance Search API for any global stock."""
    q = (query or "").strip()
    if not q:
        return []
    matches: List[Dict] = []
    try:
        search_obj = yf.Search(q, max_results=limit)
        quotes = getattr(search_obj, "quotes", []) or []
        for quote in quotes:
            yf_sym = quote.get("symbol", "")
            qtype = (quote.get("quoteType") or "").upper()
            if not yf_sym or qtype not in ("EQUITY", "ETF", "INDEX", ""):
                continue
            exch = _exchange_from_yf_symbol(yf_sym, quote.get("exchange", ""))
            base_sym = yf_sym.split(".")[0]
            region = "India" if exch in ("NSE", "BSE") else "International"
            matches.append(
                {
                    "name": quote.get("longname") or quote.get("shortname") or yf_sym,
                    "symbol": base_sym,
                    "exchange": exch,
                    "yf_symbol": yf_sym,
                    "sector": quote.get("sectorDisp") or quote.get("industryDisp") or qtype.title(),
                    "region": region,
                }
            )
    except Exception:
        return []
    return matches


def identify_stock(
    query: str,
    exchange: Optional[str] = None,
    use_online_fallback: bool = True,
) -> Optional[Dict]:
    """Resolve a user query (name or ticker) into a standardized stock descriptor."""
    q = (query or "").strip()
    if not q:
        return None

    # Exact yf_symbol match in catalog
    for item in STOCK_CATALOG:
        if item["yf_symbol"].upper() == q.upper():
            return dict(item)

    # Exact symbol match in catalog with optional exchange
    for item in STOCK_CATALOG:
        if item["symbol"].upper() == q.upper():
            if not exchange or exchange == "AUTO" or item["exchange"] == exchange:
                return dict(item)

    # Fuzzy catalog search
    exch_filter = exchange if exchange and exchange != "AUTO" else "ALL"
    cat_matches = search_catalog(q, exchange_filter=exch_filter, limit=5)
    if cat_matches and (q.lower() in cat_matches[0]["name"].lower() or q.lower() in cat_matches[0]["symbol"].lower()):
        return cat_matches[0]

    # Online yfinance search fallback
    if use_online_fallback:
        online = search_yfinance_online(q, limit=6)
        if online:
            if exchange and exchange != "AUTO":
                filtered = [m for m in online if m["exchange"] == exchange]
                if filtered:
                    return filtered[0]
            return online[0]

    # Direct ticker fallback
    exch = exchange if exchange and exchange != "AUTO" else "NASDAQ"
    yf_sym = build_yf_symbol(q, exch)
    return {
        "name": q.upper(),
        "symbol": yf_sym.split(".")[0],
        "exchange": _exchange_from_yf_symbol(yf_sym, exch),
        "yf_symbol": yf_sym,
        "sector": "Equity",
        "region": "India" if yf_sym.endswith((".NS", ".BO")) else "International",
    }


def search_stocks_combined(query: str, exchange_filter: str = "ALL", online: bool = True) -> List[Dict]:
    """Combine catalog search with optional live yfinance lookup, deduplicated by yf_symbol."""
    seen = set()
    combined: List[Dict] = []

    for item in search_catalog(query, exchange_filter=exchange_filter, limit=10):
        if item["yf_symbol"] not in seen:
            seen.add(item["yf_symbol"])
            combined.append(item)

    if online and query and len(query.strip()) >= 2:
        for item in search_yfinance_online(query, limit=8):
            if exchange_filter != "ALL" and item["exchange"] != exchange_filter:
                continue
            if item["yf_symbol"] not in seen:
                seen.add(item["yf_symbol"])
                combined.append(item)

    return combined
