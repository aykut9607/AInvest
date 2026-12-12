import { useCallback, useEffect, useRef, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import {
  getMarketBacktest,
  getMarketOverview,
  getMarketPlan,
  type MarketBacktest,
  type MarketOverview,
  type MarketPlan,
  type TradeSource,
} from "../api/marketApi";
import Card from "../components/Card";
import { useMarket } from "../components/market/format";
import { AccountStats, BacktestView, MissedList, Overview, StatsView, TradeRows } from "../components/market/MarketViews";
import { NewsResearchCard } from "../components/market/NewsResearch";
import { ErrorBox, Loading, Muted, Segmented } from "../components/market/parts";
import TradeDetail from "../components/market/TradeDetail";
import { colors, spacing } from "../theme";
import type { AuthSession } from "../types";

interface Props {
  session: AuthSession;
}

type MarketTab = "overview" | "trades" | "missed" | "stats" | "backtest" | "backtest3" | "research";

// 4.4 "AInvest önerisi": the Portfolio Service's rule-based engine and its virtual trades (no order is ever sent).
// Mirrors the web's SignalsPage. The engine runs on the server only, so locally every list is empty.
export default function MarketScreen({ session }: Props) {
  const { m, error } = useMarket();
  const [overview, setOverview] = useState<MarketOverview | null>(null);
  const [plan, setPlan] = useState<MarketPlan | null>(null);
  const [loading, setLoading] = useState(true);
  const [failure, setFailure] = useState<unknown>(null);
  const [tab, setTab] = useState<MarketTab>("overview");
  const [open, setOpen] = useState<{ id: string; source: TradeSource } | null>(null);
  // the last call wins: a slow answer to an older refresh must not overwrite a newer one
  const call = useRef(0);

  const load = useCallback(async () => {
    const id = ++call.current;
    setLoading(true);
    setFailure(null);
    try {
      const [data, sized] = await Promise.all([
        getMarketOverview(),
        // the per-user sizing is optional: without an IQ result the screen still shows the shared view
        getMarketPlan(session.userId).catch(() => null),
      ]);
      if (id !== call.current) return;
      setOverview(data);
      setPlan(sized);
    } catch (err) {
      if (id === call.current) setFailure(err);
    } finally {
      if (id === call.current) setLoading(false);
    }
  }, [session.userId]);

  useEffect(() => {
    load();
    return () => {
      // ignore answers that arrive after the screen is gone
      call.current++;
    };
  }, [load]);

  const data = overview;
  // the engine runs 24/7, so the missed tab only appears when a signal was actually missed
  const hasMissed = (data?.missed.length ?? 0) > 0;
  const shown: MarketTab = tab === "missed" && !hasMissed ? "overview" : tab;
  const openLive = (id: string) => setOpen({ id, source: "live" });

  return (
    <View style={styles.flex}>
      <ScrollView
        contentContainerStyle={styles.container}
        refreshControl={<RefreshControl refreshing={loading && data !== null} onRefresh={load} colors={[colors.primary]} />}
      >
        <Text style={styles.title}>{m.title}</Text>
        <Muted>{m.description}</Muted>
        <View style={styles.gap} />

        {loading && data === null ? <Loading label={m.loading} /> : null}
        {failure ? <ErrorBox text={error(failure)} retry={m.retry} onRetry={load} /> : null}

        {data ? (
          <>
            <AccountStats account={data.account} />
            <Segmented<MarketTab>
              tabs={[
                { id: "overview", label: m.tabs.overview },
                { id: "trades", label: m.tabs.trades, count: data.trades.length },
                ...(hasMissed ? [{ id: "missed" as const, label: m.tabs.missed, count: data.missed.length }] : []),
                { id: "stats", label: m.tabs.stats },
                { id: "backtest", label: m.tabs.backtest },
                { id: "backtest3", label: m.tabs.backtest3 },
                { id: "research", label: m.tabs.research },
              ]}
              value={shown}
              onChange={setTab}
            />
            {shown === "overview" ? <Overview data={data} plan={plan} onOpen={openLive} /> : null}
            {shown === "trades" ? (
              <Card title={m.ledger}>
                {data.trades.length ? <Muted>{m.ledgerHint}</Muted> : null}
                <TradeRows trades={data.trades} onOpen={openLive} emptyTitle={m.noPlanTitle} emptyText={m.noPlanText} />
              </Card>
            ) : null}
            {shown === "missed" ? <MissedList items={data.missed} /> : null}
            {shown === "stats" ? <StatsView p={data.performance} /> : null}
            {shown === "backtest" ? <BacktestTab years={1} onOpen={(id) => setOpen({ id, source: "backtest" })} /> : null}
            {shown === "backtest3" ? <BacktestTab years={3} onOpen={(id) => setOpen({ id, source: "backtest" })} /> : null}
            {/* the study is requested only after "Çalışmayı aç" inside the card */}
            {shown === "research" ? <NewsResearchCard /> : null}
          </>
        ) : null}
      </ScrollView>

      {open ? <TradeDetail id={open.id} source={open.source} onClose={() => setOpen(null)} /> : null}
    </View>
  );
}

// loaded the first time the tab is opened
function BacktestTab({ years, onOpen }: { years: 1 | 3; onOpen: (id: string) => void }) {
  const { m, error } = useMarket();
  const [backtest, setBacktest] = useState<MarketBacktest | null | undefined>(undefined);
  const [failure, setFailure] = useState<unknown>(null);

  const load = useCallback(() => {
    let alive = true;
    setBacktest(undefined);
    setFailure(null);
    getMarketBacktest(years)
      .then((b) => alive && setBacktest(b))
      .catch((err) => alive && setFailure(err));
    return () => {
      alive = false;
    };
  }, [years]);

  useEffect(load, [load]);

  if (failure) return <ErrorBox text={error(failure)} retry={m.retry} onRetry={load} />;
  if (backtest === undefined) return <Loading label={m.backtestLoading} />;
  return <BacktestView backtest={backtest} onOpen={onOpen} title={years === 3 ? m.tabs.backtest3 : m.tabs.backtest} />;
}

const styles = StyleSheet.create({
  flex: { flex: 1, backgroundColor: colors.background },
  container: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  title: { fontSize: 22, fontWeight: "700", color: colors.text, marginBottom: spacing.xs },
  gap: { height: spacing.lg },
});
