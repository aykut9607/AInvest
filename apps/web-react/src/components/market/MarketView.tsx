import type { ReactNode } from "react";
import type {
  MarketAccount,
  MarketBacktest,
  MarketGroup,
  MarketMissed,
  MarketOverview,
  MarketPerformance,
  MarketPlan,
  MarketSetup,
  MarketStats,
  MarketTrade,
  MarketViewItem,
} from "../../types/market";
import Badge from "../Badge";
import Card from "../Card";
import EmptyState from "../EmptyState";
import { BalanceChart } from "./charts";
import { Stat } from "./parts";
import { TEXT, assetName, date, day, kindName, percent, plain, price, rule, setupName, signed, signedUsd, usd, zone } from "./text";

// The 4.4 screens (the live engine of signals/live/algo.py on Binance BTCUSDT perp). Presentational only: the page loads the data.

export type MarketTab = "overview" | "trades" | "missed" | "stats" | "backtest";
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
      <Stat label="Sanal kasa (şu an)" value={usd(account.equity)} hint={`açık işlemler dahil · ${usd(account.startBalance, 0)} ile başladı`} />
      <Stat label="Toplam kâr / zarar" value={signedUsd(total)} tone={toneOf(total)} hint={`${signed(account.percent)} %`} />
      <Stat
        label="Gerçekleşen bakiye"
        value={usd(account.balance)}
        hint={account.openTrades ? `açık işlemlerin anlık sonucu ${signedUsd(account.openPnlUsd)}` : "açık işlem yok"}
      />
      <Stat
        label="Başarılı / başarısız"
        value={`${account.won} / ${account.lost}`}
        hint={account.closedTrades ? `başarı ${percent((100 * account.won) / account.closedTrades, 1)} · ${account.openTrades} açık` : `kapanan işlem yok · ${account.openTrades} açık`}
      />
      <Stat
        label="Finansal IQ"
        value={account.iqScore}
        hint={account.maxRiskPercent !== undefined ? `tek işlemde en çok ${percent(account.maxRiskPercent, 2)} = ${usd(account.maxRiskUsd ?? 0)} (1R)` : undefined}
      />
      <Stat label="Kaçırılan" value={account.missed} hint="motor kapalıyken oluşan, kasaya yansımaz" />
    </div>
  );
}

export function Overview({ data, plan, onOpen }: { data: MarketOverview; plan: MarketPlan | null; onOpen: OpenTrade }) {
  const opened = data.trades.filter((t) => t.status !== "CLOSED");
  return (
    <div className="stack-lg">
      <Card title="Açık sanal işlemler" subtitle="Satıra tıkla: plan, kâr hedefleri, stop ve yorum.">
        <TradeTable
          trades={opened}
          onOpen={onOpen}
          emptyTitle={data.trades.length ? "Açık işlem yok" : TEXT.noPlanTitle}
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

// the IQ, the most one trade may risk at it, and every setup's normal risk (1R)
export function RiskCard({ account, setups }: { account: MarketAccount; setups: MarketSetup[] }) {
  return (
    <Card
      title="Finansal IQ ve işlem başı risk (1R)"
      subtitle={`IQ ${account.iqScore}: tek işlemde en çok kasanın ${percent(account.maxRiskPercent ?? 0, 2)}'si = ${usd(account.maxRiskUsd ?? 0)}. IQ 0 → %1, IQ 100 → %3.`}
    >
      <SetupTable setups={setups} />
    </Card>
  );
}

function SetupTable({ setups }: { setups: MarketSetup[] }) {
  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            <th>Kurulum</th>
            <th className="num">Normal 1R</th>
            <th className="num">En çok</th>
          </tr>
        </thead>
        <tbody>
          {setups.map((s) => (
            <tr key={s.setup}>
              <td>
                {setupName(s.setup)}
                <small className="market-sub">{s.text}</small>
              </td>
              <td className="num">
                {percent(s.riskPercent, 2)} · {usd(s.riskUsd)}
              </td>
              <td className="num">
                {percent(s.mostRiskPercent, 2)} · {usd(s.mostRiskUsd)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="text-secondary text-sm">"En çok": M1 ve M2'de 15m uyumsuzluğu varsa ×2, sinyal mumunun gövdesi küçükse ×1,5; tavanı geçmez.</p>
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
      title={`Motor · ${assetName(v.asset)}`}
      subtitle={v.scannedAt ? `Son tarama ${date(v.scannedAt)} · her 15 dakikada bir` : "Henüz taranmadı (motor kapalı)."}
    >
      <div className="stack-sm">
        {v.scan?.problem ? <p className="market-text-bad text-sm">Veri sorunu: {v.scan.problem}</p> : null}
        {last ? (
          <div className="market-stats">
            <Stat label="Son kapanış" value={price(last.close)} />
            <Stat label="RSI (15m)" value={plain(last.rsi)} />
          </div>
        ) : null}
        {trigger ? (
          <div className="cluster">
            <Badge tone="info">Son taramada sinyal</Badge>
            <Badge tone={trigger.direction === "LONG" ? "good" : "critical"}>{trigger.direction}</Badge>
            <span className="text-sm">
              {setupName(trigger.setup)} · giriş {price(trigger.price)}
            </span>
          </div>
        ) : v.scan ? (
          <p className="text-sm">Son taramada sinyal yok; motor bekliyor.</p>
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
      title="Senin IQ'nla"
      subtitle={`Finansal IQ'n ${plan.iqScore}: tek işlemde en çok kasanın ${percent(plan.maxRiskPercent ?? 0, 2)}'si. Aşağıdaki tutarlar 1.000 $ kasa için.${
        same ? " Sanal kasa da aynı IQ ile çalışıyor." : ""
      }`}
    >
      <div className="stack">
        {plan.items.length ? (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Kurulum</th>
                  <th>Yön</th>
                  <th className="num">Giriş</th>
                  <th className="num">Teminat</th>
                  <th className="num">Kaldıraç</th>
                  <th className="num">Pozisyon</th>
                  <th className="num">Risk (1R)</th>
                </tr>
              </thead>
              <tbody>
                {plan.items.map((t) => (
                  <tr key={t.id}>
                    <td>{setupName(t.setup)}</td>
                    <td>{t.direction}</td>
                    <td className="num">{price(t.entry)}</td>
                    <td className="num">kasanın {percent(t.size.marginPercent, 2)}</td>
                    <td className="num">{t.size.leverage}x</td>
                    <td className="num">kasanın {percent(t.size.notionalPercent, 1)}</td>
                    <td className="num">
                      {percent(t.size.riskPercent, 2)} · {usd(10 * t.size.riskPercent)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
        {plan.setups?.length && !same ? <SetupTable setups={plan.setups} /> : null}
      </div>
    </Card>
  );
}

function status(t: MarketTrade): string {
  if (t.status === "CLOSED") return zone(t.exitReason ?? "");
  return t.status === "PARTIAL" ? `Açık · kâr alındı, ${percent(t.unitsLeft)} kaldı` : "Açık";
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
            <th>Giriş (TSİ)</th>
            <th>Kurulum</th>
            <th>Yön</th>
            <th className="num">Giriş</th>
            <th className="num">Stop (ilk → şimdi)</th>
            <th className="num">Teminat</th>
            <th className="num">Pozisyon</th>
            <th className="num">Kaldıraç</th>
            <th className="num">1R</th>
            <th>Durum</th>
            <th>Kapanış (TSİ)</th>
            <th className="num">Kâr / zarar</th>
            <th className="num">R</th>
            <th className="num">Kasa sonrası</th>
            <th>Kâr alınan</th>
          </tr>
        </thead>
        <tbody>
          {trades.map((t) => {
            const result = t.pnlUsd + t.openPnlUsd;
            return (
              <tr
                key={t.id}
                tabIndex={0}
                aria-label={`${setupName(t.setup)} ${t.direction} ${t.openedAtTsi}: ayrıntı`}
                onClick={() => onOpen(t.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") onOpen(t.id);
                }}
              >
                <td>{t.openedAtTsi}</td>
                <td>{setupName(t.setup)}</td>
                <td>
                  <Badge tone={t.direction === "LONG" ? "good" : "critical"}>{t.direction}</Badge>
                </td>
                <td className="num">{price(t.entry)}</td>
                <td className="num">
                  {price(t.stop)}
                  {t.status !== "CLOSED" && t.stopNow !== t.stop ? ` → ${price(t.stopNow)}` : ""}
                </td>
                <td className="num">{usd(t.marginUsd)}</td>
                <td className="num">{usd(t.notionalUsd)}</td>
                <td className="num">{t.leverage}x</td>
                <td className="num">{t.sizing?.riskUsd !== undefined ? usd(t.sizing.riskUsd) : "–"}</td>
                <td>{status(t)}</td>
                <td>{t.closedAtTsi ?? "–"}</td>
                <td className={`num ${textTone(result)}`}>
                  {signedUsd(result)}
                  {t.status !== "CLOSED" && t.openPnlUsd ? <small className="market-sub">anlık dahil</small> : null}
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

export function MissedList({ items }: { items: MarketMissed[] }) {
  return (
    <Card
      title="Kaçırılan işlemler"
      subtitle="Motor kapalıyken ya da geç kalınca bütün koşullar sağlandı ama işlem açılmadı. Kasaya yansımaz; açılsaydı ne olurdu diye izlenir."
    >
      {!items.length ? (
        <EmptyState title={TEXT.noMissedTitle} description={TEXT.noMissedText} />
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Zaman (TSİ)</th>
                <th>Kurulum</th>
                <th>Yön</th>
                <th className="num">Giriş</th>
                <th className="num">Stop</th>
                <th className="num">Kaldıraç</th>
                <th>Açılsaydı</th>
              </tr>
            </thead>
            <tbody>
              {items.map((m) => (
                <tr key={m.id}>
                  <td>{m.atTsi}</td>
                  <td>{setupName(m.setup)}</td>
                  <td>{m.direction}</td>
                  <td className="num">{price(m.entry)}</td>
                  <td className="num">{price(m.stop)}</td>
                  <td className="num">{m.leverage}x</td>
                  <td className={textTone(m.wouldBe.resultR)}>
                    {m.wouldBe.status === "CLOSED"
                      ? `${zone(m.wouldBe.exitReason ?? "")}, ${signed(m.wouldBe.resultR ?? 0)} R${m.wouldBe.closedAtTsi ? ` · ${m.wouldBe.closedAtTsi}` : ""}`
                      : `sürüyor, teminata göre ${percent(m.wouldBe.roiPercent, 1)}`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  );
}

export function StatsView({ p }: { p: MarketPerformance | null }) {
  if (!p || !p.n)
    return (
      <Card title="İstatistik">
        <EmptyState title={TEXT.noStatsTitle} description={TEXT.noStatsText} />
      </Card>
    );
  return (
    <div className="stack-lg">
      <div className="market-stats">
        <Stat label="Başarı oranı" value={percent(100 * (p.winRate ?? 0), 1)} hint={`${p.won} başarılı, ${p.lost} başarısız`} />
        <Stat label="İşlem başı ortalama" value={`${signed(p.averageR ?? 0)} R`} />
        <Stat label="Kâr faktörü" value={p.profitFactor === null ? "–" : plain(p.profitFactor, 2)} />
        <Stat label="En uzun kayıp serisi" value={p.longestLosingStreak ?? 0} />
      </div>
      <div className="grid grid-2">
        <Groups title="Hangi kural nasıl gitti" groups={p.byRule} name={rule} />
        <Groups title="Nasıl kapandı" groups={p.byExit} name={zone} />
      </div>
      <Groups title="Türe göre" groups={p.byKind} name={kindName} />
    </div>
  );
}

function Groups({ title, groups, name }: { title: string; groups: Record<string, MarketGroup>; name: (key: string) => string }) {
  const rows = Object.entries(groups ?? {});
  return (
    <Card title={title}>
      {!rows.length ? (
        <p className="text-secondary text-sm">Kayıt yok.</p>
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th />
                <th className="num">İşlem</th>
                <th className="num">Başarılı</th>
                <th className="num">Başarısız</th>
                <th className="num">Ortalama R</th>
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

// the same replay split by setup (keys "setup v1", "setup H", ...)
function SetupResults({ part }: { part: Record<string, unknown> }) {
  const rows = Object.entries(part)
    .filter(([k]) => k.startsWith("setup "))
    .map(([k, v]) => [k.slice(6), v as MarketStats] as const)
    .filter(([, s]) => s.n > 0);
  if (!rows.length) return null;
  return (
    <Card title="Kuruluma göre" subtitle="Aynı test, kurulum kurulum. R = stopta kaybedilen paraya göre sonuç.">
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Kurulum</th>
              <th className="num">İşlem</th>
              <th className="num">Başarı</th>
              <th className="num">Ortalama R</th>
              <th className="num">Kâr faktörü</th>
              <th className="num">En uzun kayıp serisi</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([name, s]) => (
              <tr key={name}>
                <td>{setupName(name)}</td>
                <td className="num">{s.n}</td>
                <td className="num">{s.winRate === undefined ? "–" : percent(100 * s.winRate, 1)}</td>
                <td className={`num ${textTone(s.averageR)}`}>{s.averageR === undefined ? "–" : signed(s.averageR)}</td>
                <td className="num">{s.profitFactor === undefined || s.profitFactor === null ? "–" : plain(s.profitFactor, 2)}</td>
                <td className="num">{s.longestLosingStreak ?? "–"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

// the last year replayed with the live rules (and, when stored, the same run with shuffled entries)
export function BacktestView({ backtest, onOpen }: { backtest: MarketBacktest | null; onOpen: OpenTrade }) {
  if (!backtest)
    return (
      <Card title="Geçen yılın testi">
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
      <Card
        title="Geçen yılın testi"
        subtitle={`Aynı algoritma ${day(backtest.from)}${until ? ` – ${day(until)}` : ""} arasında 1.000 $ kasayla yeniden oynatıldı${
          backtest.iq !== undefined ? ` (IQ ${backtest.iq})` : ""
        }.${control ? " Karşılaştırma: aynı koşullarda rastgele girişler." : ""}`}
      >
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Varlık</th>
                <th className="num">İşlem</th>
                <th className="num">Başarı</th>
                <th className="num">Ortalama R</th>
                <th className="num">Kâr faktörü</th>
                <th className="num">Kasa</th>
                <th className="num">En derin düşüş</th>
                {control ? <th className="num">Rastgele giriş</th> : null}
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
      {assets.length === 1 ? <SetupResults part={backtest.real[assets[0]]} /> : null}
      <Card title="Testteki işlemler" subtitle="Satıra tıkla: plan, kâr hedefleri, stop ve yorum.">
        <TradeTable trades={backtest.trades} onOpen={onOpen} emptyTitle="İşlem yok" emptyText="Bu testte işlem açılmadı." />
      </Card>
    </div>
  );
}
