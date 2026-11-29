"""Bar anatomy: the vocabulary Brooks uses to read one bar at a time.

A bar has a range (high - low), a body (|close - open|) and two tails.
Brooks keeps asking: who was in control by the close, bulls or bears,
and how strongly? These columns turn that question into numbers.
"""
from __future__ import annotations

import pandas as pd

# Thresholds are judgement calls, not Brooks rules. Change them and see
# how the results move; that is part of the learning.
TREND_BODY = 0.5   # body >= 50% of range -> trend bar
DOJI_BODY = 0.25   # body <= 25% of range -> doji (neither side won)
STRONG_CLOSE = 0.25  # close within top/bottom 25% of range -> strong close


def anatomy(df: pd.DataFrame) -> pd.DataFrame:
    """Add measurement columns for every bar."""
    out = df.copy()
    rng = (out.high - out.low).replace(0, float("nan"))
    out["range"] = out.high - out.low
    out["body"] = (out.close - out.open).abs()
    out["body_pct"] = out.body / rng
    out["upper_tail_pct"] = (out.high - out[["open", "close"]].max(axis=1)) / rng
    out["lower_tail_pct"] = (out[["open", "close"]].min(axis=1) - out.low) / rng
    # 0 = closed on the low, 1 = closed on the high
    out["close_pos"] = (out.close - out.low) / rng
    out["direction"] = (out.close > out.open).map({True: "bull", False: "bear"})
    out.loc[out.close == out.open, "direction"] = "flat"
    return out


def classify(df: pd.DataFrame) -> pd.DataFrame:
    """Label each bar with Brooks-style names."""
    out = anatomy(df) if "body_pct" not in df.columns else df.copy()
    prev_h, prev_l = out.high.shift(), out.low.shift()

    out["is_doji"] = out.body_pct <= DOJI_BODY
    out["is_bull_trend_bar"] = (out.direction == "bull") & (out.body_pct >= TREND_BODY)
    out["is_bear_trend_bar"] = (out.direction == "bear") & (out.body_pct >= TREND_BODY)
    # Strong = trend bar that also closes near its extreme (small tail at the close)
    out["is_strong_bull"] = out.is_bull_trend_bar & (out.close_pos >= 1 - STRONG_CLOSE)
    out["is_strong_bear"] = out.is_bear_trend_bar & (out.close_pos <= STRONG_CLOSE)
    # Inside bar: contained in the prior bar (pause / barbwire).
    out["is_inside"] = (out.high <= prev_h) & (out.low >= prev_l)
    # Outside bar: engulfs the prior bar's range (both sides got trapped).
    out["is_outside"] = (out.high > prev_h) & (out.low < prev_l)
    # Reversal-bar shape: closes away from the tail it formed.
    # Bull reversal bar: big lower tail, closes in upper half.
    out["is_bull_reversal_shape"] = (out.lower_tail_pct >= 1 / 3) & (out.close_pos >= 0.5)
    out["is_bear_reversal_shape"] = (out.upper_tail_pct >= 1 / 3) & (out.close_pos <= 0.5)
    return out


def ema(series: pd.Series, n: int = 20) -> pd.Series:
    """Brooks's only indicator: the 20-bar exponential moving average."""
    return series.ewm(span=n, adjust=False).mean()


def label(row: pd.Series) -> str:
    """One readable name per bar (first match wins)."""
    if row.get("is_outside"):
        return "outside"
    if row.get("is_inside"):
        return "inside"
    if row.get("is_strong_bull"):
        return "strong bull"
    if row.get("is_strong_bear"):
        return "strong bear"
    if row.get("is_bull_trend_bar"):
        return "bull trend"
    if row.get("is_bear_trend_bar"):
        return "bear trend"
    if row.get("is_doji"):
        return "doji"
    return "other"
