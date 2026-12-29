import { useCallback, useEffect, useState } from "react";
import { getMarketTrade, type TradeSource } from "../../api/marketApi";
import { useAsync } from "../../lib/useAsync";
import type { MarketTradeDetail } from "../../types/market";
import Badge from "../Badge";
import EmptyState from "../EmptyState";
import ErrorBox from "../ErrorBox";
import Spinner from "../Spinner";
import { PlanLine } from "./charts";
import { ScoreBars, Stat, Tabs } from "./parts";
import { FRAMES, assetName, percent, plain, price, rule, signed, signedUsd, usd, zone } from "./text";
import { tx } from "../../lib/i18n";
import { tradeStory } from "../../lib/serviceText";

// one virtual (or backtest) trade: plan, fills, why it was opened, the two analyses and every confirmation
export default function TradeDrawer({ id, source, onClose }: { id: string; source: TradeSource; onClose: () => void }) {
  const trade = useAsync(useCallback((signal: AbortSignal) => getMarketTrade(id, source, { signal }), [id, source]));

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [onClose]);

  const t = trade.data;
  return (
    <div className="market-overlay" onClick={onClose}>
      <aside
        className="market-drawer"
        role="dialog"
        aria-modal="true"
        aria-label={tx("İşlem ayrıntısı")}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="cluster-between">
          <h2 className="market-drawer-title">
            {t ? `${assetName(t.asset)} ${t.direction}` : tx("İşlem")}
          </h2>
          <button type="button" className="market-close" onClick={onClose} aria-label={tx("Kapat")} autoFocus>
            ×
          </button>
        </div>
        {trade.loading && !t ? <Spinner layout="block" label={tx("İşlem yükleniyor…")} /> : null}
        <ErrorBox title={tx("İşlem yüklenemedi")} error={trade.error} onRetry={trade.reload} />
        {!trade.loading && !trade.error && t === null ? <EmptyState title={tx("İşlem bulunamadı")} /> : null}
        {t ? <TradeBody t={t} /> : null}
      </aside>
    </div>
  );
}

export function TradeBody({ t }: { t: MarketTradeDetail }) {
  const [voice, setVoice] = useState<"standard" | "trader">("standard");
  const analysis = tradeStory(t, voice);
  const confirmations = t.confirmations ?? {};
  const frames = FRAMES.filter((f) => confirmations[f]?.length);
  return (
    <div className="stack">
      <p className="text-secondary text-sm">
        {tx("Açılış")} {t.openedAtTsi} {tx("(TSİ)")}{t.closedAtTsi ? tx(" · kapanış {0}", t.closedAtTsi) : tx(" · sürüyor")} · {plain(t.durationHours)} {tx("saat")}
      </p>
      <div className="market-stats">
        <Stat
          label={tx("Sonuç")}
          value={signedUsd(t.pnlUsd)}
          tone={t.pnlUsd > 0 ? "good" : t.pnlUsd < 0 ? "bad" : undefined}
          hint={t.resultR !== null ? tx("{0} R · teminata göre {1}", signed(t.resultR), percent(t.roiPercent ?? 0)) : tx("gerçekleşen kısım")}
        />
        <Stat label={tx("En yüksek kazanç")} value={percent(t.maxProfit.roiPercent)} hint={tx("fiyatta {0}", percent(t.maxProfit.percent, 2))} />
        <Stat label={tx("Kaldıraç · teminat")} value={`${t.leverage}x`} hint={tx("{0} teminat, {1} pozisyon", usd(t.marginUsd), usd(t.notionalUsd))} />
        <Stat
          label={tx("1R (stopta kayıp)")}
          value={t.sizing?.riskUsd !== undefined ? usd(t.sizing.riskUsd) : "–"}
          hint={t.sizing?.maxRiskUsd !== undefined ? tx("IQ {0} tavanı {1}", t.sizing.iq, usd(t.sizing.maxRiskUsd)) : undefined}
        />
        <Stat label={tx("Kasa")} value={t.balanceAfter !== null ? usd(t.balanceAfter) : "–"} hint={tx("önce {0}", usd(t.balanceBefore))} />
      </div>

      <h3 className="market-h3">{tx("Plan ve gerçekleşen")}</h3>
      <PlanLine trade={t} />
      <p className="text-secondary text-sm">
        {tx("Giriş")} {price(t.entry)} {tx("· stop")} {price(t.stop)} ({percent(t.stopPercent, 2)})
        {t.status !== "CLOSED" && t.stopNow !== t.stop ? tx(" · stop şimdi {0}", price(t.stopNow)) : ""} {tx("· dolu noktalar gerçekleşti")}
      </p>
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>{tx("Olay")}</th>
              <th className="num">{tx("Fiyat")}</th>
              <th className="num">{tx("Birim")}</th>
              <th>{tx("Zaman (TSİ)")}</th>
              <th className="num">{tx("Sonuç")}</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>{tx("Açılış")}</td>
              <td className="num">{price(t.entry)}</td>
              <td className="num">100</td>
              <td>{t.openedAtTsi}</td>
              <td />
            </tr>
            {[...t.takeProfits, ...(t.stopped ? [t.stopped] : [])].map((f) => (
              <tr key={`${f.zone}-${f.atTsi}`}>
                <td>{zone(f.zone)}</td>
                <td className="num">{price(f.price)}</td>
                <td className="num">{plain(f.units, 0)}</td>
                <td>{f.atTsi}</td>
                <td className={`num ${f.pnlUsd > 0 ? "market-text-good" : "market-text-bad"}`}>{signedUsd(f.pnlUsd)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h3 className="market-h3">{tx("Kâr hedefleri")}</h3>
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>{tx("Hedef")}</th>
              <th className="num">{tx("Fiyat")}</th>
              <th className="num">{tx("Kapanan pay")}</th>
              <th>{tx("Durum")}</th>
            </tr>
          </thead>
          <tbody>
            {t.steps
              .filter((s) => s.units > 0 && s.price > 0)
              .map((s) => {
                const hit = t.takeProfits.find((f) => f.zone === s.zone);
                return (
                  <tr key={s.zone}>
                    <td>{zone(s.zone)}</td>
                    <td className="num">{price(s.price)}</td>
                    <td className="num">{percent(s.units)}</td>
                    <td className={hit ? "market-text-good" : ""}>{hit ? tx("alındı · {0}", hit.atTsi) : t.status === "CLOSED" ? tx("ulaşılmadı") : tx("bekliyor")}</td>
                  </tr>
                );
              })}
          </tbody>
        </table>
      </div>

      <h3 className="market-h3">{tx("Neden açıldı")}</h3>
      <ScoreBars categories={t.categories} total={t.score} />

      {t.analysis ? (
        <>
          <h3 className="market-h3">{tx("Yorum")}</h3>
          <Tabs
            label={tx("Yorum türü")}
            tabs={[
              { id: "standard", label: tx("Standart analiz") },
              { id: "trader", label: tx("Trader analizi") },
            ]}
            value={voice}
            onChange={setVoice}
          />
          <p className="market-answer">{analysis || tx("Bu işlem için yorum yok.")}</p>
        </>
      ) : null}

      {frames.length ? (
        <>
          <h3 className="market-h3">{tx("Bulunan bütün onaylar")}</h3>
          <div className="market-confirm">
            {frames.map((f) => (
              <div key={f}>
                <b>{f}</b>
                <span>
                  {confirmations[f].map((c) => (
                    <Badge key={c}>
                      {tx(c.split("|")[0])}: {rule(c)}
                    </Badge>
                  ))}
                </span>
              </div>
            ))}
          </div>
        </>
      ) : null}
    </div>
  );
}
