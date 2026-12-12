import { Pressable, StyleSheet, Text, View } from "react-native";
import type { RiskLevel } from "../../api/portfolioApi";
import type { PortfolioStrings } from "../../i18n/portfolio";
import { colors, spacing } from "../../theme";
import { RISK_LEVELS, isRiskAllowed } from "./choice";
import { Bullets, portfolioStyles } from "./ui";

interface Props {
  p: PortfolioStrings;
  value: RiskLevel | null;
  ceiling: RiskLevel;
  onChange: (level: RiskLevel) => void;
  // replaces the default ceiling note (the service's ceiling is below the segment)
  note?: string;
  // sentences explaining a lowered ceiling (the service's CEILING_* reasons)
  reasons: string[];
}

// Step 2: the three levels; the ones above the ceiling are locked (disabled), the service refuses them too.
export default function RiskPicker({ p, value, ceiling, onChange, note, reasons }: Props) {
  return (
    <View>
      <View style={styles.row}>
        {RISK_LEVELS.map((level) => {
          const allowed = isRiskAllowed(level, ceiling);
          const selected = value === level;
          return (
            <Pressable
              key={level}
              disabled={!allowed}
              onPress={() => onChange(level)}
              style={[styles.option, selected && styles.selected, !allowed && styles.locked]}
              accessibilityRole="radio"
              accessibilityState={{ selected, disabled: !allowed }}
              accessibilityLabel={allowed ? `${p.riskTitles[level]}: ${p.riskDescriptions[level]}` : `${p.riskTitles[level]} (${p.locked})`}
            >
              <Text style={[styles.title, selected && styles.selectedText]}>{p.riskTitles[level]}</Text>
              <Text style={[styles.text, selected && styles.selectedText]}>{allowed ? p.riskDescriptions[level] : p.locked}</Text>
            </Pressable>
          );
        })}
      </View>
      <Text style={[portfolioStyles.small, styles.note]}>{note ?? p.ceilingNote(ceiling)}</Text>
      {reasons.length > 0 ? <Bullets items={reasons} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", gap: spacing.sm },
  option: {
    flex: 1,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 10,
    padding: spacing.sm,
    backgroundColor: colors.card,
    gap: spacing.xs,
  },
  selected: { backgroundColor: colors.primary, borderColor: colors.primary },
  locked: { backgroundColor: colors.track, opacity: 0.7 },
  title: { fontSize: 14, fontWeight: "700", color: colors.text },
  text: { fontSize: 11, color: colors.muted, lineHeight: 15 },
  selectedText: { color: colors.primaryText },
  note: { marginTop: spacing.sm, marginBottom: spacing.sm },
});
