import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pa import bars, data  # noqa: E402


def frame(rows):
    return pd.DataFrame(rows, columns=["open", "high", "low", "close"],
                        index=pd.date_range("2026-01-05", periods=len(rows), freq="5min"))


def test_strong_bull_bar():
    df = bars.classify(frame([[10, 11, 9, 10], [10, 12.1, 9.9, 12]]))
    last = df.iloc[-1]
    assert last.is_bull_trend_bar and last.is_strong_bull and not last.is_doji
    assert bars.label(last) == "strong bull"


def test_doji_and_inside():
    df = bars.classify(frame([[10, 12, 8, 11], [10, 11, 9, 10.1]]))
    last = df.iloc[-1]
    assert last.is_doji and last.is_inside
    assert bars.label(last) == "inside"


def test_bull_reversal_shape():
    # long lower tail, closes near the high
    df = bars.classify(frame([[10, 10.5, 9.5, 10], [10, 10.4, 8, 10.3]]))
    assert df.iloc[-1].is_bull_reversal_shape


def test_synthetic_is_valid_ohlc():
    df = data.synthetic(500)
    assert (df.high >= df[["open", "close"]].max(axis=1)).all()
    assert (df.low <= df[["open", "close"]].min(axis=1)).all()
