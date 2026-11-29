"""Experiment 01 logic, shared by the command-line script and the web page."""
from __future__ import annotations

import pandas as pd

from . import bars


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = bars.classify(df)
    df["ema20"] = bars.ema(df.close)
    return df


def follow_through(df: pd.DataFrame) -> pd.DataFrame:
    """For each bar label: how did the NEXT bar behave?

    up_close   share of next bars that closed above this bar's close
    broke_high share of next bars that traded above this bar's high
    broke_low  share of next bars that traded below this bar's low
    move_in_r  next close minus this close, in units of this bar's range
    """
    nxt = df.shift(-1)
    t = pd.DataFrame(
        {
            "label": df.apply(bars.label, axis=1),
            "up_close": nxt.close > df.close,
            "broke_high": nxt.high > df.high,
            "broke_low": nxt.low < df.low,
            "move_in_r": (nxt.close - df.close) / df["range"].replace(0, float("nan")),
        }
    ).iloc[:-1]
    g = t.groupby("label").agg(
        bars=("up_close", "size"),
        up_close=("up_close", "mean"),
        broke_high=("broke_high", "mean"),
        broke_low=("broke_low", "mean"),
        move_in_r=("move_in_r", "mean"),
    )
    g = g.sort_values("bars", ascending=False)
    base = t[["up_close", "broke_high", "broke_low", "move_in_r"]].mean()
    g.loc["ALL BARS (baseline)"] = [len(t), *base.values]
    g["bars"] = g["bars"].astype(int)
    return g


def context_split(df: pd.DataFrame) -> pd.DataFrame:
    """Strong bars with and against the EMA. Brooks: context beats any single bar."""
    nxt = df.shift(-1)
    above = df.close > df.ema20
    rows = {}
    for name, mask, sign in [
        ("strong bull, above EMA (with trend)", df.is_strong_bull & above, 1),
        ("strong bull, below EMA (counter)", df.is_strong_bull & ~above, 1),
        ("strong bear, below EMA (with trend)", df.is_strong_bear & ~above, -1),
        ("strong bear, above EMA (counter)", df.is_strong_bear & above, -1),
    ]:
        m = mask.iloc[:-1]
        same_dir = (sign * (nxt.close - df.close) > 0).iloc[:-1][m]
        rows[name] = {"bars": int(m.sum()), "next_bar_same_direction": same_dir.mean()}
    out = pd.DataFrame(rows).T
    out["bars"] = out["bars"].astype(int)
    return out


def chart_png(df: pd.DataFrame, title: str, last: int = 150) -> bytes:
    import io

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from . import plot

    tail = df.tail(last)
    fig, ax = plt.subplots(figsize=(15, 6))
    plot.candles(tail, ax=ax,
                 marks={"strong bull": tail.is_strong_bull, "strong bear": tail.is_strong_bear},
                 title=title)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110)
    plt.close(fig)
    return buf.getvalue()
