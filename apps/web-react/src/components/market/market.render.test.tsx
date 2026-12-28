import { renderToString as renderRaw } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { MarketBacktest, MarketOverview, MarketTradeDetail } from "../../types/market";
import { AccountStats, BacktestView, Overview, StatsView, TradeTable } from "./MarketView";
import { TradeBody } from "./TradeDrawer";

// server render without the <!-- --> markers React puts between adjacent text nodes
const renderToString = (node: Parameters<typeof renderRaw>[0]) => renderRaw(node).replace(/<!-- -->/g, "");

const account = { iqScore: 87, startBalance: 1000, balance: 1000, openPnlUsd: 0, equity: 1000, percent: 0, openTrades: 0, won: 0, lost: 0, closedTrades: 0, missed: 0 };

const trade: MarketTradeDetail = {
  id: "year-1", asset: "BTC", direction: "LONG", kind: "SCALP", status: "CLOSED",
  openedAtTsi: "19.11.2026 23:30", closedAtTsi: "20.11.2026 00:30", durationHours: 1,
  entry: 61897.91, leverage: 25, stop: 61699.22, stopPercent: 0.321, stopNow: 61699.22,
  steps: [{ zone: "HALF_AT_SCALP_TP", price: 63080.35, units: 50 }, { zone: "TP1", price: 63292.9, units: 50 }],
  unitsLeft: 0, marginUsd: 15.48, notionalUsd: 387.04, balanceBefore: 703.72, balanceAfter: 702.09,
  takeProfits: [], stopped: { zone: "STOP", price: 61699.22, units: 100, atTsi: "20.11.2026 00:30", pnlUsd: -1.44 },
  exitReason: "STOP", pnlUsd: -1.63, roiPercent: -10.5, resultR: -1.312, openPnlUsd: 0,
  maxProfit: { percent: 0.7, roiPercent: 17.5 }, maxLoss: { percent: -0.32 }, score: 32.5, triggerFrame: "15m",
  categories: { Elliott: { points: 14.76, frame: "6h", rule: "Elliott|12345 sonu|3. dalga uzayan" } },
  confirmations: { "1h": ["SFP|Tek mum|"] },
  analysis: { standard: "Standart yorum metni.", trader: "Trader yorum metni." },
};

describe("4.4 market view", () => {
  it("names the rules with the neutral names the service sends", () => {
    const group = { n: 2, won: 1, lost: 1, averageR: 0.4 };
    const html = renderToString(
      <StatsView
        p={{
          n: 2, won: 1, lost: 1, winRate: 0.5, averageR: 0.4, profitFactor: 1.8, longestLosingStreak: 1, byKind: {}, byExit: {},
          byRule: { "Haftalık seviye|Haftalık seviyeden dönüş|": group, "Fibonacci|Fibonacci geri çekilmesi|": group },
        }}
      />
    );
    expect(html).toContain("<td>Haftalık seviyeden dönüş</td>");
    expect(html).toContain("<td>Fibonacci geri çekilmesi</td>");
  });

  it("lists where each trade takes profit, with a tick on the targets already taken", () => {
    const open: MarketTradeDetail = {
      ...trade, id: "t2", status: "PARTIAL", closedAtTsi: null, stopped: null, exitReason: null,
      steps: [{ zone: "TP_1.5R", price: 61000, units: 30 }, { zone: "TP_3R", price: 60000, units: 70 }, { zone: "TIME_LIMIT", price: 0, units: 0 }],
      takeProfits: [{ zone: "TP_1.5R", price: 61000, units: 30, atTsi: "20.11.2026 01:00", pnlUsd: 6.8 }],
    };
    const html = renderToString(<TradeTable trades={[open]} onOpen={() => {}} />);
    expect(html).toMatch(/Stop \(ilk → şimdi\)<\/th><th>Kâr hedefleri<\/th>/);
    expect(html).toContain("61.000,00 · 1,5R · %30 ✓</span>");
    expect(html).toContain("60.000,00 · 3R · %70</span>");
    expect(html).not.toContain("Süre sınırı");
    const none = renderToString(<TradeTable trades={[{ ...open, steps: [] }]} onOpen={() => {}} />);
    expect(none).toContain("<td>–</td>");
    expect(none).not.toContain("market-target");
  });

  it("shows the empty state, not an error, when the engine has no trades yet", () => {
    const empty: MarketOverview = { account, view: [], setups: [], trades: [], performance: null };
    const html = renderToString(
      <>
        <AccountStats account={empty.account} />
        <Overview data={empty} plan={null} onOpen={() => {}} />
        <StatsView p={null} />
      </>
    );
    expect(html).toContain("Sanal kasa (şu an)");
    expect(html).toContain("Toplam kâr / zarar");
    expect(html).toContain("1.000,00 $");
    expect(html).toContain("Henüz plan yok");
    expect(html).toContain("Henüz kapanan işlem yok");
    expect(html).not.toContain("tavsiyesi değildir");
    expect(html).not.toContain("Örnek veri");
  });

  it("never shows the missed signals (they are for the team only)", () => {
    const html = renderToString(<AccountStats account={{ ...account, missed: 1 }} />);
    expect(html).not.toContain("Kaçırılan");
  });

  it("shows the account, the IQ with its 1R ceiling, the risk per trade (no setup names) and each trade with its money and levels", () => {
    const live = { ...account, iqScore: 50, maxRiskPercent: 2, maxRiskUsd: 20, equity: 1012.5, balance: 1005, openPnlUsd: 7.5, pnlUsd: 12.5, percent: 1.25, openTrades: 1 };
    const open: MarketTradeDetail = {
      ...trade, id: "t1", status: "PARTIAL", setup: "H", direction: "SHORT", closedAtTsi: null, balanceAfter: null, stopNow: 61897.91, unitsLeft: 70,
      steps: [{ zone: "TP_1.5R", price: 61000, units: 30 }, { zone: "TIME_LIMIT", price: 0, units: 0 }],
      takeProfits: [{ zone: "TP_1.5R", price: 61000, units: 30, atTsi: "20.11.2026 01:00", pnlUsd: 6.8 }], stopped: null, exitReason: null,
      sizing: { iq: 50, maxRiskPercent: 2, maxRiskUsd: 20, riskPercent: 1.52, riskUsd: 15.2 },
    };
    const data: MarketOverview = {
      account: live, view: [], trades: [open], performance: null,
      setups: [
        { setup: "v1", text: "15m short", riskPercent: 1.52, riskUsd: 15.39, mostRiskPercent: 2, mostRiskUsd: 20.25 },
        { setup: "H", text: "1h short", riskPercent: 1.8, riskUsd: 18.23, mostRiskPercent: 2, mostRiskUsd: 20.25 },
      ],
    };
    const html = renderToString(
      <>
        <AccountStats account={live} />
        <Overview data={data} plan={null} onOpen={() => {}} />
      </>
    );
    expect(html).toContain("1.012,50 $");
    expect(html).toContain("+12,50 $");
    expect(html).toContain("+1,25 %");
    expect(html).toContain("tek işlemde en çok %2,00 = 20,00 $ (1R)");
    expect(html).toContain("Finansal IQ ve işlem başı risk (1R)");
    expect(html).toContain("Bir işlemin riski (1R)");
    expect(html).toContain("%1,52 – %1,80");
    expect(html).toContain("15,39 $ – 18,23 $");
    expect(html).toContain("Güçlü sinyalde en çok");
    expect(html).toContain("20,25 $");
    for (const internal of ["v1", "15m short", "1h short", "Kurulum", "M2", "M1"]) expect(html).not.toContain(internal);
    expect(html).toContain("15,20 $");
    expect(html).toContain("15,48 $");
    expect(html).toContain("387,04 $");
    expect(html).toContain("Kâr 1,5R");
    expect(html).toContain("61.699,22 → 61.897,91");
    const body = renderToString(<TradeBody t={open} />);
    expect(body).toContain("1R (stopta kayıp)");
    expect(body).toContain("alındı · 20.11.2026 01:00");
    expect(body).not.toContain("Süre sınırı");
  });

  it("lists the backtest per asset next to the shuffled control, and its trades", () => {
    const stats = { n: 111, won: 38, lost: 73, winRate: 0.342, averageR: -0.26, profitFactor: 0.62 };
    const backtest: MarketBacktest = {
      from: 1764027900,
      to: { BTC: 1795563900 },
      real: { BTC: { all: stats, account: { start: 1000, end: 842.49, percent: -15.8, maxDrawdownPercent: 16.7 } } },
      control: { BTC: { all: stats, account: { start: 1000, end: 919.02, percent: -8.1 } } },
      curve: [],
      trades: [trade],
    };
    const html = renderToString(<BacktestView backtest={backtest} onOpen={() => {}} />);
    expect(html).toContain("Bitcoin");
    expect(html).toContain("%34,2");
    expect(html).toContain("−15,8 %");
    expect(html).toContain("−8,1 %");
    expect(html).toContain("19.11.2026 23:30");
    expect(renderToString(<BacktestView backtest={null} onOpen={() => {}} />)).toContain("Geçmiş test yok");
    const algo: MarketBacktest = {
      ...backtest, control: {}, iq: 50,
      real: { BTC: { all: stats, account: { start: 1000, end: 1832.67, percent: 83.3, maxDrawdownPercent: 6.8 }, "setup H": { n: 20, winRate: 0.6, averageR: 0.669, profitFactor: 2.6, longestLosingStreak: 2 } } },
    };
    const page = renderToString(<BacktestView backtest={algo} onOpen={() => {}} />);
    expect(page).toContain("(IQ 50)");
    expect(page).toContain("1.833 $ · +83,3 %");
    expect(page).not.toContain("Kuruluma göre");
    expect(page).not.toContain("setup H");
    expect(page).not.toContain("Rastgele giriş");
  });

  it("shows a trade's plan, fills, score bars, analysis and confirmations", () => {
    const html = renderToString(<TradeBody t={trade} />);
    expect(html).toContain("Plan ve gerçekleşen");
    expect(html).toContain("Yarı kâr (Scalp TP)");
    expect(html).toContain("−1,63 $");
    expect(html).toContain("12345 sonu (3. dalga uzayan)");
    expect(html).toContain("Standart yorum metni.");
    expect(html).toContain("SFP: Tek mum");
  });
});
