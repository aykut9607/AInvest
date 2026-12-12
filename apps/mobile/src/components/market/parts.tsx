import { useState, type ReactNode } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View, type LayoutChangeEvent } from "react-native";
import Svg, { Line, Polyline } from "react-native-svg";
import { colors, spacing } from "../../theme";

// small building blocks of the 4.4 screen

export type Tone = "good" | "bad" | "info" | "warning" | "neutral";

const TONES: Record<Tone, { color: string; soft: string }> = {
  good: { color: colors.success, soft: colors.successSoft },
  bad: { color: colors.danger, soft: colors.dangerSoft },
  info: { color: colors.primary, soft: colors.track },
  warning: { color: colors.warning, soft: colors.warningSoft },
  neutral: { color: colors.muted, soft: colors.track },
};

export const toneColor = (tone: "good" | "bad" | undefined) => (tone ? TONES[tone].color : colors.text);

export function Stat({ label, value, tone, hint }: { label: string; value: ReactNode; tone?: "good" | "bad"; hint?: string }) {
  return (
    <View style={styles.stat}>
      <Text style={styles.statLabel}>{label}</Text>
      <Text style={[styles.statValue, { color: toneColor(tone) }]}>{value}</Text>
      {hint ? <Text style={styles.statHint}>{hint}</Text> : null}
    </View>
  );
}

// tiles two per row
export function StatGrid({ children }: { children: ReactNode }) {
  return <View style={styles.statGrid}>{children}</View>;
}

export function Badge({ tone = "neutral", children }: { tone?: Tone; children: ReactNode }) {
  const t = TONES[tone];
  return (
    <View style={[styles.badge, { backgroundColor: t.soft }]}>
      <Text style={[styles.badgeText, { color: t.color }]}>{children}</Text>
    </View>
  );
}

export const DirectionBadge = ({ direction }: { direction: string }) => (
  <Badge tone={direction === "LONG" ? "good" : "bad"}>{direction}</Badge>
);

// scrollable segmented tabs (six do not fit one phone row)
export function Segmented<T extends string>({
  tabs,
  value,
  onChange,
}: {
  tabs: { id: T; label: string; count?: number }[];
  value: T;
  onChange: (id: T) => void;
}) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.tabs}>
      {tabs.map((tab) => {
        const selected = tab.id === value;
        return (
          <Pressable
            key={tab.id}
            onPress={() => onChange(tab.id)}
            style={[styles.tab, selected && styles.tabSelected]}
            accessibilityRole="tab"
            accessibilityState={{ selected }}
          >
            <Text style={[styles.tabText, selected && styles.tabTextSelected]}>
              {tab.label}
              {tab.count !== undefined ? ` · ${tab.count}` : ""}
            </Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

export function Empty({ title, text }: { title: string; text?: string }) {
  return (
    <View style={styles.empty}>
      <Text style={styles.emptyTitle}>{title}</Text>
      {text ? <Text style={styles.emptyText}>{text}</Text> : null}
    </View>
  );
}

export function Loading({ label }: { label: string }) {
  return (
    <View style={styles.loading}>
      <ActivityIndicator color={colors.primary} />
      <Text style={styles.muted}>{label}</Text>
    </View>
  );
}

export function ErrorBox({ text, retry, onRetry }: { text: string; retry: string; onRetry?: () => void }) {
  return (
    <View style={styles.error}>
      <Text style={styles.errorText}>{text}</Text>
      {onRetry ? (
        <Pressable onPress={onRetry} accessibilityRole="button" hitSlop={8}>
          <Text style={styles.errorRetry}>{retry}</Text>
        </Pressable>
      ) : null}
    </View>
  );
}

export const Muted = ({ children }: { children: ReactNode }) => <Text style={styles.muted}>{children}</Text>;
export const Body = ({ children, bold }: { children: ReactNode; bold?: boolean }) => (
  <Text style={[styles.body, bold && styles.bold]}>{children}</Text>
);
export const Heading = ({ children }: { children: ReactNode }) => <Text style={styles.heading}>{children}</Text>;

export function Bullets({ items }: { items: string[] }) {
  return (
    <View style={styles.bullets}>
      {items.map((item) => (
        <View key={item} style={styles.bulletRow}>
          <Text style={styles.body}>•</Text>
          <Text style={[styles.body, styles.flex]}>{item}</Text>
        </View>
      ))}
    </View>
  );
}

// label on the left, value on the right
export function KeyValue({ label, value, tone }: { label: string; value: ReactNode; tone?: "good" | "bad" }) {
  return (
    <View style={styles.kv}>
      <Text style={styles.kvLabel}>{label}</Text>
      <Text style={[styles.kvValue, { color: toneColor(tone) }]}>{value}</Text>
    </View>
  );
}

export interface Cell {
  text: string;
  bold?: boolean;
  tone?: "good" | "bad";
}

// a wide table scrolls sideways; the first column is the row's name
export function Table({ headers, rows, firstWidth = 110, width = 92 }: { headers: string[]; rows: (string | Cell)[][]; firstWidth?: number; width?: number }) {
  const w = (i: number) => (i === 0 ? firstWidth : width);
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.tableWrap}>
      <View>
        <View style={[styles.tableRow, styles.tableHead]}>
          {headers.map((h, i) => (
            <Text key={`${h}-${i}`} style={[styles.th, { width: w(i) }]}>
              {h}
            </Text>
          ))}
        </View>
        {rows.map((row, r) => (
          <View key={r} style={styles.tableRow}>
            {row.map((cell, i) => {
              const c = typeof cell === "string" ? { text: cell } : cell;
              return (
                <Text key={i} style={[styles.td, { width: w(i), color: toneColor(c.tone) }, c.bold && styles.bold]}>
                  {c.text}
                </Text>
              );
            })}
          </View>
        ))}
      </View>
    </ScrollView>
  );
}

// the common account after every closed trade, with the start balance as a dashed line
export function BalanceChart({ points, start }: { points: { time: number; balance: number }[]; start: number }) {
  const [width, setWidth] = useState(0);
  const height = 140;
  const onLayout = (e: LayoutChangeEvent) => setWidth(e.nativeEvent.layout.width);
  if (points.length < 2) return null;
  const values = [start, ...points.map((p) => p.balance)];
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const t0 = points[0].time;
  const t1 = points[points.length - 1].time;
  const x = (t: number) => ((t - t0) / (t1 - t0 || 1)) * (width - 4) + 2;
  const y = (v: number) => height - 4 - ((v - min) / span) * (height - 8);
  const last = points[points.length - 1].balance;
  return (
    <View onLayout={onLayout} style={styles.chart}>
      {width > 0 ? (
        <Svg width={width} height={height}>
          <Line x1={0} x2={width} y1={y(start)} y2={y(start)} stroke={colors.border} strokeDasharray="4 4" strokeWidth={1} />
          <Polyline
            points={points.map((p) => `${x(p.time)},${y(p.balance)}`).join(" ")}
            fill="none"
            stroke={last >= start ? colors.success : colors.danger}
            strokeWidth={2}
          />
        </Svg>
      ) : null}
    </View>
  );
}

export const styles = StyleSheet.create({
  flex: { flex: 1 },
  stat: {
    flexBasis: "47%",
    flexGrow: 1,
    backgroundColor: colors.card,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 12,
    padding: spacing.md,
  },
  statLabel: { fontSize: 12, color: colors.muted, fontWeight: "500" },
  statValue: { fontSize: 18, fontWeight: "700", marginTop: 2 },
  statHint: { fontSize: 11, color: colors.muted, marginTop: 2 },
  statGrid: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm, marginBottom: spacing.lg },
  badge: { alignSelf: "flex-start", borderRadius: 10, paddingHorizontal: spacing.sm, paddingVertical: 2 },
  badgeText: { fontSize: 11, fontWeight: "700" },
  tabs: { gap: spacing.sm, paddingBottom: spacing.md },
  tab: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card,
  },
  tabSelected: { backgroundColor: colors.primary, borderColor: colors.primary },
  tabText: { fontSize: 13, color: colors.text, fontWeight: "500" },
  tabTextSelected: { color: colors.primaryText, fontWeight: "700" },
  empty: { alignItems: "center", paddingVertical: spacing.lg, paddingHorizontal: spacing.md, gap: spacing.xs },
  emptyTitle: { fontSize: 15, fontWeight: "700", color: colors.text, textAlign: "center" },
  emptyText: { fontSize: 13, color: colors.muted, textAlign: "center", lineHeight: 19 },
  loading: { alignItems: "center", paddingVertical: spacing.xl, gap: spacing.sm },
  error: { backgroundColor: colors.dangerSoft, borderRadius: 10, padding: spacing.md, marginBottom: spacing.md, gap: spacing.xs },
  errorText: { color: colors.danger, fontSize: 13 },
  errorRetry: { color: colors.primary, fontWeight: "700", fontSize: 13 },
  muted: { fontSize: 12, color: colors.muted, lineHeight: 17 },
  body: { fontSize: 14, color: colors.text, lineHeight: 20 },
  bold: { fontWeight: "700" },
  heading: { fontSize: 15, fontWeight: "700", color: colors.text, marginTop: spacing.md, marginBottom: spacing.sm },
  bullets: { gap: spacing.xs },
  bulletRow: { flexDirection: "row", gap: spacing.sm },
  kv: { flexDirection: "row", justifyContent: "space-between", gap: spacing.md, paddingVertical: 3 },
  kvLabel: { fontSize: 13, color: colors.muted },
  kvValue: { fontSize: 13, fontWeight: "600", flexShrink: 1, textAlign: "right" },
  tableWrap: { marginVertical: spacing.sm },
  tableRow: { flexDirection: "row", borderBottomWidth: 1, borderBottomColor: colors.track },
  tableHead: { borderBottomColor: colors.border },
  th: { fontSize: 11, fontWeight: "700", color: colors.muted, paddingVertical: spacing.xs, paddingRight: spacing.sm },
  td: { fontSize: 12, paddingVertical: spacing.xs + 2, paddingRight: spacing.sm },
  chart: { marginTop: spacing.md },
});
