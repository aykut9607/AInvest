import { useCallback, useEffect, useState } from "react";
import { Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { getMarketTrade, type MarketTradeDetail, type TradeSource } from "../../api/marketApi";
import { colors, spacing } from "../../theme";
import { toneOf, useMarket } from "./format";
import { Empty, ErrorBox, Heading, KeyValue, Loading, Muted, Segmented, Stat, StatGrid, styles as ui } from "./parts";

// one virtual (or backtest) trade: result, plan and fills, profit targets, why it opened and the comment
export default function TradeDetail({ id, source, onClose }: { id: string; source: TradeSource; onClose: () => void }) {
  const { m, f, error } = useMarket();
  const [trade, setTrade] = useState<MarketTradeDetail | null | undefined>(undefined);
  const [failure, setFailure] = useState<unknown>(null);

  const load = useCallback(() => {
    let alive = true;
    setTrade(undefined);
    setFailure(null);
    getMarketTrade(id, source)
      .then((t) => alive && setTrade(t))
      .catch((err) => alive && setFailure(err));
    return () => {
      alive = false;
    };
  }, [id, source]);

  useEffect(load, [load]);

  return (
    <Modal visible animationType="slide" presentationStyle="pageSheet" onRequestClose={onClose}>
      <View style={styles.sheet}>
        <View style={styles.header}>
          <Text style={styles.title}>{trade ? `${f.asset(trade.asset)} ${trade.direction}` : m.trade}</Text>
          <Pressable onPress={onClose} hitSlop={12} accessibilityRole="button" accessibilityLabel={m.close}>
            <Text style={styles.close}>{m.close}</Text>
          </Pressable>
        </View>
        <ScrollView contentContainerStyle={styles.content}>
          {failure ? <ErrorBox text={error(failure)} retry={m.retry} onRetry={load} /> : null}
          {!failure && trade === undefined ? <Loading label={m.tradeLoading} /> : null}
          {trade === null ? <Empty title={m.tradeNotFound} /> : null}
          {trade ? <TradeBody t={trade} /> : null}
        </ScrollView>
      </View>
    </Modal>
  );
}

function TradeBody({ t }: { t: MarketTradeDetail }) {
  const { m, f } = useMarket();
  const [voice, setVoice] = useState<"standard" | "trader">("standard");
  const fills = [...t.takeProfits, ...(t.stopped ? [t.stopped] : [])];
  const targets = t.steps.filter((s) => s.units > 0 && s.price > 0);
  const categories = Object.entries(t.categories ?? {});
  return (
    <View>
      <Muted>{m.timeline(t.openedAtTsi, t.closedAtTsi, f.plain(t.durationHours))}</Muted>
      <View style={styles.gap} />
      <StatGrid>
        <Stat
          label={m.resultLabel}
          value={f.signedUsd(t.pnlUsd)}
          tone={toneOf(t.pnlUsd)}
          hint={t.resultR !== null ? m.resultHint(f.signed(t.resultR), f.percent(t.roiPercent ?? 0)) : m.realizedPart}
        />
        <Stat label={m.bestGain} value={f.percent(t.maxProfit.roiPercent)} hint={m.inPrice(f.percent(t.maxProfit.percent, 2))} />
        <Stat
          label={m.leverageMargin}
          value={`${t.leverage}x`}
          hint={m.leverageMarginHint(f.usd(t.marginUsd), f.usd(t.notionalUsd))}
        />
        <Stat
          label={m.oneRLoss}
          value={t.sizing?.riskUsd !== undefined ? f.usd(t.sizing.riskUsd) : m.dash}
          hint={t.sizing?.maxRiskUsd !== undefined ? m.iqCap(String(t.sizing.iq ?? m.dash), f.usd(t.sizing.maxRiskUsd)) : undefined}
        />
        <Stat
          label={m.balance}
          value={t.balanceAfter !== null ? f.usd(t.balanceAfter) : m.dash}
          hint={m.before(f.usd(t.balanceBefore))}
        />
      </StatGrid>

      <Heading>{m.planTitle}</Heading>
      <Muted>
        {m.planLine(
          f.price(t.entry),
          f.price(t.stop),
          f.percent(t.stopPercent, 2),
          t.status !== "CLOSED" && t.stopNow !== t.stop ? f.price(t.stopNow) : null
        )}
      </Muted>
      <View style={styles.fill}>
        <View style={ui.flex}>
          <Text style={ui.body}>{m.opening}</Text>
          <Text style={ui.muted}>{t.openedAtTsi}</Text>
        </View>
        <Text style={ui.body}>{f.price(t.entry)}</Text>
      </View>
      {fills.map((x) => (
        <View key={`${x.zone}-${x.atTsi}`} style={styles.fill}>
          <View style={ui.flex}>
            <Text style={ui.body}>{f.zone(x.zone)}</Text>
            <Text style={ui.muted}>
              {x.atTsi} · {m.units(f.plain(x.units, 0))}
            </Text>
          </View>
          <View style={styles.right}>
            <Text style={ui.body}>{f.price(x.price)}</Text>
            <Text style={[styles.amount, { color: x.pnlUsd > 0 ? colors.success : colors.danger }]}>{f.signedUsd(x.pnlUsd)}</Text>
          </View>
        </View>
      ))}

      {targets.length ? (
        <>
          <Heading>{m.targetsTitle}</Heading>
          {targets.map((s) => {
            const hit = t.takeProfits.find((x) => x.zone === s.zone);
            return (
              <KeyValue
                key={s.zone}
                label={`${f.zone(s.zone)} · ${f.price(s.price)} · ${m.share(f.percent(s.units))}`}
                value={hit ? m.hit(hit.atTsi) : t.status === "CLOSED" ? m.notReached : m.waiting}
                tone={hit ? "good" : undefined}
              />
            );
          })}
        </>
      ) : null}

      {categories.length ? (
        <>
          <Heading>{m.whyTitle}</Heading>
          {categories.map(([name, c]) => (
            <View key={name} style={styles.category}>
              <View style={styles.categoryTop}>
                <Text style={[ui.body, ui.flex]}>{name}</Text>
                <Text style={[ui.body, ui.bold]}>{f.plain(c.points)}</Text>
              </View>
              <View style={styles.track}>
                <View style={[styles.bar, { width: `${Math.min(100, (c.points / Math.max(t.score, 1)) * 100)}%` }]} />
              </View>
              <Text style={ui.muted}>
                {f.rule(c.rule)} · {c.frame}
                {c.also?.length ? ` · ${m.supports(c.also.join(", "))}` : ""}
              </Text>
            </View>
          ))}
          <KeyValue label={m.totalScore} value={f.plain(t.score)} />
        </>
      ) : null}

      {t.analysis ? (
        <>
          <Heading>{m.commentTitle}</Heading>
          <Segmented
            tabs={[
              { id: "standard" as const, label: m.standard },
              { id: "trader" as const, label: m.trader },
            ]}
            value={voice}
            onChange={setVoice}
          />
          <Text style={ui.body}>{t.analysis[voice] || m.noComment}</Text>
        </>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  sheet: { flex: 1, backgroundColor: colors.card },
  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  title: { fontSize: 18, fontWeight: "700", color: colors.text },
  close: { fontSize: 15, fontWeight: "600", color: colors.primary },
  content: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  gap: { height: spacing.md },
  fill: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.track,
  },
  right: { alignItems: "flex-end" },
  amount: { fontSize: 13, fontWeight: "700" },
  category: { paddingVertical: spacing.xs, gap: 3 },
  categoryTop: { flexDirection: "row", gap: spacing.sm },
  track: { height: 6, borderRadius: 3, backgroundColor: colors.track, overflow: "hidden" },
  bar: { height: 6, borderRadius: 3, backgroundColor: colors.primary },
});
