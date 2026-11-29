"""Experiment 01: Bar anatomy and follow-through.

Question: Brooks says a strong trend bar (big body, closing near its
extreme) shows one side is in control, so the next bars are more likely
to go the same way ("follow-through"). Is that visible in the data,
and does context (above or below the 20 EMA) change it?

Run:
    python experiments/01_bar_anatomy.py                     # SPY 5m from Yahoo
    python experiments/01_bar_anatomy.py --source synthetic  # offline control
    python experiments/01_bar_anatomy.py --ticker QQQ --interval 15m
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from pa import data, experiment01 as ex  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["yahoo", "synthetic", "csv"], default="yahoo")
    ap.add_argument("--ticker", default="SPY")
    ap.add_argument("--interval", default="5m")
    ap.add_argument("--period", default="60d")
    ap.add_argument("--csv")
    ap.add_argument("--out", default=str(ROOT / "output"))
    a = ap.parse_args()

    if a.source == "yahoo":
        df = data.load_yahoo(a.ticker, a.period, a.interval)
        name = f"{a.ticker} {a.interval}"
    elif a.source == "csv":
        df = data.load_csv(a.csv)
        name = Path(a.csv).stem
    else:
        df = data.synthetic()
        name = "synthetic random walk"

    df = ex.prepare(df)

    pd.set_option("display.float_format", "{:.2f}".format)
    pd.set_option("display.width", 120)
    print(f"\n=== {name}: {len(df)} bars ===\n")
    print("Next-bar behaviour by bar type (compare each row with the baseline):")
    print(ex.follow_through(df))
    print("\nStrong trend bars, with vs against the 20 EMA:")
    print(ex.context_split(df))

    out = Path(a.out)
    out.mkdir(exist_ok=True)
    path = out / f"01_bar_anatomy_{name.replace(' ', '_')}.png"
    path.write_bytes(ex.chart_png(df, f"{name}: last 150 bars, strong trend bars marked"))
    print(f"\nChart saved to {path}")


if __name__ == "__main__":
    main()
