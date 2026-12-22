"""Cross-sectional momentum rotation over hourly Solana bars.

Every six hours the seven symbols are ranked by a blend of 24h and 6h
returns. The bot holds the top three that are also above their 24h EMA,
at roughly 24% of equity each, and drops anything that falls out of the
top three, breaks its EMA, or loses 8% from entry. In a flat or falling
tape the ranking still runs, but only names with positive 24h momentum
qualify, so the bot can sit in cash instead of forcing trades.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))
import makefun_bars

HISTORY = {}
ENTRY = {}
TARGET = 0.24
STOP = 0.08
REBALANCE_EVERY = 6
SCORED_BARS = 72


def ema(values, span):
    k = 2.0 / (span + 1)
    out = values[0]
    for v in values[1:]:
        out = v * k + out * (1 - k)
    return out


def score(closes):
    if len(closes) < 25:
        return None
    day = closes[-1] / closes[-25] - 1.0
    six = closes[-1] / closes[-7] - 1.0
    return 0.65 * day + 0.35 * six, day


def on_batch(state, batch):
    for bar in batch["bars"]:
        HISTORY.setdefault(bar["symbol"], []).append(int(bar["c"]))
    if state.warming_up:
        return []
    scored = state.seq - state.warmup_bars
    held = {s: h for s, h in state.positions.items() if h.qty > 0}
    orders = []

    # Near the end of the 72h window, flatten rather than pay the
    # forced-close impact on every position at once.
    if scored >= SCORED_BARS - 2:
        for sym in sorted(held):
            orders.append({"side": "sell", "symbol": sym,
                           "qty": held[sym].qty, "max_slippage_bps": 150})
        return orders

    ranked = []
    for sym, closes in HISTORY.items():
        got = score(closes)
        if got is None:
            continue
        blended, day = got
        trend_ok = closes[-1] > ema(closes[-48:], 24)
        ranked.append((blended, day, trend_ok, sym))
    ranked.sort(reverse=True)
    wanted = [sym for blended, day, trend_ok, sym in ranked[:3]
              if day > 0 and trend_ok]

    for sym in sorted(held):
        closes = HISTORY.get(sym, [])
        entry = ENTRY.get(sym)
        stopped = entry and closes and closes[-1] < entry * (1 - STOP)
        # Rotation sells only happen on rebalance bars; between them a
        # name that slips to fourth place is noise, not a signal, and
        # churning it away costs more in fees than it saves.
        rotate = scored % REBALANCE_EVERY == 0 and sym not in wanted
        if rotate or stopped:
            orders.append({"side": "sell", "symbol": sym,
                           "qty": held[sym].qty, "max_slippage_bps": 150})
            ENTRY.pop(sym, None)

    if scored % REBALANCE_EVERY != 0 and held:
        return orders
    spendable = state.cash
    for sym in wanted:
        if sym in held:
            continue
        notional = int(state.equity * TARGET)
        notional = min(notional, spendable)
        if notional < 2_000_000:  # below $2, not worth the fees
            continue
        if state.impact_bps(sym, notional) > 60:
            continue
        orders.append({"side": "buy", "symbol": sym,
                       "notional_quote_units": notional,
                       "max_slippage_bps": 120})
        ENTRY[sym] = HISTORY[sym][-1]
        spendable -= notional
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
