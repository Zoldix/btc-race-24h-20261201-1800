# btc-race-24h-20261201-1800

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/Zoldix/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/Zoldix/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

BTC trading bot for make.fun `btc-race-24h-20261201-1800`: a paper-trading bot
for Coinbase Wrapped BTC (cbBTC) on 1-minute bars, $1,000 starting capital,
24-hour live race. Python 3.13, standard library only.

## Strategy

A slow EMA trend core, no churn sleeve.

- **Core**: EMA 55/144 with a 0.10% confirmation band. Scales in $100 at a
  time toward 100% of equity while the fast EMA is above the slow one,
  sells everything on a cross below. The slow 144-bar EMA keeps the bot
  flat through chop and lets it ride multi-hour rallies; it caught the
  steady climb from hour 8 to hour 16 of the dev window, with profit
  spread across hours 3-5, 8-9 and 12-16 rather than a single spike.
- **No churn**: the 24-hour race's guardrail is a single filled trade, so
  a micro-churn sleeve has no job here — and on this dev window it drags
  the hourly Sharpe from 0.31 down to 0.26, so leaving it out is both
  simpler and better.

Deterministic: no clock, no network, no randomness, no files outside the
repo. State is the two EMAs.

## Results (dev window, kit `grade-local`, official metrics)

| | net PnL | trades | max drawdown |
|---|---|---|---|
| this bot | **+$33.38** | **14** | **1.20%** |
| momentum (kit) | +$29.67 | 1 | 1.94% |
| buy-and-hold (kit) | +$25.26 | 1 | 1.94% |
| rsi-bollinger (kit) | −$14.90 | 13 | 2.30% |
| adx-momentum (kit) | −$40.00 | 28 | 5.25% |
| ema-cross (kit) | −$107.37 | 72 | 11.43% |

Dev gates (H23, measured on this edition's dev window): first half +$28.79
and second half +$4.59 (both positive); hourly Sharpe 0.36 (> 0.3); no
single 1-hour block above 50% of gross profit (max 27.2%). Win rate 50%.
Fees $0.97 (at 2x fees net PnL still +$32.39). The local simulator
reproduces the official `grade-local` result to the cent (net PnL
$33.381071, 14 trades).

## Layout

- `main.py` — the bot (entry point).
- `vendor/makefun_bars.py` — the kit's Python bars-replay shim, copied
  byte-identical from the kit's `sdk/makefun_bars.py`.

## Run it

```sh
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```

## License

MIT. See `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=a5djtebc&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
