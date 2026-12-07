# Divergence trade and test plan (Aykut, 28 Nov 2026)

Status: **logic only, not coded yet.** Data first (perp 5m with aggressor side: BTC Bybit BTCUSD, gold OKX XAU-USDT-SWAP,
TSLA Binance TSLAUSDT; frames 5m 15m 30m 45m 1h 2h 4h 6h 8h 12h 1d 1w 1M with RSI 14 and CVD on each, `signals/data/perp_frames.py`).

## 1. Divergence (against the previous candle only)
- **Negative (N.U, short):** the candle makes a higher high than the previous candle, but its RSI (or CVD) is lower than the
  previous candle's. Example 15m: 15:00 BTC 90k RSI 80, 15:15 BTC 91k RSI 75 -> N.U on the 15:15 candle.
- **Positive (P.U, long):** lower low than the previous candle, RSI (or CVD) higher.
- The divergent candle **is the top** (bottom). Not "the last 60 bars", not the indicator's pivot label (that one needs 5 later bars).
- CVD: lower than the previous candle's CVD = the candle's own delta is negative (aggressive selling while price made the new high).
- **Up to 2 candles back (Aykut, 28 Nov):** against the candle two back as well, when the indicator turned there: the candle's high
  is above both previous highs, its indicator is not below the previous candle's but is below the one two back. This one counts
  only when the lower frame confirms it inside the candle (15m -> 5m; 30m -> 15m and 5m): the small candle of the high against the
  indicator's peak within the two candles before -> price higher, indicator lower. P.U the mirror. Example: BTC 4h top 23 Nov 2026,
  15m 16:45 RSI 84.81, 17:00 76.54, 17:15 80.73 with the high 64,499.9; 5m 17:25 RSI 75.74 against 16:55 86.18
  (`signals/divergence/two_back.py`).
- RSI and CVD values are known at the candle's close; nothing after the close is read.

## 1b. Backtest 1 rules (Aykut, 28 Nov 2026; final before the run)
- Frames for RSI and CVD: **5m, 15m, 30m, 1h, 4h, 6h, 8h, 12h, 1d, 1w** (45m, 2h, 3d out). Tops / bottoms from 1h up.
- Tops / bottoms: percent zigzag on the wicks (1h 3, 4h 5, 6h 6, 8h 7, 12h 8, 1d 10, 1w 20 %), confirmed only by a later candle.
- Divergence on a candle, at most 2 candles back:
  rule 1 against the previous candle; rule 2 against the candle two back when the indicator made its peak (trough) there
  (ind[c-2] >= ind[c-3] and > ind[c-1]; price beyond both candles; ind[c] >= ind[c-1] and < ind[c-2]). On 5m rule 2 counts on
  that alone; on the other frames it is confirmed inside the candle on the next frame down of the list.
- Where: in the re-short / re-long zone (LTF 0.5, HTF 0.34 ... 0.886) and at the ends of the leg (fib 0 / 1) through an SFP:
  one close outside the level, the next candle closes back inside -> SFP (the top / bottom can be in either of the two candles);
  two closes outside -> SFP cancelled, no divergence is looked for (the trend may have turned).
- From the frame down: the divergence is looked for on the frame of the top / bottom first; whether found or not, every frame
  below it in the list is checked down to 5m (found on 30m -> still 15m and 5m, noted as extra confirmation).

## 2. Trade
- **Entry:** the open of the candle after the divergent one (= the divergent candle's close).
- **Stop:** above the divergent candle's high with an SFP room, so an SFP of that top does not stop the trade. The room is
  **not set by hand: the backtest measures it** (Aykut, 28 Nov): after the close, how far above the top does price go (the SFP)
  before it falls? It depends on how far the top is from the close (TSLA example: top 101, close 100 -> stop about 102).
- **Open for 100 candles** of the frame unless stopped; when in profit the stop moves to the entry (break-even).
- **Re-entry:** if the stop candle is itself a new divergent top (the SFP did not hold but the divergence is there again), the
  engine opens the trade again on that candle, with a new stop above the new top and a new 100-candle window.
- **Profit:** not "where did it take profit" but **how far price went from the entry** (short: the lowest low after the entry,
  within the 100 candles and before the stop) in %. Targets come later from these averages, per score class
  (SCALP, SCALP_SWING, SWING as in `signals/live/plan.py`).

## 3. Re-short / re-long condition (added as a condition in the tests)
- Measured on the frame's own fib: the last leg of that frame from the top (1) to the low (0) after it (re-short), or from the
  bottom to the high (re-long). Examples from Aykut's charts (Bybit BTCUSDT.P, 28 Nov 2026):
  1D top 87,383.6 -> low 55,100: 0.34 = 66,076.4, 0.382 = 67,432.3, 0.5 = 71,241.8, 0.618 = 75,051.3, 0.66 = 76,407.2,
  0.709 = 77,989.1, 0.786 = 80,474.9, 0.886 = 83,703.3. The indicator's re-short box spans the golden pocket to 0.886.
  1W: the cycle fib, cycle bottom to top (re-long box over the golden pocket, buy zone and OB zone).
- Minimum retracement into the divergent top: **LTF 0.5, HTF 0.34** (a top above 1 is a new high, not a re-short).
- LTF = 5m … 2h, HTF = 4h … 1w.

## 3b. 1M
Kept as a frame, but on 1M only key levels count (1M, 3M, 6M, 1Y support and resistance): divergence confirmations are rare there.

## 4. Test order (each on the 3 pairs and the 13 frames)
1. CVD divergence alone
2. RSI divergence alone
3. RSI and CVD divergence on the same candle
4. RSI with the Fibonacci condition, CVD with the Fibonacci condition (separately)
5. RSI and CVD together with the Fibonacci condition

## 5. Second study: from the tops back to the rules
BTC tops and bottoms on 1h, 4h, 6h, 12h, 1d, 1w, 1M: which of our rules (the rule catalogue, `rules/all-rules.html`) were present
at each one, on LTF and HTF. The reverse direction of section 4: start from the turning points, count the rules.
- The turning points are the visible swings (Aykut marked the 1W and 4h ones on the chart). Starting minimum move between two of
  them: **1w 20 %, 1d 10 %, 4h 5 %, 1h 3 %** (rough; first measure the real average swing size per frame on 1h … 1w, then set them).

## What the first backtest measures (per signal; nothing chosen by hand)
1. SFP after the close: the highest price above the top (short) before price falls, in % of price and in multiples of the
   top-to-close distance -> the stop room.
2. The largest move from the entry within 100 candles (and before each candidate stop) -> the targets per score class.
3. Re-entries: how often the stop candle is a new divergent top.

## Break-even (Aykut, 28 Nov)
Set from the measured moves, not before. The logic: the leverage follows the stop (e.g. a 3-4 % stop -> about 25-33x); when the
position is +100 % on the margin, enough profit is taken to get the principal back and the stop moves to the entry. Whether +80 %
is better (locks the principal more often) is decided from the measurement.

## Re-short zone (Aykut, 28 Nov)
The classic zone is 0.618-0.886; the upper edge stays **0.886**. The lower edge is wider so that the reaction rally of a possible
Elliott wave is caught: **LTF 0.5, HTF 0.34**.
