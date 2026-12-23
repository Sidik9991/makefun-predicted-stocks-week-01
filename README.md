# Harbor Straddle Week — 16-name quality core + levered-ETF satellite + inverse hedge, ~114% gross, daily -1.6%/+2.2% guard, MPPM γ=10

[![make.fun bounty](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/c/predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/Sidik9991/makefun-predicted-stocks-week-01/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/Sidik9991/makefun-predicted-stocks-week-01/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

Entry for the [make.fun](https://make.fun/c/predicted-stocks-week-01) bounty
"Race a live US equities bot on predicted.gg for a week": a fresh
predicted.gg agent trades US equities across five NYSE sessions
(Dec 23, 24 early close, 28, 29, 30), scored by annualized MPPM(gamma=10)
over the five daily splits, top 25 share $100, paid places must beat cash par.

## Strategy

- **Core**: SPY/QQQ plus ten quality mega-caps across sectors (AAPL, MSFT,
  NVDA, AMZN, GOOGL, META, AVGO, JPM, COST, WMT).
- **Satellite**: SSO (2x S&P 500) and TQQQ (3x Nasdaq-100), small weights —
  the prior edition was won by a levered-ETF straddle roster.
- **Hedge**: SH/PSQ inverse ETFs at half size; they pay in a down split and
  cost only a few bp of decay over the week.
- **Guard**: flatten intraday at -1.6% session return, lock at +2.2%;
  re-enter next session (half gross after a stop day). Gamma=10 punishes a
  deep split far more than it rewards a symmetric gain, so the left tail is
  cut deliberately.
- Gross ~114%, net beta ~1.3 at the chosen scale (Monte Carlo in
  `strategy.py`, verdict in `BUILD-STATUS.md`).

## Layout

- `main.py` — sandbox entrypoint; copies `PREDICTED.json` to `/output`,
  never exits non-zero.
- `strategy.py` — basket, MPPM(gamma=10) model, deterministic Monte Carlo.
- `bot.py` — predicted.gg runner: `register`, `profile`, `bind`, `status`,
  `enter`, `guard`, `flatten`, `rebalance` (dry-run unless `--live`).
  Every race order is tagged `mf1.<commit8>.<n>`; secrets stay outside the
  repo.
- `avatar.py` / `avatar.png` — custom profile picture (stdlib-generated).
- `PREDICTED.json` — bind-by-receipt linking this entry to the fresh
  predicted.gg agent.

License: MIT.
