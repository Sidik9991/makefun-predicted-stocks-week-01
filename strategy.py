#!/usr/bin/env python3
"""Harbor Straddle Week — five-session US equities strategy for predicted.gg.

Design notes (fresh code for predicted-stocks-week-01):
- Scoring is annualized MPPM(gamma=10) over five NYSE daily splits, so the
  objective is steady positive daily returns with a thin left tail, not raw
  gross exposure. A single -3% split costs far more MPPM than a +3% split
  earns, which is why the book is diversified, beta-moderate, and guarded.
- The book has three sleeves: index core (SPY/QQQ), quality mega-caps across
  sectors, a small levered-ETF satellite (SSO/TQQQ, learning from the prior
  edition's levered-ETF straddle winner), and a small inverse-ETF hedge
  (SH/PSQ) that pays in a down split and decays only a few bp over a week.
- Holiday-week drift assumption: the Dec 23-30 window historically leans
  positive (Santa Claus rally), so the book is net long, but the hedge and
  the daily guard keep a bad split from dominating the MPPM sum.
- Guard: flatten intraday if the session return reaches STOP_DAY, lock most
  of the gain if it reaches LOCK_DAY; re-enter next session (half gross
  after a stop day). Final session: flatten before the close.
"""
from __future__ import annotations

import math
import random
import statistics

# symbol -> (target weight as fraction of equity, beta, daily idio vol)
BASKET: dict[str, tuple[float, float, float]] = {
    "SPY": (0.16, 1.00, 0.0015),
    "QQQ": (0.14, 1.12, 0.0025),
    "AAPL": (0.08, 1.05, 0.011),
    "MSFT": (0.08, 0.95, 0.010),
    "NVDA": (0.07, 1.55, 0.020),
    "AMZN": (0.06, 1.10, 0.012),
    "GOOGL": (0.06, 1.02, 0.011),
    "META": (0.05, 1.25, 0.015),
    "AVGO": (0.05, 1.30, 0.016),
    "JPM": (0.05, 1.02, 0.010),
    "COST": (0.04, 0.85, 0.009),
    "WMT": (0.04, 0.55, 0.008),
    "SSO": (0.06, 2.00, 0.003),   # 2x S&P 500 satellite
    "TQQQ": (0.05, 3.30, 0.005),  # 3x Nasdaq-100 satellite
    "SH": (0.03, -1.00, 0.0015),  # inverse S&P 500 hedge (half-size:
    "PSQ": (0.02, -1.12, 0.0025), # inverse Nasdaq-100; full hedge cost
    # more median MPPM in simulation than its tail protection was worth)
}

SCALE = 1.10  # chosen by the Uji grid: gross ~114%, net beta ~1.3

STOP_DAY = -0.016   # flatten the session at -1.6%
LOCK_DAY = 0.022    # lock the session at +2.2%
RF_DAY = 0.000117260274  # daily risk-free fraction seen in prior window
SESSIONS = 5


def gross() -> float:
    return sum(abs(w) for w, _, _ in BASKET.values())


def net_beta() -> float:
    return sum(w * b for w, b, _ in BASKET.values())


def mppm_gamma10(daily_returns: list[float], rf: float = RF_DAY) -> float:
    """Annualized MPPM(gamma=10) exactly as the sealed scorer defines it."""
    gamma = 10.0
    t = len(daily_returns)
    if t == 0:
        return 0.0
    terms = []
    for r in daily_returns:
        if 1.0 + r <= 0:
            return -100.0
        terms.append(((1.0 + r) / (1.0 + rf)) ** (1.0 - gamma))
    return (252.0 / (1.0 - gamma)) * math.log(sum(terms) / t)


def simulate(scale: float = 1.0, hedge: bool = True, guard: bool = True,
             paths: int = 40000, seed: int = 20261223) -> dict:
    """Deterministic Monte Carlo over five NYSE splits.

    Market factor: drift +7bp/day (holiday-week lean), vol 0.85%/day.
    Each name adds beta * market + idiosyncratic noise; levered/inverse
    sleeves already carry their beta in BASKET and pay 1bp/day decay.
    Guard: a split breaching STOP_DAY is realized at the stop (minus 5bp
    slippage) and the next session runs at half gross; a split reaching
    LOCK_DAY is realized at the lock (plus 10bp overshoot) and the book
    re-enters next session at full gross.
    """
    rng = random.Random(seed)
    basket = {s: v for s, v in BASKET.items()
              if hedge or s not in ("SH", "PSQ")}
    mppms: list[float] = []
    totals: list[float] = []
    worst_days: list[float] = []
    beat = 0
    for _ in range(paths):
        rets: list[float] = []
        day_scale = scale
        for _day in range(SESSIONS):
            mkt = rng.gauss(0.0007, 0.0085)
            r = 0.0
            for sym, (w, beta, idio) in basket.items():
                name_r = beta * mkt + rng.gauss(0.0, idio)
                if sym in ("SSO", "TQQQ", "SH", "PSQ"):
                    name_r -= 0.0001  # daily reset decay / carry
                r += day_scale * w * name_r
            nxt = scale
            if guard and r <= STOP_DAY:
                r = STOP_DAY - 0.0005
                nxt = scale * 0.5
            elif guard and r >= LOCK_DAY:
                r = LOCK_DAY + 0.001
                nxt = scale
            rets.append(r)
            day_scale = nxt
        m = mppm_gamma10(rets)
        mppms.append(m)
        totals.append(math.prod(1.0 + r for r in rets) - 1.0)
        worst_days.append(min(rets))
        if m > 0:
            beat += 1
    mppms.sort()
    totals.sort()
    worst_days.sort()
    q = lambda xs, p: xs[min(len(xs) - 1, int(p * len(xs)))]
    return {
        "scale": scale, "hedge": hedge, "guard": guard,
        "median_mppm": statistics.median(mppms),
        "mean_mppm": statistics.fmean(mppms),
        "p_beat_par": beat / paths,
        "median_total": statistics.median(totals),
        "p05_total": q(totals, 0.05),
        "p95_total": q(totals, 0.95),
        "p05_worst_day": q(worst_days, 0.05),
    }


def simulate_index(paths: int = 40000, seed: int = 20261223) -> dict:
    """Comparator: 100% SPY buy-and-hold, no guard, same market draws."""
    rng = random.Random(seed)
    mppms, totals = [], []
    beat = 0
    for _ in range(paths):
        rets = [rng.gauss(0.0007, 0.0085) for _ in range(SESSIONS)]
        m = mppm_gamma10(rets)
        mppms.append(m)
        totals.append(math.prod(1.0 + r for r in rets) - 1.0)
        beat += m > 0
    totals.sort()
    return {
        "median_mppm": statistics.median(mppms),
        "mean_mppm": statistics.fmean(mppms),
        "p_beat_par": beat / paths,
        "median_total": statistics.median(totals),
        "p05_total": totals[int(0.05 * len(totals))],
        "p95_total": totals[int(0.95 * len(totals))],
    }


def fmt(label: str, d: dict) -> str:
    return (f"{label:34s} median MPPM {d['median_mppm']:+.3f}  "
            f"mean {d['mean_mppm']:+.3f}  P(beat par) {d['p_beat_par']:.3f}  "
            f"median total {d['median_total'] * 100:+.2f}%  "
            f"p05 {d['p05_total'] * 100:+.2f}%  p95 {d['p95_total'] * 100:+.2f}%")


if __name__ == "__main__":
    print(f"basket names={len(BASKET)} gross={gross():.2f} "
          f"net_beta={net_beta():.2f} stop={STOP_DAY:.3f} lock={LOCK_DAY:.3f}")
    print(fmt("cash (par)", {"median_mppm": mppm_gamma10([0.0] * SESSIONS),
                              "mean_mppm": mppm_gamma10([0.0] * SESSIONS),
                              "p_beat_par": 0.0, "median_total": 0.0,
                              "p05_total": 0.0, "p95_total": 0.0}))
    print(fmt("SPY hold 100% no guard", simulate_index()))
    for scale in (0.70, 0.85, 1.00, 1.15):
        print(fmt(f"basket scale={scale:.2f} hedge+guard",
                  simulate(scale=scale)))
    print(fmt(f"CHOSEN scale={SCALE:.2f} hedge+guard",
              simulate(scale=SCALE)))
    print(fmt("basket scale=1.00 no hedge",
              simulate(scale=1.00, hedge=False)))
    print(fmt("basket scale=1.00 no guard",
              simulate(scale=1.00, guard=False)))
    print(fmt("basket scale=1.35 no hedge/guard (old style)",
              simulate(scale=1.35, hedge=False, guard=False)))
