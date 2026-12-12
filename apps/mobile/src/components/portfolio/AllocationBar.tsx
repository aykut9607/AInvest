import { StyleSheet, Text, View } from "react-native";
import type { PortfolioAllocation } from "../../api/portfolioApi";
import type { Strings } from "../../i18n";
import type { PortfolioStrings } from "../../i18n/portfolio";
import { colors, spacing } from "../../theme";
import { allocationParts, assetName, swatchFor } from "./choice";

interface Props {
  t: Strings;
  p: PortfolioStrings;
  allocations: PortfolioAllocation[];
}

// The service's allocation as one horizontal stacked bar plus a list. Widths are the service's percentages as they
// came; nothing is computed or normalised here.
export default function AllocationBar({ t, p, allocations }: Props) {
  const parts = allocationParts(allocations, p);

  return (
    <View>
      <View style={styles.bar} accessibilityRole="image" accessibilityLabel={parts.map((part) => `${part.label} ${p.percent(part.percent)}`).join(", ")}>
        {parts.map((part, index) => (
          <View
            key={part.key}
            style={[
              styles.segment,
              { flexGrow: part.percent, flexBasis: 0, backgroundColor: part.color },
              index > 0 && styles.gap,
            ]}
          />
        ))}
      </View>
      {allocations.map((allocation) => (
        <View key={allocation.asset} style={styles.row}>
          <View style={[styles.swatch, { backgroundColor: swatchFor(parts, allocation.asset) }]} />
          <Text style={styles.name} numberOfLines={2}>
            {assetName(p, allocation.asset, allocation.label)}
          </Text>
          <View style={styles.values}>
            <Text style={styles.percent}>{p.percent(allocation.percent)}</Text>
            <Text style={styles.amount}>{t.formatMoney(allocation.amount)}</Text>
            {typeof allocation.oneTimeAmount === "number" && allocation.oneTimeAmount > 0 ? (
              <Text style={styles.amount}>{p.oneTimeAmount(t.formatMoney(allocation.oneTimeAmount))}</Text>
            ) : null}
          </View>
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  bar: {
    flexDirection: "row",
    height: 22,
    borderRadius: 6,
    overflow: "hidden",
    backgroundColor: colors.track,
    marginBottom: spacing.md,
  },
  segment: { height: "100%" },
  gap: { borderLeftWidth: 2, borderLeftColor: colors.card },
  row: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    paddingVertical: spacing.xs + 2,
    borderBottomWidth: StyleSheet.hairlineWidth,
    borderBottomColor: colors.border,
  },
  swatch: { width: 12, height: 12, borderRadius: 3 },
  name: { flex: 1, fontSize: 14, color: colors.text },
  values: { alignItems: "flex-end" },
  percent: { fontSize: 14, fontWeight: "700", color: colors.text },
  amount: { fontSize: 12, color: colors.muted },
});
