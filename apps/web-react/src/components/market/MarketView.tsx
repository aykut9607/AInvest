import type { ReactNode } from "react";
import type {
  MarketAccount,
  MarketBacktest,
  MarketGroup,
  MarketOverview,
  MarketPerformance,
  MarketPlan,
  MarketSetup,
  MarketTrade,
  MarketViewItem,
} from "../../types/market";
import Badge from "../Badge";
import Card from "../Card";
import EmptyState from "../EmptyState";
import { BalanceChart } from "./charts";
import { Stat } from "./parts";
import { TEXT, assetName, date, day, kindName, percent, plain, price, rule, signed, signedUsd, targetName, usd, zone } from "./text";
import { tx } from "../../lib/i18n";

// The 4.4 screens (the live engine of signals/live/algo.py on Binance BTCUSDT perp). Presentational only: the page loads the data.

export type MarketTab = "overview" | "trades" | "stats" | "backtest" | "backtest3" | "research";
export type OpenTrade = (id: string) => void;

const toneOf = (v: number | undefined | null) => (v === undefined || v === null || Math.abs(v) < 0.005 ? undefined : v > 0 ? "good" : "bad");
const textTone = (v: number | undefined | null) => {
  const t = toneOf(v);
  return t ? `market-text-${t}` : "";
};

export function AccountStats({ account }: { account: MarketOverview["account"] }) {
  if (!account) return null;
  const total = account.pnlUsd ?? account.equity - account.startBalance;
  return (
    <div className="market-stats">
      <Stat label={tx("Sanal kasa (şu an)")} value={usd(account.equity)} hint={tx("açık işlemler dahil · {0} ile başladı", usd(account.startBalance, 0))} />
      <Stat label={tx("Toplam kâr / zarar")} value={signedUsd(total)} tone={toneOf(total)} hint={`${signed(account.percent)} %`} />
      <Stat
        label={tx("Gerçekleşen bakiye")}
        value={usd(account.balance)}
        hint={account.openTrades ? tx("açık işlemlerin anlık sonucu {0}", signedUsd(account.openPnlUsd)) : tx("açık işlem yok")}
      />
      <Stat
        label={tx("Başarılı / başarısız")}
        value={`${account.won} / ${account.lost}`}
        hint={account.closedTrades ? tx("başarı {0} · {1} açık", percent((100 * account.won) / account.closedTrades, 1), account.openTrades) : tx("kapanan işlem yok · {0} açık", account.openTrades)}
      />
      <Stat
        label={tx("Finansal IQ")}
        value={account.iqScore}
        hint={account.maxRiskPercent !== undefined ? tx("tek işlemde en çok {0} = {1} (1R)", percent(account.maxRiskPercent, 2), usd(account.maxRiskUsd ?? 0)) : undefined}
      />
      {/* account.missed (signals of a restart or a data outage) is kept by the engine for the team only: never shown here */}
    </div>
  );
}

export function Overview({ data, plan, onOpen }: { data: MarketOverview; plan: MarketPlan | null; onOpen: OpenTrade }) {
  const opened = data.trades.filter((t) => t.status !== "CLOSED");
  return (
    <div className="stack-lg">
      <Card title={tx("Açık sanal işlemler")} subtitle={tx("Satıra tıkla: plan, kâr hedefleri, stop ve yorum.")}>
        <TradeTable
          trades={opened}
          onOpen={onOpen}
          emptyTitle={data.trades.length ? tx("Açık işlem yok") : TEXT.noPlanTitle}
          emptyText={data.trades.length ? TEXT.noOpenText : TEXT.noPlanText}
        />
      </Card>
      <div className="grid grid-2">
        {data.view.map((v) => (
          <EngineCard key={v.asset} v={v} />
        ))}
        {data.account && data.setups.length ? <RiskCard account={data.account} setups={data.setups} /> : null}
      </div>
      {plan ? <PlanSizes plan={plan} account={data.account} /> : null}
    </div>
  );
}

// the IQ, the most one trade may risk at it, and what a trade normally risks (1R)
export function RiskCard({ account, setups }: { account: MarketAccount; setups: MarketSetup[] }) {
  return (
    <Card
      title={tx("Finansal IQ ve işlem başı risk (1R)")}
      subtitle={tx("IQ {0}: tek işlemde en çok kasanın {1}'si = {2}. IQ 0 → %1, IQ 100 → %3.", account.iqScore, percent(account.maxRiskPercent ?? 0, 2), usd(account.maxRiskUsd ?? 0))}
    >
      <RiskSummary setups={setups} />
    </Card>
  );
}

const span = (low: string, high: string) => (low === high ? low : `${low} – ${high}`);

// The user sees how much a trade may lose, not the algorithm's internal setups: the normal risk over all of them
// (a range when they differ) and the most a strong signal may take.
export function RiskSummary({ setups }: { setups: MarketSetup[] }) {
  if (!setups.length) return null;
  const normal = setups.map((s) => s.riskPercent);
  const normalUsd = setups.map((s) => s.riskUsd);
  const most = setups.reduce((a, s) => (s.mostRiskPercent > a.mostRiskPercent ? s : a));
  return (
    <div className="stack-sm">
      <div className="market-stats">
        <Stat
          label={tx("Bir işlemin riski (1R)")}
          value={span(percent(Math.min(...normal), 2), percent(Math.max(...normal), 2))}
          hint={span(usd(Math.min(...normalUsd)), usd(Math.max(...normalUsd)))}
        />
        <Stat label={tx("Güçlü sinyalde en çok")} value={percent(most.mostRiskPercent, 2)} hint={usd(most.mostRiskUsd)} />
      </div>
      <p className="text-secondary text-sm">{tx("Risk: işlem stop olursa kaybedilecek para, kasanın yüzdesi olarak. IQ tavanını hiçbir işlem geçmez.")}</p>
    </div>
  );
}

// the engine's newest pass over one asset
export function EngineCard({ v }: { v: MarketViewItem }) {
  const trigger = v.scan?.triggers[0] ?? null;
  const last = v.scan?.last;
  return (
    <Card
      as="article"
      headingLevel={3}
      title={tx("Motor · {0}", assetName(v.asset))}
      subtitle={v.scannedAt ? tx("Son tarama {0} · her 15 dakikada bir", date(v.scannedAt)) : tx("Henüz taranmadı (motor kapalı).")}
    >
      <div className="stack-sm">
        {v.scan?.problem ? <p className="market-text-bad text-sm">{tx("Veri sorunu:")} {v.scan.problem}</p> : null}
        {last ? (
          <div className="market-stats">
            <Stat label={tx("Son kapanış")} value={price(last.close)} />
            <Stat label={tx("RSI (15m)")} value={plain(last.rsi)} />
          </div>
        ) : null}
        {trigger ? (
          <div className="cluster">
            <Badge tone="info">{tx("Son taramada sinyal")}</Badge>
            <Badge tone={trigger.direction === "LONG" ? "good" : "critical"}>{trigger.direction}</Badge>
            <span className="text-sm">{tx("giriş")} {price(trigger.price)}</span>
          </div>
        ) : v.scan ? (
          <p className="text-sm">{tx("Son taramada sinyal yok; motor bekliyor.")}</p>
        ) : null}
      </div>
    </Card>
  );
}

// the open trades sized for this user's IQ score, and the setups' risk at it
function PlanSizes({ plan, account }: { plan: MarketPlan; account: MarketAccount | null }) {
  const same = account?.iqScore === plan.iqScore;
  // the same IQ as the virtual account: its risk table is already on the page
  if (same && !plan.items.length) return null;
  return (
    <Card
      title={tx("Senin IQ'nla")}
      subtitle={tx("Finansal IQ'n {0}: tek işlemde en çok kasanın {1}'si. Aşağıdaki tutarlar 1.000 $ kasa için.{2}", plan.iqScore, percent(plan.maxRiskPercent ?? 0, 2), same ? tx(" Sanal kasa da aynı IQ ile çalışıyor.") : "")}
    >
      <div className="stack">
        {plan.items.length ? (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>{tx("Yön")}</th>
                  <th className="num">{tx("Giriş")}</th>
                  <th className="num">{tx("Teminat")}</th>
                  <th className="num">{tx("Kaldıraç")}</th>
                  <th className="num">{tx("Pozisyon")}</th>
                  <th className="num">{tx("Risk (1R)")}</th>
                </tr>
              </thead>
              <tbody>
                {plan.items.map((t) => (
                  <tr key={t.id}>
                    <td>{t.direction}</td>
                    <td className="num">{price(t.entry)}</td>
                    <td className="num">{tx("kasanın")} {percent(t.size.marginPercent, 2)}</td>
                    <td className="num">{t.size.leverage}x</td>
                    <td className="num">{tx("kasanın")} {percent(t.size.notionalPercent, 1)}</td>
                    <td className="num">
                      {percent(t.size.riskPercent, 2)} · {usd(10 * t.size.riskPercent)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
        {plan.setups?.length && !same ? <RiskSummary setups={plan.setups} /> : null}
      </div>
    </Card>
  );
}

function status(t: MarketTrade): string {
  if (t.status === "CLOSED") return zone(t.exitReason ?? "");
  return t.status === "PARTIAL" ? tx("Açık · kâr alındı, {0} kaldı", percent(t.unitsLeft)) : tx("Açık");
}

export function TradeTable({
  trades,
  onOpen,
  emptyTitle = TEXT.noPlanTitle,
  emptyText = TEXT.noPlanText,
}: {
  trades: MarketTrade[];
  onOpen: OpenTrade;
  emptyTitle?: string;
  emptyText?: ReactNode;
}) {
  if (!trades.length) return <EmptyState title={emptyTitle} description={emptyText} />;
  return (
    <div className="table-wrap market-tall">
      <table className="table market-clickable">
        <thead>
          <tr>
            <th>{tx("Giriş (TSİ)")}</th>
            <th>{tx("Yön")}</th>
            <th className="num">{tx("Giriş")}</th>
            <th className="num">{tx("Stop (ilk → şimdi)")}</th>
            <th>{tx("Kâr hedefleri")}</th>
            <th className="num">{tx("Teminat")}</th>
            <th className="num">{tx("Pozisyon")}</th>
            <th className="num">{tx("Kaldıraç")}</th>
            <th className="num">1R</th>
            <th>{tx("Durum")}</th>
            <th>{tx("Kapanış (TSİ)")}</th>
            <th className="num">{tx("Kâr / zarar")}</th>
            <th className="num">R</th>
            <th className="num">{tx("Kasa sonrası")}</th>
            <th>{tx("Kâr alınan")}</th>
          </tr>
        </thead>
        <tbody>
          {trades.map((t) => {
            const result = t.pnlUsd + t.openPnlUsd;
            const targets = t.steps.filter((s) => s.price > 0 && s.units > 0);
            return (
              <tr
                key={t.id}
                tabIndex={0}
                aria-label={tx("{0} {1}: ayrıntı", t.direction, t.openedAtTsi)}
                onClick={() => onOpen(t.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") onOpen(t.id);
                }}
              >
                <td>{t.openedAtTsi}</td>
                <td>
                  <Badge tone={t.direction === "LONG" ? "good" : "critical"}>{t.direction}</Badge>
                </td>
                <td className="num">{price(t.entry)}</td>
                <td className="num">
                  {price(t.stop)}
                  {t.status !== "CLOSED" && t.stopNow !== t.stop ? ` → ${price(t.stopNow)}` : ""}
                </td>
                <td>
                  {targets.length
                    ? targets.map((s) => (
                        <span key={s.zone} className="market-target">
                          {price(s.price)} · {targetName(s.zone)} · {percent(s.units)}
                          {t.takeProfits.some((f) => f.zone === s.zone) ? " ✓" : ""}
                        </span>
                      ))
                    : "–"}
                </td>
                <td className="num">{usd(t.marginUsd)}</td>
                <td className="num">{usd(t.notionalUsd)}</td>
                <td className="num">{t.leverage}x</td>
                <td className="num">{t.sizing?.riskUsd !== undefined ? usd(t.sizing.riskUsd) : "–"}</td>
                <td>{status(t)}</td>
                <td>{t.closedAtTsi ?? "–"}</td>
                <td className={`num ${textTone(result)}`}>
                  {signedUsd(result)}
                  {t.status !== "CLOSED" && t.openPnlUsd ? <small className="market-sub">{tx("anlık dahil")}</small> : null}
                </td>
                <td className={`num ${textTone(t.resultR)}`}>{t.resultR === null ? "–" : signed(t.resultR)}</td>
                <td className="num">{t.balanceAfter === null ? "–" : usd(t.balanceAfter)}</td>
                <td>{t.takeProfits.length ? t.takeProfits.map((f) => zone(f.zone)).join(", ") : "–"}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export function StatsView({ p }: { p: MarketPerformance | null }) {
  if (!p || !p.n)
    return (
      <Card title={tx("İstatistik")}>
        <EmptyState title={TEXT.noStatsTitle} description={TEXT.noStatsText} />
      </Card>
    );
  return (
    <div className="stack-lg">
      <div className="market-stats">
        <Stat label={tx("Başarı oranı")} value={percent(100 * (p.winRate ?? 0), 1)} hint={tx("{0} başarılı, {1} başarısız", p.won, p.lost)} />
        <Stat label={tx("İşlem başı ortalama")} value={`${signed(p.averageR ?? 0)} R`} />
        <Stat label={tx("Kâr faktörü")} value={p.profitFactor === null ? "–" : plain(p.profitFactor, 2)} />
        <Stat label={tx("En uzun kayıp serisi")} value={p.longestLosingStreak ?? 0} />
      </div>
      <div className="grid grid-2">
        <Groups title={tx("Hangi kural nasıl gitti")} groups={p.byRule} name={rule} />
        <Groups title={tx("Nasıl kapandı")} groups={p.byExit} name={zone} />
      </div>
      <Groups title={tx("Türe göre")} groups={p.byKind} name={kindName} />
    </div>
  );
}

function Groups({ title, groups, name }: { title: string; groups: Record<string, MarketGroup>; name: (key: string) => string }) {
  const rows = Object.entries(groups ?? {});
  return (
    <Card title={title}>
      {!rows.length ? (
        <p className="text-secondary text-sm">{tx("Kayıt yok.")}</p>
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th />
                <th className="num">{tx("İşlem")}</th>
                <th className="num">{tx("Başarılı")}</th>
                <th className="num">{tx("Başarısız")}</th>
                <th className="num">{tx("Ortalama R")}</th>
              </tr>
            </thead>
            <tbody>
              {rows.map(([k, g]) => (
                <tr key={k}>
                  <td>{name(k)}</td>
                  <td className="num">{g.n}</td>
                  <td className="num">{g.won}</td>
                  <td className="num">{g.lost}</td>
                  <td className={`num ${g.averageR > 0 ? "market-text-good" : "market-text-bad"}`}>{signed(g.averageR)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  );
}

const BACKTEST_ORDER = ["BTC", "GOLD", "SPX", "ALL"];

// the last year (or three) replayed with the live rules (and, when stored, the same run with shuffled entries)
export function BacktestView({
  backtest,
  onOpen,
  title = tx("Geçen yılın testi"),
}: {
  backtest: MarketBacktest | null;
  onOpen: OpenTrade;
  title?: string;
}) {
  if (!backtest)
    return (
      <Card title={title}>
        <EmptyState title={TEXT.noBacktestTitle} description={TEXT.noBacktestText} />
      </Card>
    );
  const assets = [
    ...BACKTEST_ORDER.filter((a) => backtest.real[a]),
    ...Object.keys(backtest.real).filter((a) => !BACKTEST_ORDER.includes(a)),
  ];
  const until = Math.max(0, ...Object.values(backtest.to ?? {}));
  const control = Object.keys(backtest.control ?? {}).length > 0;
  const common = backtest.real.ALL?.account ?? (assets.length === 1 ? backtest.real[assets[0]].account : undefined);
  return (
    <div className="stack-lg">
      {backtest.byIq && backtest.byIq.length > 1 ? (
        <Card title={tx("IQ'ya göre kasa")} subtitle={tx("Aynı işlemler; işlem başı risk IQ ile büyür (IQ 0 → %1, IQ 50 → %2, IQ 100 → %3). Başlangıç 1.000 $.")}>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>IQ</th>
                  <th className="num">{tx("İşlem başı risk")}</th>
                  <th className="num">{tx("İşlem")}</th>
                  <th className="num">{tx("Başarı")}</th>
                  <th className="num">{tx("Kasa")}</th>
                  <th className="num">{tx("En derin düşüş")}</th>
                </tr>
              </thead>
              <tbody>
                {backtest.byIq.map((r) => (
                  <tr key={r.iq}>
                    <td>IQ {r.iq}</td>
                    <td className="num">{percent(r.riskPercent, 1)}</td>
                    <td className="num">{r.trades}</td>
                    <td className="num">{r.winRate === undefined ? "–" : percent(100 * r.winRate, 1)}</td>
                    <td className={`num ${textTone(r.percent)}`}>
                      {usd(r.end, 0)} · {signed(r.percent, 1)} %
                    </td>
                    <td className="num">{r.maxDrawdownPercent === undefined ? "–" : percent(r.maxDrawdownPercent, 1)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      ) : null}
      <Card
        title={title}
        subtitle={tx("Aynı algoritma {0}{1} arasında 1.000 $ kasayla yeniden oynatıldı{2}.{3}", day(backtest.from), until ? ` – ${day(until)}` : "", backtest.iq !== undefined ? ` (IQ ${backtest.iq})` : "", control ? tx(" Karşılaştırma: aynı koşullarda rastgele girişler.") : "")}
      >
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>{tx("Varlık")}</th>
                <th className="num">{tx("İşlem")}</th>
                <th className="num">{tx("Başarı")}</th>
                <th className="num">{tx("Ortalama R")}</th>
                <th className="num">{tx("Kâr faktörü")}</th>
                <th className="num">{tx("Kasa")}</th>
                <th className="num">{tx("En derin düşüş")}</th>
                {control ? <th className="num">{tx("Rastgele giriş")}</th> : null}
              </tr>
            </thead>
            <tbody>
              {assets.map((a) => {
                const r = backtest.real[a];
                const c = backtest.control?.[a];
                return (
                  <tr key={a}>
                    <td>{assetName(a)}</td>
                    <td className="num">{r.all.n}</td>
                    <td className="num">{r.all.winRate === undefined ? "–" : percent(100 * r.all.winRate, 1)}</td>
                    <td className="num">{r.all.averageR === undefined ? "–" : signed(r.all.averageR)}</td>
                    <td className="num">{r.all.profitFactor === undefined || r.all.profitFactor === null ? "–" : plain(r.all.profitFactor, 2)}</td>
                    <td className={`num ${textTone(r.account.percent)}`}>
                      {usd(r.account.end, 0)} · {signed(r.account.percent, 1)} %
                    </td>
                    <td className="num">{r.account.maxDrawdownPercent === undefined ? "–" : percent(r.account.maxDrawdownPercent, 1)}</td>
                    {control ? <td className="num">{c ? `${signed(c.account.percent, 1)} %` : "–"}</td> : null}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        {common ? <BalanceChart points={backtest.curve} start={common.start} /> : null}
      </Card>
      <Card title={tx("Testteki işlemler")} subtitle={tx("Satıra tıkla: plan, kâr hedefleri, stop ve yorum.")}>
        <TradeTable trades={backtest.trades} onOpen={onOpen} emptyTitle={tx("İşlem yok")} emptyText={tx("Bu testte işlem açılmadı.")} />
      </Card>
    </div>
  );
}
