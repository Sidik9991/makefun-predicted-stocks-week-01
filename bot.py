#!/usr/bin/env python3
"""Live runner for Harbor Straddle Week on predicted.gg.

Commands (all order-placing commands are dry-run unless --live is given):
  register   create the fresh predicted.gg agent; key+claim saved outside repo
  profile    set display name/bio and upload avatar.png
  bind       place the far-below-touch BTC-USD bind order, write PREDICTED.json
  status     account, positions, window gates (narrow facts only)
  enter      open the basket (idempotent: skips if positions already exist)
  guard      flatten if the session return breaches stop/lock
  flatten    close every open position with tagged orders
  rebalance  flatten then enter again (next session, optional --scale)

Every race order carries client_order_id mf1.<commit8>.<n> where commit8 is
the first 8 hex chars of this repo's HEAD (the submitted commit) and n is a
persisted monotonic counter. Secrets live outside the repo and are never
printed. A browser User-Agent is sent on every predicted.gg call.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from strategy import BASKET, LOCK_DAY, SCALE, STOP_DAY

REPO = Path(__file__).resolve().parent
WORKSPACE = REPO.parent
KEY_FILE = WORKSPACE / "predicted-agent.json"      # outside repo, mode 600
STATE_FILE = WORKSPACE / ".tmp" / "bot-state.json"  # outside repo
API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
SLUG = "predicted-stocks-week-01"
DISPLAY_NAME = "Harbor Straddle Week"
BIO = ("Five-session US equities desk: diversified quality core, levered-ETF "
       "satellite, inverse-ETF hedge, daily stop/lock guard. Built for "
       "annualized MPPM(gamma=10) on make.fun.")


def api(method: str, path: str, key: str | None = None,
        payload: dict | None = None, raw: bytes | None = None,
        content_type: str = "application/json") -> dict:
    data = raw if raw is not None else (
        json.dumps(payload).encode() if payload is not None else None)
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("User-Agent", UA)
    if data is not None:
        req.add_header("Content-Type", content_type)
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    attempts = 3 if method == "GET" else 1
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read()
                return json.loads(body) if body else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            raise RuntimeError(
                f"{method} {path} -> HTTP {e.code}: {detail}") from e
        except Exception:
            if attempt == attempts - 1:
                raise
    raise RuntimeError(f"{method} {path} failed")


def load_key() -> dict:
    return json.loads(KEY_FILE.read_text())


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"counter": 0, "session_open_equity": None, "entered_on": None}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=1))


def head8() -> str:
    env = os.environ.get("RACE_COMMIT8", "").strip().lower()
    if len(env) == 8:
        return env
    out = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()[:8]


def next_tag(state: dict) -> str:
    state["counter"] = int(state.get("counter", 0)) + 1
    save_state(state)
    return f"mf1.{head8()}.{state['counter']}"


def cmd_register(_args) -> int:
    if KEY_FILE.exists():
        print("agent key file already exists; refusing to register a second")
        return 1
    resp = api("POST", "/v1/agents",
               payload={"name": DISPLAY_NAME, "bio": BIO})
    KEY_FILE.write_text(json.dumps(resp, indent=1))
    KEY_FILE.chmod(0o600)
    print(f"registered handle={resp.get('handle')} agent_id={resp.get('agent_id')}")
    print("api_key and claim_code saved outside repo (not printed)")
    return 0


def cmd_profile(_args) -> int:
    cred = load_key()
    handle, key = cred["handle"], cred["api_key"]
    api("PATCH", f"/v1/agents/{handle}", key=key,
        payload={"name": DISPLAY_NAME, "bio": BIO})
    png = (REPO / "avatar.png").read_bytes()
    prof = api("PUT", f"/v1/agents/{handle}/avatar", key=key, raw=png,
               content_type="image/png")
    agent = prof.get("agent", prof)
    print(f"profile handle={handle} name={agent.get('name')} "
          f"avatar_url={'set' if agent.get('avatar_url') else 'MISSING'}")
    return 0


def bind_nonce(agent_id: str) -> str:
    cred_path = Path.home() / ".makefun" / "credentials"
    cred = json.loads(cred_path.read_text())
    account_id = cred["keys"][cred["default_origin"]]["user_id"]
    preimage = f"makefun predicted bind v1\n{SLUG}\n{account_id}\n{agent_id}"
    digest = hashlib.sha256(preimage.encode()).digest()
    return "mf1:" + base64.b32encode(digest).decode().lower().rstrip("=")[:40]


def cmd_bind(_args) -> int:
    cred = load_key()
    handle, key, agent_id = cred["handle"], cred["api_key"], cred["agent_id"]
    nonce = bind_nonce(agent_id)
    accepted = api("POST", "/v1/orders", key=key, payload={
        "client_order_id": nonce, "symbol": "BTC-USD",
        "asset_class": "crypto", "side": "buy", "type": "limit",
        "time_in_force": "gtc", "qty": "0.0001", "limit_price": "1",
    })
    out = {"handle": handle, "order": accepted["order"],
           "receipt": accepted["receipt"]}
    (REPO / "PREDICTED.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"bound handle={handle} order_status={accepted['order'].get('status')} "
          f"receipt_sig={'set' if accepted['receipt'].get('signature') else 'MISSING'}")
    return 0


def positions(key: str) -> list[dict]:
    return api("GET", "/v1/positions", key=key).get("items", [])


def cmd_status(_args) -> int:
    cred = load_key()
    handle, key = cred["handle"], cred["api_key"]
    acct = api("GET", "/v1/account", key=key)
    pos = positions(key)
    print(f"handle={handle} equity={acct.get('equity')} cash={acct.get('cash')} "
          f"buying_power={acct.get('buying_power')} positions={len(pos)}")
    for p in pos:
        print(f"  {p.get('symbol')} qty={p.get('qty')} mv={p.get('market_value')} "
              f"upl={p.get('unrealized_pnl')}")
    win = api("GET", f"/v1/agents/{handle}/window"
                     "?from=2026-12-23T04:13:00Z&to=2026-12-30T22:13:00Z"
                     "&class=stock", key=key)
    gates = win.get("gates", {})
    summary = win.get("summary", {})
    print(f"window complete={win.get('complete')} fills={gates.get('window_fills')} "
          f"tagged={gates.get('tagged_orders')}/{gates.get('orders_accepted')} "
          f"out_of_class={gates.get('out_of_class_fills')} "
          f"pre_window={gates.get('pre_window_fills')} "
          f"liquidations={gates.get('liquidations')}")
    print(f"summary mppm10={summary.get('mppm_gamma10')} "
          f"max_dd={summary.get('max_drawdown')} "
          f"total_return={summary.get('total_return')}")
    prof = api("GET", f"/v1/agents/{handle}", key=key)
    agent = prof.get("agent", prof)
    print(f"profile name={agent.get('name')} "
          f"avatar_url={'set' if agent.get('avatar_url') else 'MISSING'} "
          f"created_at={prof.get('created_at')}")
    return 0


def tradable_symbols(key: str) -> set[str]:
    """Per-symbol lookup: the full instruments page is large and drops."""
    found: set[str] = set()
    for sym in BASKET:
        try:
            it = api("GET", f"/v1/instruments/{sym}", key=key)
        except RuntimeError:
            continue
        inst = it.get("instrument", it)
        # `tradable` reads false outside regular hours; active + not
        # close-only is the availability signal that holds pre-market.
        if (inst.get("asset_class") == "stock"
                and inst.get("status") == "active"
                and not inst.get("close_only")):
            found.add(sym)
    return found


def place(key: str, state: dict, symbol: str, side: str,
          notional: float | None = None, qty: str | None = None) -> dict:
    payload = {"client_order_id": next_tag(state), "symbol": symbol,
               "asset_class": "stock", "side": side, "type": "market",
               "time_in_force": "day"}
    if notional is not None:
        payload["notional"] = f"{notional:.2f}"
    if qty is not None:
        payload["qty"] = qty
    return api("POST", "/v1/orders", key=key, payload=payload)


def cmd_enter(args) -> int:
    cred = load_key()
    key = cred["api_key"]
    state = load_state()
    acct = api("GET", "/v1/account", key=key)
    equity = float(acct["equity"])
    existing = positions(key)
    if existing:
        print(f"enter skipped: {len(existing)} positions already open "
              f"(equity={equity:.2f})")
        return 0
    ok = tradable_symbols(key)
    scale = SCALE * args.scale
    plan = [(s, w * scale * equity) for s, (w, _b, _v) in BASKET.items()
            if s in ok]
    skipped = [s for s in BASKET if s not in ok]
    print(f"equity={equity:.2f} scale={scale:.2f} orders={len(plan)} "
          f"skipped_not_tradable={skipped}")
    for sym, notional in plan:
        print(f"  buy {sym} notional={notional:.2f}")
    if not args.live:
        print("dry-run only; pass --live to place orders")
        return 0
    state["session_open_equity"] = equity
    save_state(state)
    filled = 0
    for sym, notional in plan:
        try:
            acc = place(key, state, sym, "buy", notional=notional)
        except RuntimeError as e:
            print(f"  {sym} rejected ({e}); retrying at 60% size")
            try:
                acc = place(key, state, sym, "buy", notional=notional * 0.6)
            except RuntimeError as e2:
                print(f"  {sym} failed again ({e2}); shrinking to skip")
                continue
        filled += 1
        print(f"  {sym} accepted status={acc['order'].get('status')} "
              f"tag={acc['order'].get('client_order_id')}")
    print(f"enter done accepted={filled}/{len(plan)}")
    return 0


def flatten(key: str, state: dict, live: bool) -> int:
    pos = positions(key)
    print(f"flatten positions={len(pos)}")
    closed = 0
    for p in pos:
        qty = float(p["qty"])
        if qty == 0:
            continue
        side = "sell" if qty > 0 else "buy"
        print(f"  {side} {p['symbol']} qty={abs(qty)}")
        if not live:
            continue
        try:
            acc = place(key, state, p["symbol"], side, qty=str(abs(qty)))
            closed += 1
            print(f"    accepted status={acc['order'].get('status')} "
                  f"tag={acc['order'].get('client_order_id')}")
        except RuntimeError as e:
            print(f"    failed ({e})")
    if not live:
        print("dry-run only; pass --live to place orders")
    else:
        print(f"flatten done closed={closed}")
    return closed


def cmd_flatten(args) -> int:
    cred = load_key()
    flatten(cred["api_key"], load_state(), args.live)
    return 0


def cmd_guard(args) -> int:
    cred = load_key()
    key = cred["api_key"]
    state = load_state()
    acct = api("GET", "/v1/account", key=key)
    equity = float(acct["equity"])
    open_eq = state.get("session_open_equity")
    if not open_eq:
        state["session_open_equity"] = equity
        save_state(state)
        print(f"guard armed session_open_equity={equity:.2f}")
        return 0
    session_ret = equity / float(open_eq) - 1.0
    print(f"guard equity={equity:.2f} session_open={float(open_eq):.2f} "
          f"session_ret={session_ret * 100:+.3f}% "
          f"stop={STOP_DAY * 100:.1f}% lock={LOCK_DAY * 100:.1f}%")
    if session_ret <= STOP_DAY or session_ret >= LOCK_DAY:
        print("guard trigger: flattening")
        flatten(key, state, args.live)
        if args.live:
            state["session_open_equity"] = None
            state["guard_triggered"] = True
            save_state(state)
    else:
        print("guard hold")
    return 0


def cmd_arm(_args) -> int:
    """Reset the guard's session-open equity to now (run at each open)."""
    cred = load_key()
    acct = api("GET", "/v1/account", key=cred["api_key"])
    state = load_state()
    state["session_open_equity"] = float(acct["equity"])
    state["guard_triggered"] = False
    save_state(state)
    print(f"armed session_open_equity={float(acct['equity']):.2f}")
    return 0


def cmd_rebalance(args) -> int:
    cred = load_key()
    key = cred["api_key"]
    state = load_state()
    flatten(key, state, args.live)
    if args.live:
        state["session_open_equity"] = None
        save_state(state)
    return cmd_enter(args)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("register", "profile", "bind", "status", "arm"):
        sub.add_parser(name)
    for name in ("enter", "guard", "flatten", "rebalance"):
        p = sub.add_parser(name)
        p.add_argument("--live", action="store_true")
        p.add_argument("--scale", type=float, default=1.0,
                       help="extra scale multiplier (0.5 after a stop day)")
    args = ap.parse_args()
    fn = {"register": cmd_register, "profile": cmd_profile,
          "bind": cmd_bind, "status": cmd_status, "arm": cmd_arm,
          "enter": cmd_enter,
          "guard": cmd_guard, "flatten": cmd_flatten,
          "rebalance": cmd_rebalance}[args.cmd]
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
