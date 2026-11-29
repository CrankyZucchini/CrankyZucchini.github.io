# Price Action Lab

Learning Al Brooks style price action by turning each idea into a small
Python experiment. Each experiment asks one question Brooks makes a claim
about, measures it on real bars, and compares with a random-walk control.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q tests
python experiments/01_bar_anatomy.py                     # SPY 5-minute bars from Yahoo
python experiments/01_bar_anatomy.py --source synthetic  # offline random-walk control
```

Charts are written to `output/`.

## How Brooks reads a chart (the short version)

1. **Read every bar.** Each bar is a fight between bulls and bears. Body size
   and where it closes tell you who won and by how much.
2. **Context beats any single bar.** The same bar means different things in a
   strong trend, a weak trend, or a trading range.
3. **Markets are in a trend or a trading range** (Brooks says ranges most of the
   time). Most breakouts out of ranges fail; most trend reversal attempts fail.
4. **The 20-bar EMA** is the only indicator he uses, as a quick read of trend.
5. **Count the legs.** Pullbacks often come in two legs (H1/H2, L1/L2), and
   many setups are about the second attempt.
6. **Signal bar + entry bar.** A setup is a pattern plus a good signal bar,
   entered on a stop one tick beyond it.

Suggested reading: *Trading Price Action Trends* (Brooks), and his free
Encyclopedia / course glossary on brookstradingcourse.com for terms.

## Roadmap

| # | Experiment | Brooks idea you learn | Status |
|---|------------|----------------------|--------|
| 01 | Bar anatomy and follow-through | trend bars, dojis, inside/outside bars, strong closes, context vs EMA | done |
| 02 | Swing highs/lows and legs | how swings form, higher highs / lower lows, measuring legs | next |
| 03 | Trend vs trading range detector | always-in direction, bars above/below EMA, overlap between bars | |
| 04 | High 1 / High 2, Low 1 / Low 2 counting | pullback counting, the most common Brooks entries | |
| 05 | Breakouts and failed breakouts | breakout follow-through, the "80% of range breakouts fail" claim | |
| 06 | Wedges and three-push patterns | trend exhaustion and reversal setups | |
| 07 | Measured moves | leg 1 = leg 2 projections as profit targets | |
| 08 | Simple backtest of one setup | stop beyond signal bar, target 1R/2R, win rate vs payoff (the "trader's equation") | |

Each experiment should end with a short note: what Brooks claims, what the
data showed, and what you would change.

## Experiment 01 notes

**Claim:** a strong trend bar (body >= 50% of its range, closing in the top
or bottom 25%) shows control, so the next bar tends to follow through.
Strong bars that agree with the EMA (with-trend) should work better than
ones against it.

**Things to look at in the output**

- Compare every row to the **baseline** row, not to 50%.
- `broke_high` after a strong bull bar is high even on random data, because
  the next bar opens near this bar's close which is already near its high.
  That is a mechanical effect, not an edge. Spotting traps like this is half
  of doing this kind of research.
- `up_close` and `move_in_r` are the fairer follow-through measures.
- The context table splits strong bars into with-trend and counter-trend.
  On the synthetic data the with-trend side only wins because the generator
  has drift regimes built in. On real SPY data, see if the gap holds.

**Try next:** change `TREND_BODY` and `STRONG_CLOSE` in `pa/bars.py`, run on
15m or daily bars, or look 3 bars ahead instead of 1.

## Layout

```
pa/data.py      load bars (Yahoo, CSV, synthetic random walk)
pa/bars.py      bar anatomy and Brooks bar labels, 20 EMA
pa/plot.py      candlestick chart with markers
experiments/    one script per experiment
tests/          sanity tests for the bar logic
```
