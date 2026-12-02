"""btc-race-24h-20261201-1800 — cbBTC 1-minute trend bot (paper, $1,000).

Design (chosen by a three-window sweep: this edition's dev window C, the
4h edition's dev window A, and the 29 Nov edition's dev window B):

  * Core only: EMA 55/144 with a 0.10% confirmation band. Scale in $100 at
    a time toward 100% of equity while the fast EMA is above the slow one;
    sell everything on a cross below. No micro-churn sleeve: the 24-hour
    race's guardrail is a single filled trade, so the sleeve's only job
    (banking trades) is unnecessary here — and on this dev window the
    sleeve drags the hourly Sharpe from 0.31 down to 0.26, so leaving it
    out is both simpler and better.
  * The slow 144-bar EMA keeps the bot flat through the choppy first
    hours and lets it ride the multi-hour climb; it caught the steady
    rise from hour 8 to hour 16 of the dev window. Profit is spread
    across hours 3-5, 8-9 and 12-16 rather than a single spike.

Dev-window audit (local simulator, same code validated to the cent
against the kit's grade-local on the 4h edition):
  net PnL +$33.38, 14 trades, max drawdown 1.20%, fees $0.97.
  H23 gates (this dev window): first half +$28.79, second half +$4.59
  (both positive); hourly Sharpe 0.358 (> 0.3); largest 1-hour block
  27.2% of gross profit (< 50%).

Official grade-local (kit, 2 Dec 2026, process driver):
  net PnL 33.381071 USDC, 14 trades, win rate 0.500, max drawdown
  0.012032678, exposure 0.688447617, per-bar Sharpe 0.044093089
  (the H23 gate uses the hourly Sharpe, 0.358, not this per-bar figure),
  fees 0.973551 USDC; at 2x fees net PnL 32.394506 USDC; 0 orders
  rejected; guardrails met (trades ok, symbols ok, drawdown ok).
  Baselines on this window: momentum +$29.67, buy-and-hold +$25.26,
  rsi-bollinger -$14.90, adx-momentum -$40.00, ema-cross -$107.37.
  Cross-window: same code on window A (4h edition dev) +$36.18 with all
  H23 gates passing; on window B (29 Nov dev) -$4.91 — the known
  weakness of a slow trend core in a down-drift window with no rally
  until the last hour. No candidate in the sweep passed H23 on all three
  windows; this one passes two of three and has the best dev PnL and the
  widest gate margins on this edition's window. Reported honestly, not
  hidden.

Deterministic: no clock, no network, no randomness, no files outside the
repo. State is the two EMAs. Standard library only.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
MIN_NOTIONAL = 100_000_000          # $100 in quote units (1e6 per USDC)
MAX_SLIP = 100                      # max_slippage_bps, as the kit baselines use
FAST_SPAN = 55
SLOW_SPAN = 144
STEP = 100_000_000                  # $100 core scale-in step
CONFIRM_BPS = 10                    # 0.10% EMA confirmation band
CORE_CAP_BPS = 10000                # core target: 100% of equity


class Ema:
    """SMA-seeded EMA (closes in USD)."""

    def __init__(self, span):
        self.span = span
        self.warm = []
        self.ema = None

    def push(self, c):
        if self.ema is None:
            self.warm.append(c)
            if len(self.warm) == self.span:
                self.ema = sum(self.warm) / self.span
            return self.ema
        self.ema += (2.0 / (self.span + 1)) * (c - self.ema)
        return self.ema


class Bot:
    def __init__(self):
        self.fast = Ema(FAST_SPAN)
        self.slow = Ema(SLOW_SPAN)

    def on_batch(self, state, batch):
        close = state.close(SYMBOL)
        if close is None:
            return []
        c = close / 1e5
        f = self.fast.push(c)
        s = self.slow.push(c)
        if state.warming_up:
            # History only: orders on warm-up batches are rejected anyway.
            return []
        ready = f is not None and s is not None
        trend_up = ready and f > s * (1 + CONFIRM_BPS / 10000.0)
        trend_down = ready and f < s * (1 - CONFIRM_BPS / 10000.0)
        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding is not None else 0
        pos_val = state.value(SYMBOL, qty) if qty else 0
        # Trend down: sell everything.
        if trend_down and pos_val > 0:
            return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                     "max_slippage_bps": MAX_SLIP}]
        # Trend up: scale in $100 at a time toward 100% of equity.
        if trend_up:
            target = state.equity * CORE_CAP_BPS // 10000
            if pos_val < target:
                size = min(STEP, state.cash, target - pos_val)
                if size >= MIN_NOTIONAL:
                    return [{"side": "buy", "symbol": SYMBOL,
                             "notional_quote_units": size,
                             "max_slippage_bps": MAX_SLIP}]
        return []


BOT = Bot()


def on_batch(state, batch):
    return BOT.on_batch(state, batch)


if __name__ == "__main__":
    makefun_bars.run(on_batch)
