r"""The live paper ledger as one page (Turkish), written after every pass of signals/live/run_v1.py: the account (start 1,000 USD, the
balance with the open trades, the total result in USD and %), the IQ and the most one trade may risk at it (1R ceiling), every trade with
its Turkish entry time, entry, stop (first and now), targets, margin, position, leverage, 1R in USD and its result, and the trades that
were missed while the engine was off (never paid from the account).

Written to signals/reports/canli-defter.html; LEDGER_COPY_DIR (an environment variable) adds a copy there. It refreshes itself every minute.

  .\venv\Scripts\python.exe -m signals.live.ledger_page          write it once from portfolio_db
"""

from __future__ import annotations

import html
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from db.models import MarketScan, VirtualMissedTrade, VirtualTrade
from services import market
from services.trade_story import num, signed, zone
from signals.live import plan as planning

OUT = Path(__file__).resolve().parents[1] / "reports" / "canli-defter.html"
ASSET = "BTCUSDT"
STOPS = ("STOP", "ENTRY_STOP", "PROFIT_STOP")
ENDS = {"TIME_LIMIT": "süre sınırı (300 mum)", "LIFE_END": "kurulumun ömrü bitti", "WEEK_END": "hafta bitti", "FILL_CANDLE_STOP": "dolum mumunda stop"}
EXIT = {"STOP": "STOP oldu", "ENTRY_STOP": "girişte stop (başabaş)", "PROFIT_STOP": "kârda stop", "TIME_LIMIT": "süre doldu, kapandı",
        "LIFE_END": "ömrü bitti, kapandı", "WEEK_END": "hafta bitti, kapandı"}
# the setups' internal names (v1, H, HL, M1, M2) stay in the code; the page shows only the signal candle's timeframe
FRAME_TEXT = {"15m": "15 dk", "30m": "30 dk", "1h": "1 saat", "4h": "4 saat", "1d": "1 gün"}


def esc(v) -> str:
    return html.escape(str(v))


def usd(v: float | None, sign: bool = False) -> str:
    if v is None:
        return "—"
    return f"{signed(v) if sign else num(v)} $"


def pct(v: float | None, sign: bool = True, digits: int = 2) -> str:
    return "—" if v is None else ("%" + (signed(v, digits) if sign else num(v, digits)))


def price(v: float | None) -> str:
    return "—" if v is None else num(v, 1)


def tone(v: float | None) -> str:
    return "" if v is None or abs(v) < 0.005 else ("pos" if v > 0 else "neg")


def frame_name(plan: dict) -> str:
    """The signal candle's timeframe instead of the setup's internal name."""
    frame = plan.get("trigger_frame") or "?"
    return FRAME_TEXT.get(frame, frame)


def risk_range(iq: int, balance: float) -> tuple[float, float, float]:
    """Over all setups at this IQ (services.market.setups_out): the lowest and highest normal risk % and the most any trade can risk %
    with the doublings. One row on the page, so no setup is named."""
    rows = market.setups_out(iq, balance)
    if not rows:
        return 0.0, 0.0, 0.0
    normal = [r["riskPercent"] for r in rows]
    return min(normal), max(normal), max(r["mostRiskPercent"] for r in rows)


def steps_cell(t: dict, taken: set[str]) -> str:
    out = []
    for s in t["steps"]:
        if s.get("units", 0) > 0:
            done = s["zone"] in taken
            out.append(f'<span class="{"done" if done else ""}">{"✓ " if done else ""}{esc(zone(s["zone"]))} {price(s["price"])} ({num(s["units"], 0)}%)</span>')
        elif s.get("at"):
            out.append(f'<span class="muted">{esc(ENDS.get(s["zone"], s["zone"]))}: {market.tsi(datetime.fromtimestamp(s["at"], timezone.utc))}</span>')
    return "<br>".join(out) or "—"


def trade_rows(db: Session, trades: list[VirtualTrade], open_: bool) -> str:
    rows = []
    for t in trades:
        events = market.events_of(db, t.id)
        r = market.record(t, events)
        taken = {e.kind for e in events}
        sizing = r.get("sizing") or {}
        one_r = sizing.get("riskUsd")
        realised = r["pnlUsd"]
        if open_:
            status = "AÇIK" + (" (kısmen kâr alındı)" if r["status"] == "PARTIAL" else "")
            now = realised + r["openPnlUsd"]
            rows.append(
                f"<tr><td>{esc(frame_name(t.plan))}</td><td>{esc(t.direction)}</td><td>{r['openedAtTsi']}</td><td>{price(t.entry)}</td>"
                f"<td>{price(t.stop)}</td><td><b>{price(t.stop_now)}</b>{' (girişte)' if r['stopAtEntry'] else ''}</td><td class='steps'>{steps_cell(r, taken)}</td>"
                f"<td>{usd(r['marginUsd'])}</td><td>{usd(r['notionalUsd'])}</td><td>{t.leverage}x</td><td>{usd(one_r)}</td>"
                f"<td>{price(t.last_price)}</td><td class='{tone(now)}'>{usd(now, True)}</td><td>{esc(status)} · kalan %{num(t.units_left, 0)}</td></tr>")
        else:
            reason = EXIT.get(t.exit_reason, "son hedef: " + zone(t.exit_reason or "?"))
            r_val = realised / one_r if one_r else t.result_r
            rows.append(
                f"<tr><td>{esc(frame_name(t.plan))}</td><td>{esc(t.direction)}</td><td>{r['openedAtTsi']}</td><td>{r['closedAtTsi']}</td>"
                f"<td>{price(t.entry)}</td><td>{price(t.stop)}</td><td class='steps'>{steps_cell(r, taken)}</td>"
                f"<td>{usd(r['marginUsd'])}</td><td>{usd(r['notionalUsd'])}</td><td>{t.leverage}x</td><td>{usd(one_r)}</td>"
                f"<td>{esc(reason)}</td><td class='{tone(realised)}'>{usd(realised, True)}</td><td class='{tone(r_val)}'>{'—' if r_val is None else signed(r_val) + 'R'}</td>"
                f"<td>{usd(r['balanceAfter'])}</td></tr>")
    return "".join(rows)


def missed_rows(missed: list[VirtualMissedTrade]) -> str:
    rows = []
    for m in missed:
        o = market.missed_out(m)
        w = o["wouldBe"]
        state = ("kapandı: " + EXIT.get(w["exitReason"], zone(w["exitReason"] or "?"))) if w["status"] == "CLOSED" else "hâlâ açık olurdu"
        rows.append(f"<tr><td>{esc(frame_name(m.plan))}</td><td>{esc(m.direction)}</td><td>{o['atTsi']}</td><td>{price(m.entry)}</td><td>{price(m.stop)}</td>"
                    f"<td>{esc(state)}</td><td class='{tone(w['resultR'])}'>{'—' if w['resultR'] is None else signed(w['resultR']) + 'R'}</td></tr>")
    return "".join(rows)


def missed_section(missed: list[VirtualMissedTrade]) -> str:
    """The engine runs 24/7 on the server; a missed signal (restart, deploy, data outage) is rare, so the section shows only when there is one."""
    if not missed:
        return ""
    return (f'<h2>Kaçırılan işlemler ({len(missed)})</h2>\n'
            '<div class="muted">Motor kapalıyken ya da geç kalınca oluşan sinyaller: kasaya yansımaz, yalnız "açılsaydı ne olurdu" izlenir.</div>\n'
            '<table><tr><th>Sinyal mumu</th><th>Yön</th><th>Zaman (TSİ)</th><th>Giriş</th><th>Stop</th><th>Durum</th><th>Sonuç</th></tr>\n'
            f'{missed_rows(missed)}</table>')


def build(db: Session) -> str:
    a = market.account_out(db)
    iq, start = a["iqScore"], a["startBalance"]
    equity, total = a["equity"], a["equity"] - a["startBalance"]
    opened = sorted(market.open_trades(db, ASSET), key=lambda t: t.opened_at, reverse=True)
    closed = list(db.scalars(select(VirtualTrade).where(VirtualTrade.account_id == market.ACCOUNT, VirtualTrade.closed_at.is_not(None)).order_by(VirtualTrade.closed_at.desc())))
    missed = list(db.scalars(select(VirtualMissedTrade).where(VirtualMissedTrade.account_id == market.ACCOUNT).order_by(VirtualMissedTrade.at.desc())))
    scan = db.get(MarketScan, ASSET)
    p = scan.payload if scan else {}
    now = datetime.now(timezone.utc)
    decisive = [t for t in closed if abs(t.pnl_usd) > 0.005]
    won = sum(t.pnl_usd > 0 for t in decisive)
    win = f"%{num(100 * won / len(decisive), 1)} ({won}/{len(decisive)})" if decisive else "—"
    cap, cap_usd = planning.iq_risk_cap(iq), equity * planning.iq_risk_cap(iq) / 100
    low, high, most = risk_range(iq, equity)
    normal = f"%{num(low, 2)} = {usd(equity * low / 100)}" + ("" if abs(high - low) < 0.005 else f" … %{num(high, 2)} = {usd(equity * high / 100)}")
    risk = f"<tr><td>{normal}</td><td>%{num(most, 2)} = {usd(equity * most / 100)}</td></tr>"
    scan_line = (f"Son tarama: {market.tsi(scan.scanned_at)} (TSİ) · BTC {price((p.get('last') or {}).get('close'))} · RSI {num((p.get('last') or {}).get('rsi', 0), 1)}"
                 + (f" · <b>sorun: {esc(p['problem'])}</b>" if p.get("problem") else "")) if scan else "Henüz tarama yok."
    return f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta http-equiv="refresh" content="60"><title>4.4 canlı defter · {num(equity)} $</title>
<style>
body{{font:14px/1.45 system-ui,Segoe UI,sans-serif;margin:24px;color:#1d1d1f;background:#fafafa}}
h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:16px;margin:28px 0 8px}} .muted{{color:#6e6e73}}
.tiles{{display:flex;flex-wrap:wrap;gap:12px;margin:16px 0}} .tile{{background:#fff;border:1px solid #e5e5ea;border-radius:8px;padding:10px 14px;min-width:150px}}
.tile .k{{font-size:12px;color:#6e6e73}} .tile .v{{font-size:20px;font-weight:600}}
table{{border-collapse:collapse;background:#fff;border:1px solid #e5e5ea;width:100%}} th,td{{padding:6px 8px;border-bottom:1px solid #eee;text-align:left;vertical-align:top;white-space:nowrap}}
th{{background:#f2f2f7;font-weight:600;font-size:12px}} td.steps{{white-space:normal;min-width:220px;font-size:12px}}
.pos{{color:#1a7f37;font-weight:600}} .neg{{color:#c62828;font-weight:600}} .done{{color:#1a7f37}} .box{{background:#fff;border:1px solid #e5e5ea;border-radius:8px;padding:10px 14px}}
</style></head><body>
<h1>4.4 canlı sanal defter · BTCUSDT perp</h1>
<div class="muted">Sanal işlem; gerçek emir gönderilmez. Yatırım tavsiyesi değildir. Sayfa her dakika kendini yeniler. Oluşturuldu: {market.tsi(now)} (TSİ). {scan_line}</div>
<div class="tiles">
<div class="tile"><div class="k">Kasa şu an (açıklar dahil)</div><div class="v">{usd(equity)}</div></div>
<div class="tile"><div class="k">Toplam kâr / zarar</div><div class="v {tone(total)}">{usd(total, True)} · {pct(100 * total / start)}</div></div>
<div class="tile"><div class="k">Başlangıç kasası</div><div class="v">{usd(start)}</div></div>
<div class="tile"><div class="k">Gerçekleşen bakiye</div><div class="v">{usd(a['balance'])}</div></div>
<div class="tile"><div class="k">Açık işlemlerin anlık K/Z</div><div class="v {tone(a['openPnlUsd'])}">{usd(a['openPnlUsd'], True)}</div></div>
<div class="tile"><div class="k">İşlemler</div><div class="v">{a['openTrades']} açık · {a['closedTrades']} kapalı</div></div>
<div class="tile"><div class="k">Kazanma oranı (kapalı)</div><div class="v">{win}</div></div>
</div>
<div class="box"><b>Finansal IQ: {iq}</b> → bu IQ ile tek işlemde en fazla <b>kasanın %{num(cap, 2)}'si = {usd(cap_usd)}</b> riske edilir (1R tavanı; IQ 0 → %1, IQ 100 → %3).
Her işlemin kendi 1R'si (stopta kaybedilecek para) tabloda "1R" sütununda.
<table style="margin-top:8px;width:auto"><tr><th>Normal risk (1R)</th><th>En çok (uyumsuzluk ×2 / küçük gövde ×1,5)</th></tr>{risk}</table></div>
<h2>Açık işlemler ({len(opened)})</h2>
<table><tr><th>Sinyal mumu</th><th>Yön</th><th>Giriş (TSİ)</th><th>Giriş</th><th>İlk stop</th><th>Stop şimdi</th><th>Kâr hedefleri (✓ alındı)</th><th>Teminat</th><th>Pozisyon</th><th>Kaldıraç</th><th>1R</th><th>Son fiyat</th><th>K/Z (anlık + alınan)</th><th>Durum</th></tr>
{trade_rows(db, opened, True) or '<tr><td colspan="14" class="muted">Açık işlem yok.</td></tr>'}</table>
<h2>Kapanan işlemler ({len(closed)})</h2>
<table><tr><th>Sinyal mumu</th><th>Yön</th><th>Giriş (TSİ)</th><th>Çıkış (TSİ)</th><th>Giriş</th><th>İlk stop</th><th>Kâr hedefleri (✓ alındı)</th><th>Teminat</th><th>Pozisyon</th><th>Kaldıraç</th><th>1R</th><th>Nasıl kapandı</th><th>K/Z</th><th>R</th><th>Kasa sonrası</th></tr>
{trade_rows(db, closed, False) or '<tr><td colspan="15" class="muted">Henüz kapanan işlem yok.</td></tr>'}</table>
{missed_section(missed)}
</body></html>"""


def write(db: Session) -> Path:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(db), encoding="utf-8")
    copy = os.environ.get("LEDGER_COPY_DIR")
    if copy and Path(copy).is_dir():
        shutil.copyfile(OUT, Path(copy) / OUT.name)
    return OUT


if __name__ == "__main__":
    from signals.live.run import session
    with session() as s:
        print(write(s))
