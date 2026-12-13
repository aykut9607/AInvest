import { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import Card from "../Card";
import { Table } from "../market/parts";
import { getTrAssetReturns, type TrAssetReturns as Report } from "../../api/marketApi";
import { useMarket } from "../market/format";
import { useLanguage } from "../../i18n";
import { portfolioStrings } from "../../i18n/portfolio";
import { colors, spacing } from "../../theme";
import { portfolioStyles } from "./ui";

const PERIODS = ["1", "3", "5", "10", "20"] as const;
type Period = (typeof PERIODS)[number];
const MONTHS = {
  tr: ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"],
  en: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
};

// advisor, 12 Dec: which assets in Turkey earned the most, in TL and after inflation, over the last N years; the user
// picks assets to see their equal-weight basket. Informational; every number comes from the Portfolio Service.
export default function TrAssetReturns() {
  const { lang } = useLanguage();
  const { error } = useMarket();
  const a = portfolioStrings[lang].trAssets;
  const [period, setPeriod] = useState<Period>("5");
  const [chosen, setChosen] = useState<string[]>([]);
  const [data, setData] = useState<Report | null | undefined>(undefined);
  const [failure, setFailure] = useState<unknown>(null);

  const load = useCallback(() => {
    let alive = true;
    setFailure(null);
    getTrAssetReturns(Number(period), chosen)
      .then((d) => alive && setData(d))
      .catch((err) => alive && setFailure(err));
    return () => {
      alive = false;
    };
  }, [period, chosen]);

  useEffect(load, [load]);

  const toggle = (key: string) => setChosen((list) => (list.includes(key) ? list.filter((k) => k !== key) : [...list, key]));
  const decimal = lang === "tr" ? "," : ".";
  const times = (v: number) => `×${(v >= 100 ? Math.round(v).toString() : v.toFixed(2)).replace(".", decimal)}`;
  const yearly = (v: number) => `${v < 0 ? "−" : "+"}${Math.abs(100 * v).toFixed(1).replace(".", decimal)}%`;
  const tone = (real: number): "good" | "bad" => (real >= 1 ? "good" : "bad");
  const until = (asOf: string) => {
    const [y, m] = asOf.split("-").map(Number);
    return `${MONTHS[lang][m - 1]} ${y}`;
  };

  return (
    <Card title={a.title}>
      <Text style={portfolioStyles.muted}>{a.intro}</Text>
      {/* wrapping chips rather than the market tabs' horizontal scroller: on a phone "20 years" fell off the screen */}
      <View style={[styles.chips, styles.periods]} accessibilityRole="radiogroup">
        {PERIODS.map((p) => {
          const selected = p === period;
          return (
            <Pressable
              key={p}
              onPress={() => setPeriod(p)}
              style={[styles.chip, selected && styles.chipSelected]}
              accessibilityRole="radio"
              accessibilityState={{ checked: selected }}
            >
              <Text style={[styles.chipText, selected && styles.chipTextSelected]}>{a.period(Number(p))}</Text>
            </Pressable>
          );
        })}
      </View>
      {failure ? <Text style={portfolioStyles.error}>{error(failure)}</Text> : null}
      {data === undefined && !failure ? (
        <View style={styles.row}>
          <ActivityIndicator color={colors.primary} />
          <Text style={portfolioStyles.muted}>{a.loading}</Text>
        </View>
      ) : null}
      {data === null ? <Text style={portfolioStyles.muted}>{a.empty}</Text> : null}
      {data ? (
        <View style={styles.gap}>
          <Text style={portfolioStyles.body}>{a.summary(data.years, until(data.asOf), times(data.inflation))}</Text>

          <Text style={styles.subtitle}>{a.lumpTitle}</Text>
          <Table
            headers={[a.asset, a.nominal, a.realShort, a.realYearly]}
            // four columns fit a 360 dp phone without the side scroll that hid the yearly column
            firstWidth={112}
            width={72}
            rows={data.lumpSum.map((r, i) => [
              { text: `${i + 1}. ${r.name}`, bold: true },
              times(r.nominal),
              { text: times(r.real), tone: tone(r.real) },
              { text: r.realYearly === undefined ? "–" : yearly(r.realYearly), tone: tone(r.real) },
            ])}
          />

          <Text style={styles.subtitle}>{a.monthlyTitle}</Text>
          <Text style={portfolioStyles.muted}>{a.monthlyNote}</Text>
          <Table
            headers={[a.asset, a.nominal, a.real]}
            firstWidth={112}
            width={96}
            rows={data.monthly.map((r, i) => [
              { text: `${i + 1}. ${r.name}`, bold: true },
              times(r.nominal),
              { text: times(r.real), tone: tone(r.real) },
            ])}
          />

          <Text style={styles.subtitle}>{a.pickTitle}</Text>
          <View style={styles.chips}>
            {data.lumpSum.map((r) => {
              const selected = chosen.includes(r.key);
              return (
                <Pressable
                  key={r.key}
                  onPress={() => toggle(r.key)}
                  style={[styles.chip, selected && styles.chipSelected]}
                  accessibilityRole="checkbox"
                  accessibilityState={{ checked: selected }}
                >
                  <Text style={[styles.chipText, selected && styles.chipTextSelected]}>{r.name}</Text>
                </Pressable>
              );
            })}
          </View>
          {data.basket ? (
            <View>
              <Text style={styles.subtitle}>{a.basketTitle}</Text>
              <Text style={portfolioStyles.body}>
                {a.basket(
                  data.basket.assets.map((k) => data.lumpSum.find((r) => r.key === k)?.name ?? k).join(", "),
                  times(data.basket.lumpSum.nominal),
                  times(data.basket.lumpSum.real),
                  times(data.basket.monthly.nominal),
                  times(data.basket.monthly.real)
                )}
              </Text>
            </View>
          ) : null}

          {data.missing.length ? (
            <Text style={portfolioStyles.muted}>{a.missing(data.missing.map((m) => a.since(m.name, until(m.since))).join(", "))}</Text>
          ) : null}
          <Text style={portfolioStyles.muted}>{a.sources(data.sources.map((s) => s.name).join("; "))}</Text>
        </View>
      ) : null}
    </Card>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: spacing.sm, marginTop: spacing.sm },
  gap: { gap: spacing.sm, marginTop: spacing.sm },
  subtitle: { fontWeight: "700", color: colors.text, marginTop: spacing.sm },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  periods: { marginTop: spacing.md },
  chip: { borderWidth: 1, borderColor: colors.border, borderRadius: 16, paddingHorizontal: spacing.md, paddingVertical: 6 },
  chipSelected: { backgroundColor: colors.primary, borderColor: colors.primary },
  chipText: { color: colors.text },
  chipTextSelected: { color: "#fff", fontWeight: "700" },
});
