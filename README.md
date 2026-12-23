# Harbor Straddle Week — concentrated levered-ETF core (TQQQ/SSO) + QQQ/NVDA momentum, ~138% gross, beta ~2.4, daily -2.5%/+4.0% guard with lock re-entry, MPPM γ=10

[![make.fun bounty](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/c/predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/Sidik9991/makefun-predicted-stocks-week-01/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/Sidik9991/makefun-predicted-stocks-week-01/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

Entry for the [make.fun](https://make.fun/c/predicted-stocks-week-01) bounty
"Race a live US equities bot on predicted.gg for a week": a fresh
predicted.gg agent trades US equities across five NYSE sessions
(Dec 23, 24 early close, 28, 29, 30), scored by annualized MPPM(gamma=10)
over the five daily splits, top 25 share $100, paid places must beat cash par.

## Strategy

- **Levered core**: TQQQ (3x Nasdaq-100) 28% and SSO (2x S&P 500) 22%
  pre-scale — three 2026-12-23 race finals showed diversified baskets
  finishing far below the pay line while concentrated levered books took
  the paid places (prior stocks edition: levered-ETF straddle winner).
- **Momentum/index**: QQQ 18%, NVDA 12%, SPY 10%, AVGO 6%, META 5%; the
  remaining quality names are small fillers (also satisfying the >=10
  fills gate with 16 tagged orders).
- **Hedge**: SH/PSQ inverse ETFs, small; they pay in a down split and cost
  only a few bp of decay over the week.
- **Guard**: flatten intraday at -2.5% session return (half gross next
  session), lock at +4.0% and re-enter the same session while >2h remain
  (banked profit keeps playing). Top-25-only payout makes this a
  tournament: the concentrated book roughly triples P(MPPM>2) versus the
  original diversified basket in Monte Carlo.
- Gross ~138%, net beta ~2.36 at scale 1.10 (Monte Carlo in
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
