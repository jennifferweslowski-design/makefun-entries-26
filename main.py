"""Oversold dip buyer for hourly Solana bars.

The opposite temperament to a momentum bot: this one waits for a name
that is still in a longer uptrend (close above its 48h EMA) to get
knocked down to an RSI under 35 and below its 20h Bollinger lower band,
then buys the washout at 20% of equity, at most four names. It sells
into the snap-back when RSI recovers past 55, takes profit at +6%, and
admits defeat at -7% or after 30 hours without a recovery.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))
import makefun_bars

CLOSES = {}
ENTRY = {}
ENTRY_BAR = {}
SCORED_BARS = 72
WEIGHT = 0.20
MAX_NAMES = 4


def ema(values, span):
    k = 2.0 / (span + 1)
    out = values[0]
    for v in values[1:]:
        out = v * k + out * (1 - k)
    return out


def rsi(closes, span=14):
    if len(closes) <= span:
        return 50.0
    gains = 0.0
    losses = 0.0
    for i in range(len(closes) - span, len(closes)):
        change = closes[i] / closes[i - 1] - 1.0
        if change > 0:
            gains += change
        else:
            losses -= change
    if losses == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + gains / losses)


def lower_band(closes, span=20):
    window = closes[-span:]
    mean = sum(window) / len(window)
    var = sum((v - mean) ** 2 for v in window) / len(window)
    return mean - 2.0 * math.sqrt(var)


def on_batch(state, batch):
    for bar in batch["bars"]:
        CLOSES.setdefault(bar["symbol"], []).append(int(bar["c"]))
    if state.warming_up:
        return []
    scored = state.seq - state.warmup_bars
    held = {s: h for s, h in state.positions.items() if h.qty > 0}
    orders = []

    if scored >= SCORED_BARS - 2:
        for sym in sorted(held):
            orders.append({"side": "sell", "symbol": sym,
                           "qty": held[sym].qty, "max_slippage_bps": 150})
        return orders

    still_held = set()
    for sym in sorted(held):
        closes = CLOSES.get(sym, [])
        if not closes:
            continue
        close = closes[-1]
        entry = ENTRY.get(sym, close)
        held_bars = scored - ENTRY_BAR.get(sym, scored)
        exit_now = (
            rsi(closes) > 55
            or close > entry * 1.06
            or close < entry * 0.93
            or held_bars >= 30
        )
        if exit_now:
            orders.append({"side": "sell", "symbol": sym,
                           "qty": held[sym].qty, "max_slippage_bps": 150})
            ENTRY.pop(sym, None)
            ENTRY_BAR.pop(sym, None)
        else:
            still_held.add(sym)

    slots = MAX_NAMES - len(still_held)
    spendable = state.cash
    dips = []
    for sym, closes in CLOSES.items():
        if sym in still_held or len(closes) < 49:
            continue
        close = closes[-1]
        if close <= ema(closes[-72:], 48) * 0.97:
            continue  # longer trend is down: a dip can keep dipping
        reading = rsi(closes)
        if reading < 35 and close < lower_band(closes):
            dips.append((reading, sym))
    dips.sort()
    for reading, sym in dips:
        if slots <= 0:
            break
        notional = min(int(state.equity * WEIGHT), spendable)
        if notional < 2_000_000:
            continue
        if state.impact_bps(sym, notional) > 60:
            continue
        orders.append({"side": "buy", "symbol": sym,
                       "notional_quote_units": notional,
                       "max_slippage_bps": 120})
        ENTRY[sym] = CLOSES[sym][-1]
        ENTRY_BAR[sym] = scored
        spendable -= notional
        slots -= 1
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
