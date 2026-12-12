import type { ReactNode } from "react";
import { StyleSheet, Text, View } from "react-native";
import { colors, spacing } from "../../theme";

// small building blocks shared by the Portfolio components

export function Notice({ title, tone = "info", children }: { title: string; tone?: "info" | "warning" | "danger"; children?: ReactNode }) {
  const toneStyle = tone === "warning" ? styles.warning : tone === "danger" ? styles.danger : styles.info;
  return (
    <View style={[styles.notice, toneStyle]}>
      <Text style={styles.noticeTitle}>{title}</Text>
      {typeof children === "string" ? <Text style={styles.body}>{children}</Text> : children}
    </View>
  );
}

export function Stat({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.stat}>
      <Text style={styles.statLabel}>{label}</Text>
      <Text style={styles.statValue}>{value}</Text>
    </View>
  );
}

export function StatRow({ children }: { children: ReactNode }) {
  return <View style={styles.statRow}>{children}</View>;
}

export function SubTitle({ children }: { children: string }) {
  return <Text style={styles.subTitle}>{children}</Text>;
}

export function KeyValue({ label, children }: { label: string; children: ReactNode }) {
  return (
    <View style={styles.kv}>
      <Text style={styles.kvLabel}>{label}</Text>
      {typeof children === "string" || typeof children === "number" ? <Text style={styles.kvValue}>{children}</Text> : children}
    </View>
  );
}

export function Bullets({ items }: { items: ReactNode[] }) {
  return (
    <View style={styles.bullets}>
      {items.map((item, index) => (
        <View key={index} style={styles.bulletRow}>
          <Text style={styles.body}>{"•"}</Text>
          <View style={styles.bulletText}>{typeof item === "string" ? <Text style={styles.body}>{item}</Text> : item}</View>
        </View>
      ))}
    </View>
  );
}

export const portfolioStyles = StyleSheet.create({
  body: { fontSize: 14, color: colors.text, lineHeight: 20 },
  muted: { fontSize: 13, color: colors.muted, lineHeight: 18 },
  small: { fontSize: 12, color: colors.muted, lineHeight: 17 },
  error: { fontSize: 14, color: colors.danger, marginTop: spacing.sm },
  label: { fontSize: 13, color: colors.muted, fontWeight: "500", marginBottom: spacing.xs },
});

const styles = StyleSheet.create({
  notice: { borderRadius: 10, padding: spacing.md, marginBottom: spacing.md, borderWidth: 1 },
  info: { backgroundColor: colors.background, borderColor: colors.border },
  warning: { backgroundColor: colors.warningSoft, borderColor: colors.warning },
  danger: { backgroundColor: colors.dangerSoft, borderColor: colors.danger },
  noticeTitle: { fontSize: 14, fontWeight: "700", color: colors.text, marginBottom: spacing.xs },
  body: portfolioStyles.body,
  statRow: { flexDirection: "row", gap: spacing.sm, marginBottom: spacing.sm },
  stat: {
    flex: 1,
    backgroundColor: colors.background,
    borderRadius: 10,
    padding: spacing.sm,
    borderWidth: 1,
    borderColor: colors.border,
  },
  statLabel: { fontSize: 11, color: colors.muted, marginBottom: 2 },
  statValue: { fontSize: 15, fontWeight: "700", color: colors.text },
  subTitle: { fontSize: 15, fontWeight: "700", color: colors.text, marginTop: spacing.md, marginBottom: spacing.sm },
  kv: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", paddingVertical: 3, gap: spacing.sm },
  kvLabel: { fontSize: 13, color: colors.muted, flexShrink: 1 },
  kvValue: { fontSize: 13, color: colors.text, fontWeight: "600", textAlign: "right", flexShrink: 1 },
  bullets: { gap: spacing.xs },
  bulletRow: { flexDirection: "row", gap: spacing.sm },
  bulletText: { flex: 1 },
});
