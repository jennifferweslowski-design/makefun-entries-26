// Donchian breakout trend follower for hourly Solana bars.
//
// A symbol is bought only when its close breaks the prior 20-hour high
// while the 12h EMA sits above the 36h EMA, so entries need both a fresh
// breakout and an established uptrend. Position size is set from ATR:
// risk about 1.2% of equity to a 2.6-ATR trailing stop, capped between
// 10% and 23% of equity, at most four names at once. Exits are the
// trailing stop, a hard -6% stop, or the end of the 72h window; a name
// that stops out cools down for six hours before it can re-enter.

import { runBars } from './vendor/makefun-bars.ts';
import type { BarsState, Batch, OrderInput } from './vendor/makefun-bars.ts';

interface Track {
  closes: number[];
  highs: number[];
  lows: number[];
}

const history = new Map<string, Track>();
const entryAt = new Map<string, number>();
const peakAt = new Map<string, number>();
const cooldownUntil = new Map<string, number>();
const SCORED_BARS = 72;

function ema(values: number[], span: number): number {
  const k = 2 / (span + 1);
  let out = values[0];
  for (const v of values.slice(1)) out = v * k + out * (1 - k);
  return out;
}

function atr(t: Track, span: number): number {
  const n = t.closes.length;
  let sum = 0;
  let count = 0;
  for (let i = Math.max(1, n - span); i < n; i++) {
    const range = Math.max(
      t.highs[i] - t.lows[i],
      Math.abs(t.highs[i] - t.closes[i - 1]),
      Math.abs(t.lows[i] - t.closes[i - 1]),
    );
    sum += range;
    count++;
  }
  return count ? sum / count : 0;
}

function onBatch(state: BarsState, batch: Batch): OrderInput[] {
  for (const bar of batch.bars) {
    let t = history.get(bar.symbol);
    if (!t) {
      t = { closes: [], highs: [], lows: [] };
      history.set(bar.symbol, t);
    }
    t.closes.push(Number(bar.c));
    t.highs.push(Number(bar.h));
    t.lows.push(Number(bar.l));
  }
  if (state.warmingUp) return [];
  const scored = state.seq - state.warmupBars;
  const orders: OrderInput[] = [];
  const held = [...state.positions.entries()].filter(([, h]) => h.qty > 0n);

  if (scored >= SCORED_BARS - 2) {
    for (const [sym, h] of held) {
      orders.push({ side: 'sell', symbol: sym, qty: h.qty, max_slippage_bps: 150 });
    }
    return orders;
  }

  const stillHeld = new Set<string>();
  for (const [sym, h] of held) {
    const t = history.get(sym);
    if (!t) continue;
    const close = t.closes[t.closes.length - 1];
    const peak = Math.max(peakAt.get(sym) ?? close, close);
    peakAt.set(sym, peak);
    const entry = entryAt.get(sym) ?? close;
    // 2.6 ATR of room: hourly Solana bars wick hard, and a tighter
    // trail kept shaking the bot out of breakouts that then ran.
    const trail = peak - 2.6 * atr(t, 14);
    if (close < trail || close < entry * 0.94) {
      orders.push({ side: 'sell', symbol: sym, qty: h.qty, max_slippage_bps: 150 });
      entryAt.delete(sym);
      peakAt.delete(sym);
      cooldownUntil.set(sym, scored + 6);
    } else {
      stillHeld.add(sym);
    }
  }

  let slots = 4 - stillHeld.size;
  let spendable = state.cash;
  const candidates: { sym: string; strength: number; weight: number }[] = [];
  for (const [sym, t] of history) {
    if (stillHeld.has(sym) || t.closes.length < 37) continue;
    if ((cooldownUntil.get(sym) ?? -1) > scored) continue;
    const close = t.closes[t.closes.length - 1];
    const priorHigh = Math.max(...t.highs.slice(-21, -1));
    if (close <= priorHigh) continue;
    if (ema(t.closes.slice(-48), 12) <= ema(t.closes.slice(-48), 36)) continue;
    const atrPct = atr(t, 14) / close;
    if (!(atrPct > 0)) continue;
    const weight = Math.min(0.23, Math.max(0.10, 0.012 / (2.6 * atrPct)));
    candidates.push({ sym, strength: close / priorHigh - 1, weight });
  }
  candidates.sort((a, b) => b.strength - a.strength);
  for (const cand of candidates) {
    if (slots <= 0) break;
    let notional = BigInt(Math.floor(Number(state.equity) * cand.weight));
    if (notional > spendable) notional = spendable;
    if (notional < 2_000_000n) continue;
    const impact = state.impactBps(cand.sym, notional);
    if (impact !== null && impact > 60n) continue;
    orders.push({
      side: 'buy', symbol: cand.sym,
      notional_quote_units: notional, max_slippage_bps: 120,
    });
    const t = history.get(cand.sym);
    if (t) {
      entryAt.set(cand.sym, t.closes[t.closes.length - 1]);
      peakAt.set(cand.sym, t.closes[t.closes.length - 1]);
    }
    spendable -= notional;
    slots--;
  }
  return orders;
}

await runBars({ onBatch });
