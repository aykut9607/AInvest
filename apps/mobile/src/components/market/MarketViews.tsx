import { Pressable, StyleSheet, Text, View } from "react-native";
import type {
  MarketAccount,
  MarketBacktest,
  MarketGroup,
  MarketMissed,
  MarketOverview,
  MarketPerformance,
  MarketPlan,
  MarketSetup,
  MarketTrade,
  MarketViewItem,
} from "../../api/marketApi";
import { colors, spacing } from "../../theme";
import Card from "../Card";
import { toneOf, useMarket } from "./format";
import {
  BalanceChart,
  Badge,
  DirectionBadge,
  Empty,
  KeyValue,
  Muted,
  Stat,
  StatGrid,
  Table,
  toneColor,
  type Cell,
  styles as ui,
} from "./parts";

// The 4.4 views, ported from the web (components/market/MarketView.tsx). Presentational only: the screen loads the data.
// The algorithm's internal setup names are never shown.

export type OpenTrade = (id: string) => void;

export function AccountStats({ account }: { account: MarketAccount | null }) {
  const { m, f } = useMarket();
  if (!account)
    return (
      <View style={styles.noAccount}>
        <Muted>{m.noAccount}</Muted>
      </View>
    );
  const total = account.pnlUsd ?? account.equity - account.startBalance;
  return (
    <StatGrid>
      <Stat label={m.equity} value={f.usd(account.equity)} hint={m.equityHint(f.usd(account.startBalance, 0))} />
      <Stat label={m.totalPnl} value={f.signedUsd(total)} tone={toneOf(total)} hint={f.signedPercent(account.percent, 2)} />
      <Stat
        label={m.realized}
        value={f.usd(account.balance)}
        hint={account.openTrades ? m.realizedOpen(f.signedUsd(account.openPnlUsd)) : m.noOpenTrade}
      />
      <Stat
        label={m.winLoss}
        value={`${account.won} / ${account.lost}`}
        hint={
          account.closedTrades
            ? m.winLossHint(f.percent((100 * account.won) / account.closedTrades, 1), account.openTrades)
            : m.winLossNone(account.openTrades)
        }
      />
      <Stat
        label={m.iq}
        value={account.iqScore}
        hint={account.maxRiskPercent !== undefined ? m.iqHint(f.percent(account.maxRiskPercent, 2), f.usd(account.maxRiskUsd ?? 0)) : undefined}
      />
      {/* a missed signal is rare (restart, deploy, data outage): shown only when there is one */}
      {account.missed > 0 ? <Stat label={m.missed} value={account.missed} hint={m.missedHint} /> : null}
    </StatGrid>
  );
}

export function Overview({ data, plan, onOpen }: { data: MarketOverview; plan: MarketPlan | null; onOpen: OpenTrade }) {
  const { m } = useMarket();
  const opened = data.trades.filter((t) => t.status !== "CLOSED");
  return (
    <View>
      <Card title={m.openTrades}>
        {opened.length ? <Muted>{m.tapHint}</Muted> : null}
        <TradeRows
          trades={opened}
          onOpen={onOpen}
          emptyTitle={data.trades.length ? m.noOpenTitle : m.noPlanTitle}
          emptyText={data.trades.length ? m.noOpenText : m.noPlanText}
        />
      </Card>
      {data.view.length ? (
        data.view.map((v) => <EngineCard key={v.asset} v={v} />)
      ) : (
        <Card>
          <Empty title={m.noEngineTitle} text={m.noEngineText} />
        </Card>
      )}
      {data.account && data.setups.length ? <RiskCard account={data.account} setups={data.setups} /> : null}
      {plan ? <PlanSizes plan={plan} account={data.account} /> : null}
    </View>
  );
}

function EngineCard({ v }: { v: MarketViewItem }) {
  const { m, f } = useMarket();
  const trigger = v.scan?.triggers?.[0] ?? null;
  const last = v.scan?.last;
  return (
    <Card title={m.engine(f.asset(v.asset))}>
      <Muted>{v.scannedAt ? m.lastScan(f.dateTime(v.scannedAt)) : m.notScanned}</Muted>
      <View style={styles.gapTop}>
        {v.scan?.problem ? <Text style={[ui.body, { color: colors.danger }]}>{m.dataProblem(v.scan.problem)}</Text> : null}
        {last ? (
          <>
            <KeyValue label={m.lastClose} value={f.price(last.close)} />
            <KeyValue label={m.rsi} value={f.plain(last.rsi)} />
          </>
        ) : null}
        {trigger ? (
          <View style={styles.cluster}>
            <Badge tone="info">{m.signalNow}</Badge>
            <DirectionBadge direction={trigger.direction} />
            <Text style={ui.muted}>{m.entryAt(f.price(trigger.price))}</Text>
          </View>
        ) : v.scan ? (
          <Text style={ui.body}>{m.noSignal}</Text>
        ) : null}
      </View>
    </Card>
  );
}

function RiskCard({ account, setups }: { account: MarketAccount; setups: MarketSetup[] }) {
  const { m, f } = useMarket();
  return (
    <Card title={m.riskTitle}>
      <Muted>{m.riskSubtitle(account.iqScore, f.percent(account.maxRiskPercent ?? 0, 2), f.usd(account.maxRiskUsd ?? 0))}</Muted>
      <RiskSummary setups={setups} />
    </Card>
  );
}

const span = (low: string, high: string) => (low === high ? low : `${low} – ${high}`);

// how much a trade may lose (a range over the internal setups) and the most a strong signal may take
function RiskSummary({ setups }: { setups: MarketSetup[] }) {
  const { m, f } = useMarket();
  if (!setups.length) return null;
  const normal = setups.map((s) => s.riskPercent);
  const normalUsd = setups.map((s) => s.riskUsd);
  const most = setups.reduce((a, s) => (s.mostRiskPercent > a.mostRiskPercent ? s : a));
  return (
    <View style={styles.gapTop}>
      <StatGrid>
        <Stat
          label={m.riskOne}
          value={span(f.percent(Math.min(...normal), 2), f.percent(Math.max(...normal), 2))}
          hint={span(f.usd(Math.min(...normalUsd)), f.usd(Math.max(...normalUsd)))}
        />
        <Stat label={m.riskMost} value={f.percent(most.mostRiskPercent, 2)} hint={f.usd(most.mostRiskUsd)} />
      </StatGrid>
      <Muted>{m.riskNote}</Muted>
    </View>
  );
}

// the open trades sized for this user's IQ
function PlanSizes({ plan, account }: { plan: MarketPlan; account: MarketAccount | null }) {
  const { m, f } = useMarket();
  const same = account?.iqScore === plan.iqScore;
  // the same IQ as the virtual account and nothing open: the risk card already says it all
  if (same && !plan.items.length) return null;
  return (
    <Card title={m.yourIq}>
      <Muted>{m.yourIqSubtitle(plan.iqScore, f.percent(plan.maxRiskPercent ?? 0, 2), same)}</Muted>
      {plan.items.map((t) => (
        <View key={t.id} style={styles.planItem}>
          <View style={styles.cluster}>
            <DirectionBadge direction={t.direction} />
            <Text style={ui.body}>
              {m.entry} {f.price(t.entry)}
            </Text>
          </View>
          <KeyValue label={m.margin} value={m.ofBalance(f.percent(t.size.marginPercent, 2))} />
          <KeyValue label={m.leverage} value={`${t.size.leverage}x`} />
          <KeyValue label={m.position} value={m.ofBalance(f.percent(t.size.notionalPercent, 1))} />
          <KeyValue label={m.risk1R} value={`${f.percent(t.size.riskPercent, 2)} · ${f.usd(10 * t.size.riskPercent)}`} />
        </View>
      ))}
      {plan.setups.length && !same ? <RiskSummary setups={plan.setups} /> : null}
    </Card>
  );
}

// the trades as tappable rows (a phone has no room for the web's 14 columns; the rest is in the detail)
export function TradeRows({
  trades,
  onOpen,
  emptyTitle,
  emptyText,
}: {
  trades: MarketTrade[];
  onOpen: OpenTrade;
  emptyTitle: string;
  emptyText?: string;
}) {
  const { m, f } = useMarket();
  if (!trades.length) return <Empty title={emptyTitle} text={emptyText} />;
  return (
    <View>
      {trades.map((t) => {
        const result = t.pnlUsd + t.openPnlUsd;
        const targets = t.steps.filter((s) => s.units > 0 && s.price > 0);
        const stopMoved = t.status !== "CLOSED" && t.stopNow !== t.stop;
        const status =
          t.status === "CLOSED" ? f.zone(t.exitReason ?? "") : t.status === "PARTIAL" ? m.partial(f.percent(t.unitsLeft)) : m.open;
        return (
          <Pressable
            key={t.id}
            onPress={() => onOpen(t.id)}
            style={({ pressed }) => [styles.row, pressed && styles.rowPressed]}
            accessibilityRole="button"
            accessibilityLabel={`${t.direction} ${t.openedAtTsi}`}
          >
            <View style={styles.rowTop}>
              <View style={styles.cluster}>
                <DirectionBadge direction={t.direction} />
                <Text style={ui.muted}>{t.openedAtTsi}</Text>
              </View>
              <Text style={[styles.result, { color: toneColor(toneOf(result)) }]}>
                {f.signedUsd(result)}
                {t.resultR !== null ? `  ${f.signed(t.resultR)} R` : ""}
              </Text>
            </View>
            <Text style={ui.body}>{status}</Text>
            <Text style={ui.muted}>
              {m.entry} {f.price(t.entry)} · {m.stop} {f.price(t.stop)}
              {stopMoved ? ` → ${f.price(t.stopNow)}` : ""} · {t.leverage}x
              {t.sizing?.riskUsd !== undefined ? ` · ${m.oneR} ${f.usd(t.sizing.riskUsd)}` : ""}
            </Text>
            {targets.length ? (
              <Text style={ui.muted}>
                {m.targetsTitle}:{" "}
                {targets
                  .map((s) => {
                    const hit = t.takeProfits.some((x) => x.zone === s.zone);
                    return `${f.target(s.zone)} ${f.price(s.price)} (${f.percent(s.units)})${hit ? " ✓" : ""}`;
                  })
                  .join(" · ")}
              </Text>
            ) : null}
            <Text style={ui.muted}>
              {m.margin} {f.usd(t.marginUsd)} · {m.position} {f.usd(t.notionalUsd)}
              {t.balanceAfter !== null ? ` · ${m.balanceAfter} ${f.usd(t.balanceAfter)}` : ""}
              {t.status !== "CLOSED" && t.openPnlUsd ? ` · ${m.inclOpen}` : ""}
            </Text>
            {t.takeProfits.length ? (
              <Text style={ui.muted}>
                {m.takenAt}: {t.takeProfits.map((x) => f.zone(x.zone)).join(", ")}
              </Text>
            ) : null}
          </Pressable>
        );
      })}
    </View>
  );
}

export function MissedList({ items }: { items: MarketMissed[] }) {
  const { m, f } = useMarket();
  return (
    <Card title={m.missedTitle}>
      <Muted>{m.missedSubtitle}</Muted>
      {items.map((x) => (
        <View key={x.id} style={styles.row}>
          <View style={styles.cluster}>
            <DirectionBadge direction={x.direction} />
            <Text style={ui.muted}>{x.atTsi}</Text>
          </View>
          <Text style={ui.muted}>
            {m.entry} {f.price(x.entry)} · {m.stop} {f.price(x.stop)} · {x.leverage}x
          </Text>
          <Text style={[ui.body, { color: toneColor(toneOf(x.wouldBe.resultR)) }]}>
            {x.wouldBe.status === "CLOSED"
              ? m.wouldClosed(f.zone(x.wouldBe.exitReason ?? ""), f.signed(x.wouldBe.resultR ?? 0), x.wouldBe.closedAtTsi)
              : m.wouldOpen(f.percent(x.wouldBe.roiPercent, 1))}
          </Text>
        </View>
      ))}
    </Card>
  );
}

export function StatsView({ p }: { p: MarketPerformance | null }) {
  const { m, f } = useMarket();
  if (!p || !p.n)
    return (
      <Card>
        <Empty title={m.noStatsTitle} text={m.noStatsText} />
      </Card>
    );
  return (
    <View>
      <StatGrid>
        <Stat label={m.winRate} value={f.percent(100 * (p.winRate ?? 0), 1)} hint={m.winRateHint(p.won, p.lost)} />
        <Stat label={m.averageR} value={`${f.signed(p.averageR ?? 0)} R`} tone={toneOf(p.averageR)} />
        <Stat label={m.profitFactor} value={p.profitFactor === null ? m.dash : f.plain(p.profitFactor, 2)} />
        <Stat label={m.losingStreak} value={p.longestLosingStreak ?? 0} />
      </StatGrid>
      <Groups title={m.byRule} groups={p.byRule} name={f.rule} />
      <Groups title={m.byExit} groups={p.byExit} name={f.zone} />
      <Groups title={m.byKind} groups={p.byKind} name={f.kind} />
    </View>
  );
}

function Groups({ title, groups, name }: { title: string; groups: Record<string, MarketGroup>; name: (key: string) => string }) {
  const { m, f } = useMarket();
  const rows = Object.entries(groups ?? {});
  return (
    <Card title={title}>
      {!rows.length ? (
        <Muted>{m.noRows}</Muted>
      ) : (
        rows.map(([k, g]) => (
          <View key={k} style={styles.groupRow}>
            <View style={ui.flex}>
              <Text style={ui.body}>{name(k)}</Text>
              <Text style={ui.muted}>{m.groupLine(g.n, g.won, g.lost)}</Text>
            </View>
            <Text style={[styles.result, { color: toneColor(g.averageR > 0 ? "good" : "bad") }]}>{f.signed(g.averageR)} R</Text>
          </View>
        ))
      )}
    </Card>
  );
}

const BACKTEST_ORDER = ["BTC", "GOLD", "SPX", "ALL"];

// the last year replayed with the live rules (and, when stored, the same run with shuffled entries)
export function BacktestView({ backtest, onOpen, title }: { backtest: MarketBacktest | null; onOpen: OpenTrade; title?: string }) {
  const { m, f } = useMarket();
  if (!backtest)
    return (
      <Card>
        <Empty title={m.noBacktestTitle} text={m.noBacktestText} />
      </Card>
    );
  const assets = [
    ...BACKTEST_ORDER.filter((a) => backtest.real[a]),
    ...Object.keys(backtest.real).filter((a) => !BACKTEST_ORDER.includes(a)),
  ];
  const until = Math.max(0, ...Object.values(backtest.to));
  const control = Object.keys(backtest.control).length > 0;
  const common = backtest.real.ALL?.account ?? (assets.length === 1 ? backtest.real[assets[0]].account : undefined);
  // the balance first: on a phone the columns after the third need a side scroll
  const headers = ["", m.account, m.drawdown, m.trades, m.winShort, m.averageRShort, m.profitFactor];
  if (control) headers.push(m.randomEntry);
  return (
    <View>
      {backtest.byIq && backtest.byIq.length > 1 ? (
        <Card title={m.byIqTitle}>
          <Muted>{m.byIqText}</Muted>
          {/* the trades and the win rate are the same in every row, so they go in one line and the balance fits a
              phone without the side scroll that used to hide it */}
          <Muted>
            {m.byIqTrades(
              backtest.byIq[0].trades,
              backtest.byIq[0].winRate === undefined ? m.dash : f.percent(100 * backtest.byIq[0].winRate, 1)
            )}
          </Muted>
          <Table
            headers={["IQ", m.riskShort, m.account, m.gainShort, m.drawdownShort]}
            width={68}
            firstWidth={64}
            rows={backtest.byIq.map((r) => [
              { text: `IQ ${r.iq}`, bold: true },
              f.percent(r.riskPercent, 1),
              { text: f.usd(r.end, 0), tone: toneOf(r.percent), bold: true },
              { text: f.signedPercent(r.percent), tone: toneOf(r.percent) },
              r.maxDrawdownPercent === undefined ? m.dash : f.percent(r.maxDrawdownPercent, 1),
            ])}
          />
        </Card>
      ) : null}
      <Card title={title ?? m.tabs.backtest}>
        <Muted>{m.backtestSubtitle(f.day(backtest.from), until ? f.day(until) : null, backtest.iq, control)}</Muted>
        <Table
          headers={headers}
          width={112}
          firstWidth={96}
          rows={assets.map((a) => {
            const r = backtest.real[a];
            const c = backtest.control[a];
            const row: (string | Cell)[] = [
              { text: f.asset(a), bold: true },
              { text: `${f.usd(r.account.end, 0)} · ${f.signedPercent(r.account.percent)}`, tone: toneOf(r.account.percent) },
              r.account.maxDrawdownPercent === undefined ? m.dash : f.percent(r.account.maxDrawdownPercent, 1),
              String(r.all.n),
              r.all.winRate === undefined ? m.dash : f.percent(100 * r.all.winRate, 1),
              r.all.averageR === undefined ? m.dash : f.signed(r.all.averageR),
              r.all.profitFactor === undefined || r.all.profitFactor === null ? m.dash : f.plain(r.all.profitFactor, 2),
            ];
            if (control) row.push(c ? f.signedPercent(c.account.percent) : m.dash);
            return row;
          })}
        />
        {common ? <BalanceChart points={backtest.curve} start={common.start} /> : null}
      </Card>
      <Card title={m.backtestTrades}>
        {backtest.trades.length ? <Muted>{m.tapHint}</Muted> : null}
        <TradeRows trades={backtest.trades} onOpen={onOpen} emptyTitle={m.noTradesTitle} emptyText={m.noBacktestTrades} />
      </Card>
    </View>
  );
}

const styles = StyleSheet.create({
  gapTop: { marginTop: spacing.sm, gap: spacing.xs },
  noAccount: { marginBottom: spacing.md },
  cluster: { flexDirection: "row", alignItems: "center", flexWrap: "wrap", gap: spacing.sm },
  row: { paddingVertical: spacing.md, borderBottomWidth: 1, borderBottomColor: colors.track, gap: 3 },
  rowPressed: { backgroundColor: colors.background },
  rowTop: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.sm },
  result: { fontSize: 14, fontWeight: "700" },
  planItem: { marginTop: spacing.md, paddingTop: spacing.sm, borderTopWidth: 1, borderTopColor: colors.track, gap: 2 },
  groupRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.track,
  },
});
