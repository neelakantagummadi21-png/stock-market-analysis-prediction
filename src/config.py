"""Global configuration, curated stock catalog, exchanges, and theme settings."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "stock_ai.db"

APP_TITLE = "STOCK MARKET ANALYSIS & PREDICTION"
APP_SUBTITLE = "Using Statistical, Machine Learning and Deep Learning Techniques"
APP_SHORT_TITLE = "Stock Market AI"
APP_ICON = "📈"

# Prediction horizons in trading days
HORIZONS = [1, 5, 10, 30]
HORIZON_LABELS = {
    1: "Next Trading Day (1D)",
    5: "5 Trading Days (1W)",
    10: "10 Trading Days (2W)",
    30: "30 Trading Days (1M)",
}
HORIZON_SHORT = {1: "1D", 5: "5D", 10: "10D", 30: "30D"}

# Exchange metadata (suffix used by Yahoo Finance)
EXCHANGES = {
    "NASDAQ": {"suffix": "", "currency": "USD", "symbol": "$", "region": "International", "country": "USA"},
    "NYSE": {"suffix": "", "currency": "USD", "symbol": "$", "region": "International", "country": "USA"},
    "NSE": {"suffix": ".NS", "currency": "INR", "symbol": "₹", "region": "India", "country": "India"},
    "BSE": {"suffix": ".BO", "currency": "INR", "symbol": "₹", "region": "India", "country": "India"},
    "LSE": {"suffix": ".L", "currency": "GBP", "symbol": "£", "region": "International", "country": "UK"},
    "TSE": {"suffix": ".T", "currency": "JPY", "symbol": "¥", "region": "International", "country": "Japan"},
    "HKEX": {"suffix": ".HK", "currency": "HKD", "symbol": "HK$", "region": "International", "country": "Hong Kong"},
    "TSX": {"suffix": ".TO", "currency": "CAD", "symbol": "C$", "region": "International", "country": "Canada"},
    "ASX": {"suffix": ".AX", "currency": "AUD", "symbol": "A$", "region": "International", "country": "Australia"},
    "XETRA": {"suffix": ".DE", "currency": "EUR", "symbol": "€", "region": "International", "country": "Germany"},
}

CURRENCY_SYMBOLS = {
    "USD": "$",
    "INR": "₹",
    "GBP": "£",
    "GBp": "p",
    "EUR": "€",
    "JPY": "¥",
    "HKD": "HK$",
    "CAD": "C$",
    "AUD": "A$",
    "CHF": "CHF ",
    "CNY": "¥",
    "SGD": "S$",
}

# Curated catalog for instant autocomplete & offline identification
STOCK_CATALOG = [
    # Indian Market — NSE
    {"name": "Reliance Industries", "symbol": "RELIANCE", "exchange": "NSE", "yf_symbol": "RELIANCE.NS", "sector": "Energy & Telecom", "region": "India"},
    {"name": "Tata Consultancy Services", "symbol": "TCS", "exchange": "NSE", "yf_symbol": "TCS.NS", "sector": "IT Services", "region": "India"},
    {"name": "Infosys", "symbol": "INFY", "exchange": "NSE", "yf_symbol": "INFY.NS", "sector": "IT Services", "region": "India"},
    {"name": "HDFC Bank", "symbol": "HDFCBANK", "exchange": "NSE", "yf_symbol": "HDFCBANK.NS", "sector": "Banking", "region": "India"},
    {"name": "ICICI Bank", "symbol": "ICICIBANK", "exchange": "NSE", "yf_symbol": "ICICIBANK.NS", "sector": "Banking", "region": "India"},
    {"name": "State Bank of India", "symbol": "SBIN", "exchange": "NSE", "yf_symbol": "SBIN.NS", "sector": "Banking", "region": "India"},
    {"name": "Bharti Airtel", "symbol": "BHARTIARTL", "exchange": "NSE", "yf_symbol": "BHARTIARTL.NS", "sector": "Telecom", "region": "India"},
    {"name": "ITC Limited", "symbol": "ITC", "exchange": "NSE", "yf_symbol": "ITC.NS", "sector": "FMCG", "region": "India"},
    {"name": "Larsen & Toubro", "symbol": "LT", "exchange": "NSE", "yf_symbol": "LT.NS", "sector": "Infrastructure", "region": "India"},
    {"name": "Wipro", "symbol": "WIPRO", "exchange": "NSE", "yf_symbol": "WIPRO.NS", "sector": "IT Services", "region": "India"},
    {"name": "HCL Technologies", "symbol": "HCLTECH", "exchange": "NSE", "yf_symbol": "HCLTECH.NS", "sector": "IT Services", "region": "India"},
    {"name": "Tata Motors", "symbol": "TATAMOTORS", "exchange": "NSE", "yf_symbol": "TATAMOTORS.NS", "sector": "Automotive", "region": "India"},
    {"name": "Mahindra & Mahindra", "symbol": "M&M", "exchange": "NSE", "yf_symbol": "M&M.NS", "sector": "Automotive", "region": "India"},
    {"name": "Maruti Suzuki", "symbol": "MARUTI", "exchange": "NSE", "yf_symbol": "MARUTI.NS", "sector": "Automotive", "region": "India"},
    {"name": "Sun Pharmaceutical", "symbol": "SUNPHARMA", "exchange": "NSE", "yf_symbol": "SUNPHARMA.NS", "sector": "Healthcare", "region": "India"},
    {"name": "Bajaj Finance", "symbol": "BAJFINANCE", "exchange": "NSE", "yf_symbol": "BAJFINANCE.NS", "sector": "Financial Services", "region": "India"},
    {"name": "Kotak Mahindra Bank", "symbol": "KOTAKBANK", "exchange": "NSE", "yf_symbol": "KOTAKBANK.NS", "sector": "Banking", "region": "India"},
    {"name": "Axis Bank", "symbol": "AXISBANK", "exchange": "NSE", "yf_symbol": "AXISBANK.NS", "sector": "Banking", "region": "India"},
    {"name": "Hindustan Unilever", "symbol": "HINDUNILVR", "exchange": "NSE", "yf_symbol": "HINDUNILVR.NS", "sector": "FMCG", "region": "India"},
    {"name": "Asian Paints", "symbol": "ASIANPAINT", "exchange": "NSE", "yf_symbol": "ASIANPAINT.NS", "sector": "Consumer Goods", "region": "India"},
    {"name": "Titan Company", "symbol": "TITAN", "exchange": "NSE", "yf_symbol": "TITAN.NS", "sector": "Consumer Goods", "region": "India"},
    {"name": "Adani Enterprises", "symbol": "ADANIENT", "exchange": "NSE", "yf_symbol": "ADANIENT.NS", "sector": "Conglomerate", "region": "India"},
    {"name": "NTPC Limited", "symbol": "NTPC", "exchange": "NSE", "yf_symbol": "NTPC.NS", "sector": "Energy", "region": "India"},
    {"name": "Zomato", "symbol": "ETERNAL", "exchange": "NSE", "yf_symbol": "ETERNAL.NS", "sector": "Consumer Tech", "region": "India"},
    # Indian Market — BSE
    {"name": "Reliance Industries (BSE)", "symbol": "RELIANCE", "exchange": "BSE", "yf_symbol": "RELIANCE.BO", "sector": "Energy & Telecom", "region": "India"},
    {"name": "Tata Consultancy Services (BSE)", "symbol": "TCS", "exchange": "BSE", "yf_symbol": "TCS.BO", "sector": "IT Services", "region": "India"},
    {"name": "Infosys (BSE)", "symbol": "INFY", "exchange": "BSE", "yf_symbol": "INFY.BO", "sector": "IT Services", "region": "India"},
    # International — NASDAQ / NYSE
    {"name": "NVIDIA", "symbol": "NVDA", "exchange": "NASDAQ", "yf_symbol": "NVDA", "sector": "Semiconductors", "region": "International"},
    {"name": "Apple", "symbol": "AAPL", "exchange": "NASDAQ", "yf_symbol": "AAPL", "sector": "Technology", "region": "International"},
    {"name": "Microsoft", "symbol": "MSFT", "exchange": "NASDAQ", "yf_symbol": "MSFT", "sector": "Technology", "region": "International"},
    {"name": "Amazon", "symbol": "AMZN", "exchange": "NASDAQ", "yf_symbol": "AMZN", "sector": "E-Commerce & Cloud", "region": "International"},
    {"name": "Alphabet (Google)", "symbol": "GOOGL", "exchange": "NASDAQ", "yf_symbol": "GOOGL", "sector": "Technology", "region": "International"},
    {"name": "Meta Platforms", "symbol": "META", "exchange": "NASDAQ", "yf_symbol": "META", "sector": "Technology", "region": "International"},
    {"name": "Tesla", "symbol": "TSLA", "exchange": "NASDAQ", "yf_symbol": "TSLA", "sector": "Automotive & Energy", "region": "International"},
    {"name": "Broadcom", "symbol": "AVGO", "exchange": "NASDAQ", "yf_symbol": "AVGO", "sector": "Semiconductors", "region": "International"},
    {"name": "AMD", "symbol": "AMD", "exchange": "NASDAQ", "yf_symbol": "AMD", "sector": "Semiconductors", "region": "International"},
    {"name": "Netflix", "symbol": "NFLX", "exchange": "NASDAQ", "yf_symbol": "NFLX", "sector": "Streaming", "region": "International"},
    {"name": "Intel", "symbol": "INTC", "exchange": "NASDAQ", "yf_symbol": "INTC", "sector": "Semiconductors", "region": "International"},
    {"name": "Palantir Technologies", "symbol": "PLTR", "exchange": "NASDAQ", "yf_symbol": "PLTR", "sector": "AI & Software", "region": "International"},
    {"name": "Qualcomm", "symbol": "QCOM", "exchange": "NASDAQ", "yf_symbol": "QCOM", "sector": "Semiconductors", "region": "International"},
    {"name": "JPMorgan Chase", "symbol": "JPM", "exchange": "NYSE", "yf_symbol": "JPM", "sector": "Banking", "region": "International"},
    {"name": "Berkshire Hathaway", "symbol": "BRK-B", "exchange": "NYSE", "yf_symbol": "BRK-B", "sector": "Financial Services", "region": "International"},
    {"name": "Visa", "symbol": "V", "exchange": "NYSE", "yf_symbol": "V", "sector": "Payments", "region": "International"},
    {"name": "Walmart", "symbol": "WMT", "exchange": "NYSE", "yf_symbol": "WMT", "sector": "Retail", "region": "International"},
    {"name": "Eli Lilly", "symbol": "LLY", "exchange": "NYSE", "yf_symbol": "LLY", "sector": "Healthcare", "region": "International"},
    {"name": "Johnson & Johnson", "symbol": "JNJ", "exchange": "NYSE", "yf_symbol": "JNJ", "sector": "Healthcare", "region": "International"},
    {"name": "TSMC", "symbol": "TSM", "exchange": "NYSE", "yf_symbol": "TSM", "sector": "Semiconductors", "region": "International"},
    {"name": "Uber Technologies", "symbol": "UBER", "exchange": "NYSE", "yf_symbol": "UBER", "sector": "Mobility", "region": "International"},
    # Other Global Markets
    {"name": "ASML Holding", "symbol": "ASML", "exchange": "NASDAQ", "yf_symbol": "ASML", "sector": "Semiconductors", "region": "International"},
    {"name": "Toyota Motor", "symbol": "7203", "exchange": "TSE", "yf_symbol": "7203.T", "sector": "Automotive", "region": "International"},
    {"name": "SAP SE", "symbol": "SAP", "exchange": "XETRA", "yf_symbol": "SAP.DE", "sector": "Enterprise Software", "region": "International"},
    {"name": "AstraZeneca", "symbol": "AZN", "exchange": "LSE", "yf_symbol": "AZN.L", "sector": "Healthcare", "region": "International"},
    {"name": "Alibaba", "symbol": "9988", "exchange": "HKEX", "yf_symbol": "9988.HK", "sector": "E-Commerce", "region": "International"},
    {"name": "Shopify", "symbol": "SHOP", "exchange": "TSX", "yf_symbol": "SHOP.TO", "sector": "E-Commerce", "region": "International"},
]

# Major benchmark indices for Home Dashboard
MARKET_INDICES = {
    "India": [
        {"name": "NIFTY 50", "symbol": "^NSEI"},
        {"name": "BSE SENSEX", "symbol": "^BSESN"},
        {"name": "NIFTY BANK", "symbol": "^NSEBANK"},
        {"name": "NIFTY IT", "symbol": "^CNXIT"},
    ],
    "International": [
        {"name": "S&P 500", "symbol": "^GSPC"},
        {"name": "NASDAQ 100", "symbol": "^NDX"},
        {"name": "Dow Jones", "symbol": "^DJI"},
        {"name": "FTSE 100", "symbol": "^FTSE"},
    ],
}

# Featured stocks for Home Dashboard movers
FEATURED_STOCKS = {
    "India": ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS", "BHARTIARTL.NS"],
    "International": ["NVDA", "AAPL", "MSFT", "AMZN", "GOOGL", "META"],
}

# Available model registry grouped by family
MODEL_FAMILIES = {
    "Statistical": ["ARIMA"],
    "Machine Learning": [
        "Linear Regression",
        "Random Forest",
        "XGBoost",
        "LightGBM",
        "SVR",
    ],
    "Deep Learning": [
        "LSTM",
        "GRU",
        "BiLSTM",
        "CNN-LSTM",
        "Transformer",
    ],
}

ALL_BASE_MODELS = [m for models in MODEL_FAMILIES.values() for m in models]

# Training presets for DL models
TRAINING_PRESETS = {
    "Fast": {"epochs": 15, "lookback": 30, "hidden_size": 48, "batch_size": 32},
    "Balanced": {"epochs": 25, "lookback": 40, "hidden_size": 64, "batch_size": 32},
    "Deep": {"epochs": 45, "lookback": 60, "hidden_size": 96, "batch_size": 32},
}

# Plotly & UI Color Palette (refined dark terminal / institutional theme)
COLORS = {
    "bg_dark": "#0B0F19",
    "bg_card": "#131926",
    "border": "#232D42",
    "text": "#E6EDF7",
    "muted": "#8B98B1",
    "primary": "#38BDF8",
    "accent": "#818CF8",
    "positive": "#10B981",
    "negative": "#EF4444",
    "warning": "#F59E0B",
    "ensemble": "#F472B6",
    "grid": "#1E293B",
}

MODEL_COLORS = {
    "ARIMA": "#94A3B8",
    "Linear Regression": "#60A5FA",
    "Random Forest": "#34D399",
    "XGBoost": "#F59E0B",
    "LightGBM": "#A3E635",
    "SVR": "#2DD4BF",
    "LSTM": "#818CF8",
    "GRU": "#C084FC",
    "BiLSTM": "#38BDF8",
    "CNN-LSTM": "#FB7185",
    "Transformer": "#FBBF24",
    "Ensemble (Weighted)": "#F472B6",
    "Ensemble (Meta-Model)": "#E879F9",
    "Naive Baseline": "#64748B",
}
