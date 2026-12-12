import { StyleSheet, Text, View } from "react-native";
import { getIqHistory, type IqTrendPoint } from "../../api/panelApi";
import { useLanguage } from "../../i18n";
import { panelStrings } from "../../i18n/panel";
import { colors, segmentColor, spacing } from "../../theme";
import type { Segment } from "../../types";
import Card from "../Card";
import TextButton from "../TextButton";
import { ErrorRow, LoadingRow, Subtitle, loadErrorText, useLoad } from "./common";
import LineChart, { labelIndices, type ChartBand, type ChartTick } from "./LineChart";

// the history call asks for this many calculations (the service allows 1-100)
const HISTORY_TAKE = 12;

// band edges sit between the integer scores: 40 is still LOW, 41 already MEDIUM
const BANDS: ChartBand[] = [
  { from: 0, to: 40.5, color: colors.dangerSoft },
  { from: 40.5, to: 70.5, color: colors.warningSoft },
  { from: 70.5, to: 100, color: colors.successSoft },
];

// ticks at the segment edges, so the grid itself says where a segment starts
const Y_TICKS: ChartTick[] = [0, 40, 70, 100].map((value) => ({ value, label: String(value) }));

const SEGMENTS: Segment[] = ["LOW", "MEDIUM", "HIGH"];

const pad = (n: number) => String(n).padStart(2, "0");

// x labels: "08.12", or the time of day when every calculation happened on the same day (device time zone)
function axisLabels(points: IqTrendPoint[]): string[] {
  const dates = points.map((p) => new Date(p.calculatedAt));
  const day = (d: Date) => (Number.isNaN(d.getTime()) ? "" : `${pad(d.getDate())}.${pad(d.getMonth() + 1)}`);
  const days = dates.map(day);
  if (days.length > 1 && days.every((d) => d === days[0])) {
    return dates.map((d) => (Number.isNaN(d.getTime()) ? "" : `${pad(d.getHours())}:${pad(d.getMinutes())}`));
  }
  return days;
}

interface Props {
  userId: string;
  // changes when the panel is refreshed or a new score was calculated
  reloadKey: string;
  onEditProfile: () => void;
}

// GET /history (last 12 calculations) as a line chart over the three segment bands
export default function TrendCard({ userId, reloadKey, onEditProfile }: Props) {
  const { t, lang } = useLanguage();
  const p = panelStrings[lang];
  const history = useLoad(() => getIqHistory(userId, HISTORY_TAKE), `${userId}|${reloadKey}`);

  let body;
  if (history.data === undefined && history.loading) {
    body = <LoadingRow label={p.historyLoading} />;
  } else if (history.data === undefined) {
    body = <ErrorRow message={loadErrorText(t, p.historyFailed, history.error)} retryLabel={p.retry} onRetry={history.reload} />;
  } else if (history.data.length < 2) {
    const points = history.data;
    body = (
      <View>
        <Text style={styles.text}>{p.historyNeedsTwo}</Text>
        <Text style={styles.muted}>
          {points.length === 1 ? p.historyOne(points[0].score) : p.historyNone}
          {p.historyHint}
        </Text>
        <TextButton title={p.updateProfile} onPress={onEditProfile} />
      </View>
    );
  } else {
    const points = history.data;
    const labels = axisLabels(points);
    const last = points[points.length - 1];
    body = (
      <View>
        <LineChart
          values={points.map((point) => point.score)}
          yDomain={[0, 100]}
          yTicks={Y_TICKS}
          xTicks={labelIndices(points.length).map((index) => ({ value: index, label: labels[index] }))}
          bands={BANDS}
          markerColors={points.map((point) => segmentColor[point.segment] ?? colors.primary)}
          endLabel={String(last.score)}
          height={220}
          accessibilityLabel={p.historyChartLabel(points.length, points[0].score, last.score)}
        />
        <View style={styles.legend}>
          {SEGMENTS.map((segment) => (
            <View key={segment} style={styles.legendItem}>
              <View style={[styles.swatch, { backgroundColor: segmentColor[segment] }]} />
              <Text style={styles.legendText}>{`${t.segments[segment] ?? segment} ${p.segmentRanges[segment]}`}</Text>
            </View>
          ))}
        </View>
        <View style={styles.stats}>
          <Stat label={p.historyLast} value={String(last.score)} />
          <Stat label={p.historyChange} value={p.formatChange(last.scoreChange)} />
          <Stat
            label={p.historyAverage}
            value={Number.isFinite(last.movingAverage3) ? p.formatDecimal(last.movingAverage3, 1) : "–"}
          />
        </View>
        <Text style={styles.caption}>{p.historyCaption}</Text>
        {history.error ? (
          <ErrorRow message={loadErrorText(t, p.historyFailed, history.error)} retryLabel={p.retry} onRetry={history.reload} />
        ) : null}
      </View>
    );
  }

  return (
    <Card title={p.historyTitle}>
      <Subtitle text={p.historySubtitle(HISTORY_TAKE)} />
      {body}
    </Card>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.stat}>
      <Text style={styles.statLabel}>{label}</Text>
      <Text style={styles.statValue}>{value}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  text: { color: colors.text, marginBottom: spacing.xs },
  muted: { color: colors.muted, marginBottom: spacing.sm, lineHeight: 20 },
  legend: { flexDirection: "row", flexWrap: "wrap", gap: spacing.md, marginTop: spacing.sm },
  legendItem: { flexDirection: "row", alignItems: "center", gap: spacing.xs },
  swatch: { width: 10, height: 10, borderRadius: 5 },
  legendText: { color: colors.muted, fontSize: 12 },
  stats: { flexDirection: "row", marginTop: spacing.md },
  stat: { flex: 1 },
  statLabel: { color: colors.muted, fontSize: 12 },
  statValue: { color: colors.text, fontSize: 18, fontWeight: "700", fontVariant: ["tabular-nums"] },
  caption: { color: colors.muted, fontSize: 12, marginTop: spacing.sm },
});
