# KP-041 Step 1 Marks and Rules (Gemini)
Tags: [MEASURED file:lines] verified in allowed workspace files; [REMEMBERED] external venue schema/rate; [ESTIMATE] pre-registered design mark.
Case A = once-daily machine (daily bulk archives + REST catch-up). Case B = always-on machine (live streams + daily bulk reconcile).

## 1. Stored Data, Cadence, and Minimum Coverage
- Universe (both cases): BTCUSDT, ETHUSDT, plus Binance USD-M monthly top30 panel [MEASURED CONSTITUTION.md:508] and active USD-M perps >= 30d listed.
- klines_1m & klines_1h (Case A/B bulk+REST): [open_ts_ms, open, high, low, close, vol, close_ts_ms, q_vol, count, taker_buy_vol, taker_buy_qvol] [REMEMBERED]; 1440/24 bars/UTC day. Kind counts if BTC, ETH, and >= 10 seasoned alts [MEASURED gen011/PLAN.md:256] have >= 95% valid bars on >= 90% of project days [ESTIMATE].
- fundingRate (Case A/B): [calc_ts_ms, interval_h, last_funding_rate] [REMEMBERED], 8h (00/08/16 UTC; native interval if alt differs). Counts if 100% of scheduled stamps exist on intact days for BTC, ETH, and traded alts [ESTIMATE].
- markPriceKlines_1h & indexPriceKlines_1h (Case A/B): [open_ts_ms, open, high, low, close] [REMEMBERED], 1h (24/day). Counts if >= 23/24 bars/day on >= 90% of days for BTC, ETH, >= 10 alts [ESTIMATE].
- metrics (Case A/B) [MEASURED tools/record_metrics.py:6-19]: [create_time, symbol, sum_oi, sum_oi_val, count_top_ls, sum_top_ls, count_ls, sum_taker_ls_vol] [REMEMBERED], 5m (288/day). Counts if >= 274/288 (95%) rows/day on BTC, ETH, >= 10 top30 alts on >= 90% of days [ESTIMATE].
- bookDepth & aggTrades (Case A optional bulk + REST backfill via klines/funding/openInterestHist/LS endpoints within retention): bookDepth [ts, pct, depth, notional] [REMEMBERED]; aggTrades [id, px, qty, first_id, last_id, ts, is_buyer_maker] [REMEMBERED]. Secondary kind counts only if >= 90% days pass >= 95% completeness; failure excludes that kind (and rules needing it) without voiding primary base kinds [ESTIMATE].
- bookTicker & depth5@100ms (Case B live WS): [recv_ts_ns, exch_ts_ms, update_id, symbol, bid_px/qty_1..5, ask_px/qty_1..5] [REMEMBERED/ESTIMATE], tick/100ms. Counts if >= 95% (1368/1440) 1m buckets/day have >= 1 fresh tick (gap <= 60s) on BTC, ETH, >= 10 alts on >= 90% of days [ESTIMATE].
- forceOrder (Case B live WS): [recv_ts_ns, exch_ts_ms, symbol, side, ord_type, tif, orig_qty, px, avg_px, status, filled_qty, trade_ts] [REMEMBERED], event + 60s heartbeat log. Counts if socket uptime >= 95% min/day on >= 90% of days with zero silent stalls [ESTIMATE].

## 2. Immutability, Stamping, and Hash Chain
- Write-once raw storage [MEASURED tools/record_metrics.py:100-127]: create each raw (kind, day, symbol) file with O_EXCL; never overwrite first_seen.
- Upstream rewrite quarantine [MEASURED pattern tools/record_metrics.py:100-127 + ESTIMATE]: verify upstream .CHECKSUM where issued; if a later pull differs by sha256, store copy as <name>.rev-<sha256[:12]> and append event="revised" with old/new sha256, keeping original intact.
- Stamp record (ledger/kp041_ingest_chain.jsonl) [ESTIMATE extending tools/record_metrics.py:100-127]: {seq, written_at_utc, event, kind, day, symbol, rel_path, bytes, sha256, checksum_ok, source_mode, prev_hash, row_hash}.
- Chain & off-box anchor [ESTIMATE]: prev_hash = prior row_hash ("GENESIS" at seq=0); row_hash = sha256(canonical JSON without row_hash). Case B rotates live shards hourly at :00:05 UTC and fsyncs. Update HEAD.json {last_seq, last_row_hash, ts_utc} daily and mirror/push off-box.

## 3. Intact-Day Rule, Gaps, and Early Termination
- Core intact day d (UTC 00:00..23:59, both cases) [ESTIMATE]: klines_1m/1h >= 95% valid bars, funding 100% stamps, mark/index >= 23/24h, metrics >= 95% (274/288) on BTC, ETH, and >= 10 seasoned top30 alts; finite OHLC > 0 (low <= min(open,close) <= max(open,close) <= high); valid chain stamp.
- Case A sync SLA [ESTIMATE]: bulk+REST sync for day d completes within <= 7 UTC days of d close (absorbs short laptop downtime; zero fills without valid checksum/sha256).
- Case B live intactness [ESTIMATE]: Case A core holds AND BOTH bookTicker/depth5 and forceOrder clear >= 95% (1368/1440) 1m uptime with monotonic clock (skew <= 2s). Live drop marks intact_live=False without failing intact_bulk if Case A passes.
- What a gap does [ESTIMATE + MEASURED gen012/PLAN.md:425-426]: missing [symbol, bar] gets known=False and is never forward-filled. In-play cross-section masks missing alts; if BTC, ETH, or < 10 alts known (or either leg in Arena E), target weight = 0 (cash). Rolling window W needs >= 95% known bars; continuous gap > 2h resets open timers, and > 4h forces flat at first known open.
- Share floor & count schedule [ESTIMATE]: intact share must stay >= 90.0%. Evaluated (a) daily on rolling 90d windows [d-89..d] from Day 60 onward (Days 1..59 stop only on > 14 consecutive non-intact days), and (b) cumulatively at Day 180 (>= 162), Day 365 (>= 329), and Day 730 (>= 657). Project ends if active pipeline(s) drop below 90.0%.

## 4. Split, Boundary Gap, Access Rights, and Open Log
- Day 1 [ESTIMATE]: first complete UTC calendar day (00:00..23:59 UTC) after KP-041 Step 2 collector freeze.
- Year 1 (DEV2) [ESTIMATE]: UTC Days 1..365. Readable ZERO times before Day 365 closes with intact_days >= 329 (>= 90.0%).
- Gap between DEV2 and VAL2 [ESTIMATE]: 72h (3 UTC days: Days 366..368) embargo gap. Zero DEV2/VAL2 returns evaluated in Days 366..368; all DEV2 evaluation holding timers reset flat at Day 365 23:59 UTC (continuous Item 8 paper rules do not reset); VAL2 lookbacks read prior 720h causally while zero VAL2 trade spans into DEV2.
- Year 2 (VAL2) + forward [ESTIMATE]: VAL2 = Days 369..733 (365d), plus +60d forward = Days 734..793. Kept shut until DEV2 screen closes and 1 formal counted trial is queued.
- Who opens what & access log [ESTIMATE]: collector writes raw + non-return health counts + daily fixed paper ledger (Item 8) only. Analysts read DEV2 once after Day 365 completes AND <= 6 Year-1 specs are hash-locked. Locked kernel v2 alone reads VAL2+60d for counted trial(s). Every read appends {seq, ts_utc, actor, role, split, path, purpose, spec_sha256, prev_hash, row_hash} to ledger/kp041_access_log.jsonl BEFORE reading; any unlogged or early VAL2 open voids KP-041.

## 5. First-Year (DEV2) Screen Rules, Floor, and Costs
- Budget & lock [ESTIMATE]: at most 6 candidate rules total (<= 3 per assistant), drafted blind and hash-locked BEFORE Day 365 completes. Zero monthly search rounds.
- Form [ESTIMATE + MEASURED gen012/PLAN.md:447-459]: <= 3 numeric parameters; stored-input formula only; thresholds in trailing local scale (RMS/quantile); explicit null control C-*; declared arena (E or T/top30).
- Formula floor [ESTIMATE]: annualized daily net taker Sharpe [MEASURED CONSTITUTION.md:169-170] >= 1.5 * sqrt(912 / D_dev2) (2.371 at D_dev2=365; 2.497 at D_dev2=329), PLUS PSR(0) >= 0.90 [MEASURED CONSTITUTION.md:171,234].
- Sub-parts > 0 & structural checks [ESTIMATE + MEASURED gen012/PLAN.md:452-459]: first ceil(D_dev2/2) intact days AND second floor(D_dev2/2) intact days both > 0; 0.8x and 1.2x parameter corners both > 0; >= 20 direction flips & 0 liquidations; |mean net weight| <= 0.2; margin >= 1.000 over C-* (gross & net); 720h-late copy [MEASURED gen012/PLAN.md:452] < 0.5x rule Sharpe.
- Cost levels [MEASURED CONSTITUTION.md:152-153,160,508]: Arena E (BTC/ETH) 7.5 bps/side base (15.0 bps 2x stress); Arena T/top30 12.5 bps/side base (25.0 bps 2x stress). Must clear floor at base costs AND > 0 at 2x cost stress and funding stress (paid x1.5, received x0.5). Report Item 7 resting-order Sharpe side-by-side without lowering taker pass bar [ESTIMATE].

## 6. Second-Year + 60-Day Counted Trial
- CONSTITUTION.md references (no kernel source read): Section 5 Statistics [MEASURED CONSTITUTION.md:167-176] (daily net 365d Sharpe, PSR, DSR = PSR(SR0), N = rho + (1-rho)*M), Section 7 Gates [MEASURED CONSTITUTION.md:227-243] (Tier 1: G1-G8 and G10), Section 11 LIVE [MEASURED CONSTITUTION.md:403-411].
- The mark [MEASURED CONSTITUTION.md:229,234-237,406-410]: over VAL2 (Days 369..733) + >= 60 intact forward days (Days 734..793; n ~ 425d), pass ALL Tier-1 gates (G1 VAL2 PSR(0) >= 0.90, G2 funding stress > 0, G4 2x cost > 0, G5-G8, G10) AND achieve DSR >= 0.95 on VAL2+60d at current M (plus forward >= 5th pct block-bootstrap of own VAL2 and one-time VAULT check).
- M count [MEASURED CONSTITUTION.md:173-174 + STATE.md:1666 summary]: M starts at 6; every counted VAL2 submission increments M permanently (+1 -> M=7, including incomplete/liquidated/faulted trials).
- Fail outcome [ESTIMATE]: M remains permanently incremented; failed rule cannot be retried or tweaked; if 0 unspent DEV2 survivors remain, close KP-041 permanently without re-mining DEV2.

## 7. Resting-Order Bound
- Trigger [MEASURED CONSTITUTION.md:151-152]: triggered at hourly open t+1 only when ANY |target_w - drifted_w| > 0.01 (each traded asset leg places its own resting order).
- Order price P_lim [ESTIMATE]: Case A = open_1m[t+1, m=0]; Case B = best_bid (buy) or best_ask (sell) snapshot at t+1 00:00:00 UTC (post-only passive).
- Order life [ESTIMATE]: exactly 60 minutes (minute 0..58 passive watch; minute 59 expiry cross before next hourly rebalance).
- Fill rule (strictly conservative, all-or-nothing per leg, no touch fills) [ESTIMATE]: Case A fills at P_lim iff exists m in [1..58] (m=0 excluded) with low_1m[m] < P_lim (buy) or high_1m[m] > P_lim (sell). Case B fills at P_lim iff aggTrades volume at strictly better px (< P_lim buy / > P_lim sell) OR aggTrades volume at P_lim >= 2.0 * queue_ahead_at_submit + order_qty.
- Unfilled remainder [ESTIMATE]: at minute 59 close (Case A) or t+1h59m best_ask/best_bid (Case B), cancel resting order and cross 100% via taker order before t+2 mark/funding step.
- Fees per side: passive filled path = 2.0 bps maker + 0 slippage [REMEMBERED Binance VIP-0 maker / ESTIMATE, zero rebates] (4.0 bps at 2x stress); unfilled cross path = 7.5 bps (BTC/ETH) or 12.5 bps (top30) taker+slippage [MEASURED CONSTITUTION.md:152-153,508] (15.0 / 25.0 bps at 2x stress).

## 8. Three Paper-Carried Rules: Daily Log, Forward Marks, and Kill Rule
- Registered rules (exact frozen definitions, zero edits):
  1) gen011 H2 kp039_h2_t_shock_residual_rev [MEASURED gen011/PLAN.md:253-264]: Arena T (12.5 bps), |x(t)| >= 4.0*s(t), W=720h, >= 10 alts, q=floor(k/5) bottom/top beta-residuals +/-0.5/q, H=24h.
  2) gen012 H2 kp040_h2_t_style_momentum [MEASURED gen012/PLAN.md:303-313]: Arena T (12.5 bps), F(t)=72h sum of BTC-hedged alt-basket residual, |F(t)| >= 2.0*sF(t), W=720h, +side*a/n alts vs -side*a*beta_f BTC (a=1/(1+|beta_f|)), H=72h.
  3) gen012 G3 kp040_g3_e_ethbtc_quantile_breakout [MEASURED gen012/PLAN.md:423-428]: Arena E (7.5 bps), rel(t)=log(close_ETH/close_BTC), W=240h q=0.05 quantiles on t-W+1..t, dir=+/-1 breakout timer H=72h, +/-0.5*dir ETH/BTC.
- Daily log (00:15 UTC, append-only ledger/kp041_paper_daily.jsonl) [ESTIMATE]: {day, rule_id, intact_day, signals_fired, trades_count, gross_turnover, taker_cost_bps, maker_fill_pct, funding_pnl, ret_taker, ret_2x_cost, ret_resting, eq_taker, sharpe_taker, max_dd_taker} + BTC & alt-basket yardsticks.
- Forward marks [ESTIMATE]: accept proposal marks: annualized net taker Sharpe >= 2.5 from Day 365 OR >= 1.7 from Day 730, PLUS PSR(0) >= 0.90 and 2x cost Sharpe > 0 [MEASURED CONSTITUTION.md:234,237]. Reason: separate from Year-1 rule budget; 2.5 at 1y avoids burning M on 1y variance while 1.7 at 2y equals ~2.40 t-stat across 730d.
- Kill rule [ESTIMATE]: retire a rule individually to cash if (a) cumulative taker Sharpe < 0.0 at Day 180 with >= 20 trades, OR (b) forward max drawdown > 20.0%. Collection continues with yardsticks even if all 3 rules stop.

## 9. Early-Stop List (Ends KP-041 Before Day 730 / VAL2 Completion)
1. Stage A legal/terms block: venue terms disallow collection, archive storage, or systematic research [ESTIMATE].
2. Owner declines live-trading/KYC terms or says "stop" [ESTIMATE].
3. Intact-day share < 90.0% on any 90d rolling window from Day 60, at Days 180/365/730, or > 14 consecutive gap days in Days 1..60 (across active Case A/B collector) [ESTIMATE].
4. Hash-chain integrity failure, unauthorized/unlogged VAL2 access, or collector dead > 14d [ESTIMATE].
5. Zero of the <= 6 Year-1 rules clear Section 5 AND zero carried rules clear Section 8 Day 365/730 marks [ESTIMATE].
6. Counted VAL2+60d trial(s) fail Section 6 leaving zero unspent DEV2 candidates [ESTIMATE].

## 10. Operational Prohibitions While Collection Runs
- Never inspect DEV2 returns before Day 365 completes (>= 329 intact days), or open VAL2 before formal counted trial lock [ESTIMATE].
- Never tune parameters, swap thresholds/universe, run monthly rule rounds, or edit hashed Year-1 rule specs [ESTIMATE].
- Never overwrite raw files or first_seen log rows [MEASURED tools/record_metrics.py:100-127], forward-fill gaps, or bypass intact-day accounting [ESTIMATE].
- Never modify evaluation kernel (costs/funding/gates), provision write/trade API keys, or send live orders during collection [ESTIMATE].
END OF TURN