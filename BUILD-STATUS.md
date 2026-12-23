# BUILD-STATUS — predicted-stocks-week-01

Author session: 4b19db28-10e5-4769-a85b-dd9af8085ec1 (subagent build,
2026-12-23 ~11:39-11:55 WIB). Requester/main session:
a001c2a9-0bf4-4b6c-b613-10dad5ea8d8b; bundle parent per watch body:
e11e88c9. NOTE: ~/agents/ was empty at build time — transcript file not on
disk; reconstruct from DB before bundle (skill procedure), verify author
session matches this id.

## Riset (2026-12-23 ~11:40 WIB, kit + API detail/quota/leaderboard)
- Pot $100, top 25 (#1 $40, #2 $15, #3 $10, #4-10 $2, #11-25 $1.40),
  fee $0 (quota can_submit=true, entries_made=0), published/opens
  2026-12-23T04:13Z, deadline 2026-12-30T22:13Z (31 Des 05:13 WIB).
  Last submission before deadline is final; submit AFTER trading fills
  are verified (rules do not require submitting before trading).
- Five NYSE sessions: Wed 23, Thu 24 (early close 13:00 ET), Mon 28,
  Tue 29, Wed 30 Dec ET. (26 Dec is Saturday — no session.)
- Contract (kit competition.yaml verified this edition): fresh agent
  created_at >= genesis_after 2026-12-23T02:00:00Z, pre_window_fills=0;
  bind-by-receipt PREDICTED.json {handle, order, receipt}, resting
  BTC-USD limit qty 0.0001 @ $1 gtc, client_order_id mf1:<40-char base32
  nonce from slug+makefun user_id+agent_id>; custom display name +
  avatar (avatar_url checked at intake); window_fills >= 10;
  tagged mf1.<commit8>.<n> >= 80% of accepted (bind order counts, so
  >= 4 tagged alongside it; we place 16); out_of_class_fills=0.
- Score: annualized MPPM(gamma=10) over 5 daily splits (252/yr),
  paid places require MPPM > 0 (beat cash par), tie-break lower
  max_drawdown, then earlier receipt. Liquidation/ruin = -100.
- Board at research: 18 submissions, metrics withheld, titles dominated
  by "steady/harbor quality momentum" low-variance baskets (rank 1
  zesty-gecko-81-9360 "Nusantara Steady Alpha — cash-ballasted week
  basket", #8 "Harborline Quality Momentum", #18 baba-you "Calmwater
  Quality Momentum 15%-cap 8-name"). No fills yet anywhere (first
  session not open); pay line = par (MPPM > 0) until splits print.
- Prior edition lesson: winner mfnakmal "Levered ETF Straddle Roster"
  ($40), #2 bitcoin-proxy long, #3 equities desk; our 135% gross
  12-name basket, 1 session, no prize. Levered-ETF convexity won;
  unhedged high gross did not.

## Build
- Repo from makefun init (anchor 9903729 before any other commit),
  fresh code written via write/edit tools: strategy.py (basket + MPPM +
  Monte Carlo), bot.py (register/profile/bind/status/arm/enter/guard/
  flatten/rebalance, dry-run default, shrink-on-reject, browser UA),
  main.py (harness copy, never exits non-zero), avatar.py -> avatar.png
  (512x512, 5007 bytes), README 3 canonical badges, prompt.txt verbatim
  standing instruction, .makefun/owner.json agent wallet.
- Strategy "Harbor Straddle Week": 16 names — SPY/QQQ core, 10 quality
  mega-caps, SSO+TQQQ levered satellite, SH+PSQ inverse hedge at half
  size; scale 1.10 => gross ~114%, net beta ~1.30, max name 17.6%.
  Guard: flatten at session -1.6% (stop) or +2.2% (lock); re-enter next
  session, half gross after a stop day. Hold overnight otherwise
  (daily rebalance slippage would eat the drift).
- Agent: handle harbor-straddle-week, created 2026-12-23T04:46:33Z
  (>= genesis cutoff), equity $100,000, buying power $200,000,
  display name + avatar_url set (verified via API), bind order accepted
  with signed receipt, PREDICTED.json 1236 bytes, main.py copy verified
  byte-identical. All 16 basket symbols active/not close-only on
  predicted.gg (dry-run enter: 16 orders, none skipped). API key +
  claim code stored outside repo (../predicted-agent.json, mode 600);
  keypair outside repo; nothing secret committed.
- Commit order: code -> register/profile -> bind -> this file +
  PREDICTED.json = HEAD -> trading tagged mf1.<HEAD8>.<n> -> submit
  HEAD with no further commits. Trading state lives outside the repo
  (../.tmp/bot-state.json) so HEAD never moves after tagging starts.

## UJI (gerbang keras, sebelum bundle/check/submit)
Method: deterministic Monte Carlo (seed 20261223, 40,000 paths, 5
splits; market drift +7bp/day holiday-week lean, vol 0.85%/day; beta +
idiosyncratic per name; levered/inverse decay 1bp/day; guard stop/lock
with slippage and half-gross re-entry after stop). Comparators: cash
(par), SPY 100% hold, live board above (18 subs, 0 fills, MPPM 0 —
par is the live pay line), and design variants. `python3 strategy.py`:
- cash (par)        : MPPM -0.030, P(beat par) 0.000 — fails fills gate.
- SPY hold 100%     : median MPPM +0.072, mean +0.068, P(par) 0.530,
  median total +0.33%, p05 -2.76%, p95 +3.46%.
- CHOSEN scale 1.10 hedge+guard: median MPPM +0.067, mean +0.115,
  P(par) 0.523, median total +0.40%, p05 -3.17%, p95 +4.51%.
- scale 1.00 no hedge: median +0.072, mean +0.103, P(par) 0.525,
  p05 -3.09%. scale 1.00 no guard: median +0.042, mean +0.052,
  P(par) 0.515, p05 -3.38%. Old style 1.35 no hedge/guard: median
  +0.027, mean +0.018, P(par) 0.507, p05 -4.77% — worst on every axis.
Verdict per criterion:
1. Validity gate (bind/avatar/fills/tagged/purity/genesis): PASS by
   construction and verified live pre-trading — fresh agent, avatar
   set, bind receipt signed; 16 tagged stock orders planned =>
   fills >= 10 and tagged 16/17 = 94% >= 80%, out-of-class 0.
2. MPPM gamma=10 vs par + board: median +0.067 > 0, mean +0.115 beats
   SPY hold (+0.068) and every variant except unhedged; P(beat par)
   0.523. Board has no fills/MPPM yet, so par is the line to beat.
   PASS.
3. Drawdown tie-break: p05 total -3.17% vs SPY -2.76%; guard caps a
   single split at ~-1.65% realized, which is what gamma=10 actually
   punishes. Accepted — tie-break only binds on exact MPPM ties.
4. Tail risk: hedge + guard cut the left tail vs old style
   (p05 -3.17% vs -4.77%) while keeping p95 upside +4.51% for the
   top-25 tournament. PASS.
Changes from Uji: hedge halved (SH 6%->3%, PSQ 4%->2%; full hedge cost
more median MPPM than its tail value), scale raised 1.00 -> 1.10
(mean MPPM +0.098 -> +0.115), stop/lock kept at -1.6%/+2.2% (tighter
-1.2% stop looked better in-model but is whipsaw-optimistic intraday).
Final verdict: LAYAK TRADING; submit after fills verified live.

## Trading plan (exact commands for watch runs)
Repo: ~/workspace/makefun-predicted-stocks-week-01/repo
NYSE regular session = 21:30-04:00 WIB (24 Dec: 21:30-01:00 WIB).
- Session 1, Wed 23 Dec ~21:45 WIB (after opening range):
  `cd ~/workspace/makefun-predicted-stocks-week-01/repo && python3 bot.py enter --live`
  then `python3 bot.py status` (verify 16 positions, fills, tagged).
- Every watch run during a session (~30 min cadence):
  `python3 bot.py guard --live` (flattens only on stop/lock breach).
- Each following session open (24, 28, 29, 30 Dec ~21:35 WIB):
  if flat after a guard trigger: `python3 bot.py enter --live`
  (add `--scale 0.5` if the trigger was a stop); if still holding:
  `python3 bot.py arm` to reset the guard's session-open equity.
- Final session Wed 30 Dec: flatten before close, by 03:30 WIB 31 Dec:
  `python3 bot.py flatten --live`, then `python3 bot.py status`
  (verify window_fills >= 10, tagged >= 80%, out_of_class = 0).
- Submit (after fills verified, before 31 Dec 05:13 WIB deadline):
  bundle this session's transcript (reconstruct from DB if ~/agents
  still empty), check, submit HEAD unchanged, title <= 200 chars:
  "Harbor Straddle Week — concentrated TQQQ/SSO levered core + QQQ/NVDA,
  ~138% gross beta 2.36, -2.5%/+4.0% guard, MPPM gamma=10". Verify server
  status + record submission id/claim code in ledger + daily memory.

## Status eksekusi
- [x] init anchor, fresh code, UJI, avatar
- [x] register fresh agent + display name + avatar (verified live)
- [x] bind-by-receipt PREDICTED.json (receipt signed)
- [ ] commit PREDICTED.json + BUILD-STATUS (= HEAD), push GitHub + About
- [ ] trading sessions 23/24/28/29/30 Dec per plan above
- [ ] bundle/check/submit + verify server status

## UJI REVISI 2026-12-23 21:36 WIB (sebelum sesi 1, belum ada fills)
Trigger: final predicted-crypto-race-01 malam ini (#148, MPPM 0.938,
tanpa hadiah) adalah pola ketiga hari ini — basket diversifikasi kalah
jauh dari garis bayar; pemenang = konsentrasi levered/tren + re-entry.
Basket awal (gross 114%, beta 1.30, stop -1.6%/lock +2.2%) diganti
sebelum trading pertama (HEAD baru, tag mf1 mengikuti HEAD baru):
TQQQ 28% / SSO 22% / QQQ 18% / NVDA 12% / SPY 10% / AVGO 6% / META 5% /
fillers kecil / SH+PSQ 2%+2%, scale 1.10 => gross ~138%, beta ~2.36,
stop -2.5%, lock +4.0% + re-entry sesi yang sama bila >2 jam tersisa.
Monte Carlo model sama (60k paths, close-return): basket awal
P(MPPM>1)=0.225, P(>2)=0.058, P(>3)=0.008, median +0.072; basket baru
s1.10 stop-2.0/lock4.0: P(>1)=0.340, P(>2)=0.187, P(>3)=0.089.
Intraday-path model (13 langkah/sesi, guard 30-menitan, 30k paths,
lebih realistis — stop ketat terlihat lebih buruk): awal P(>2)=0.067
median +0.021; baru stop-2.5/lock4.0 P(>2)=0.177 median -0.132
p05 -6.23% p95 +8.43%. Vonis: turnamen top-25 dari 763+ subs membayar
ekor kanan, bukan median — terima median lebih buruk demi P(zona bayar)
~3x lipat. Gerbang validitas tidak berubah: 16 order tagged, fills>=10,
out_of_class=0, bind/avatar sudah terverifikasi.
Guard plan update: setelah lock flatten, run watch berikutnya re-enter
full bila >2 jam ke close; setelah stop, flat sisa sesi, sesi berikut
half gross (--scale 0.5). Title submit mengikuti README baru.
