"""Minimal candlestick plotting with matplotlib (no extra dependencies)."""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd


def candles(df: pd.DataFrame, ax=None, ema_col: str | None = "ema20", marks: dict | None = None, title: str = ""):
    """Plot bars by position (no gaps for nights/weekends).

    marks: {"label": boolean Series} -> a marker under/over each True bar.
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(14, 6))
    x = range(len(df))
    for i, (o, h, l, c) in enumerate(df[["open", "high", "low", "close"]].itertuples(index=False)):
        color = "#2a9d8f" if c >= o else "#e76f51"
        ax.vlines(i, l, h, color=color, linewidth=1)
        ax.add_patch(plt.Rectangle((i - 0.35, min(o, c)), 0.7, max(abs(c - o), 1e-9), color=color))
    if ema_col and ema_col in df:
        ax.plot(list(x), df[ema_col].values, color="#264653", linewidth=1.2, label="EMA 20")
    pad = (df.high.max() - df.low.min()) * 0.02
    for (name, mask), m in zip((marks or {}).items(), ["^", "v", "o", "s", "D"]):
        pos = [i for i, v in enumerate(mask.reindex(df.index).fillna(False)) if v]
        y = df.low.iloc[pos] - pad if m == "^" else df.high.iloc[pos] + pad
        ax.scatter(pos, y, marker=m, s=30, label=name, zorder=3)
    step = max(1, len(df) // 10)
    ax.set_xticks(list(x)[::step])
    ax.set_xticklabels([t.strftime("%m-%d %H:%M") for t in df.index[::step]], rotation=30, fontsize=8)
    ax.set_xlim(-1, len(df))
    ax.set_title(title)
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(alpha=0.2)
    return ax
