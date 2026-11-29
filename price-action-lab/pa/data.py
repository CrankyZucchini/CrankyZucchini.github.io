"""Getting OHLC bars.

Every function returns a DataFrame indexed by timestamp with lowercase
columns: open, high, low, close (volume optional).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

COLS = ["open", "high", "low", "close"]


def _tidy(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):  # yfinance multi-ticker layout
        df.columns = df.columns.get_level_values(0)
    df = df.rename(columns=str.lower)
    keep = COLS + (["volume"] if "volume" in df.columns else [])
    return df[keep].dropna()


def load_yahoo(ticker: str = "SPY", period: str = "60d", interval: str = "5m") -> pd.DataFrame:
    """Download bars with yfinance. Brooks mostly trades the Emini 5-minute
    chart; SPY 5m is a free stand-in. Yahoo keeps only ~60 days of 5m data."""
    import yfinance as yf

    df = yf.download(ticker, period=period, interval=interval, auto_adjust=False, progress=False)
    if df.empty:
        raise RuntimeError(f"No data for {ticker} {period} {interval}")
    return _tidy(df)


def load_csv(path: str) -> pd.DataFrame:
    """Load a CSV with a date/time first column and OHLC columns."""
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    return _tidy(df)


def synthetic(n: int = 2000, seed: int = 7, start: float = 100.0) -> pd.DataFrame:
    """Random-walk bars with regime changes (trend up, trend down, range).

    Useful offline and as a *control*: any 'edge' you find here is noise,
    because the data has no real order flow behind it."""
    rng = np.random.default_rng(seed)
    drift = np.zeros(n)
    i = 0
    while i < n:  # alternate random regimes of 50-300 bars
        length = int(rng.integers(50, 300))
        drift[i : i + length] = rng.choice([0.03, -0.03, 0.0])
        i += length
    steps = drift + rng.normal(0, 0.25, n)
    close = start + np.cumsum(steps)
    open_ = np.r_[start, close[:-1]] + rng.normal(0, 0.05, n)
    wick_hi = np.abs(rng.normal(0, 0.15, n))
    wick_lo = np.abs(rng.normal(0, 0.15, n))
    high = np.maximum(open_, close) + wick_hi
    low = np.minimum(open_, close) - wick_lo
    idx = pd.date_range("2026-01-05 09:30", periods=n, freq="5min")
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close}, index=idx)
