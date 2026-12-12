import { Linking, Pressable, StyleSheet, Text, View } from "react-native";
import type { InstitutionStyleInfo, PortfolioOption } from "../../api/portfolioApi";
import type { PortfolioStrings } from "../../i18n/portfolio";
import { colors, spacing } from "../../theme";
import { FOCUS_ASSETS, INSTITUTION_STYLES, OPTIONS, STANDARD_BASKET, safeUrl, toggleAsset, type Preferences } from "./choice";
import { portfolioStyles } from "./ui";

interface Props {
  p: PortfolioStrings;
  preferences: Preferences;
  onChange: (patch: Partial<Preferences>) => void;
  // options the service lists as not selectable yet (shown, disabled)
  unavailable: PortfolioOption[];
  // the service's names, descriptions and sources of the institution styles (4.1)
  styleInfo: InstitutionStyleInfo[];
}

function AssetChips({
  p,
  legend,
  hint,
  assets,
  selected,
  onToggle,
}: {
  p: PortfolioStrings;
  legend: string;
  hint: string;
  assets: string[];
  selected: string[];
  onToggle: (asset: string) => void;
}) {
  return (
    <View style={styles.details}>
      <Text style={portfolioStyles.label}>{legend}</Text>
      <Text style={[portfolioStyles.small, styles.hint]}>{hint}</Text>
      <View style={styles.chips}>
        {assets.map((asset) => {
          const checked = selected.includes(asset);
          return (
            <Pressable
              key={asset}
              onPress={() => onToggle(asset)}
              style={[styles.chip, checked && styles.chipOn]}
              accessibilityRole="checkbox"
              accessibilityState={{ checked }}
            >
              <Text style={[styles.chipText, checked && styles.chipTextOn]}>{p.asset(asset)}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

function StyleSource({ p, info }: { p: PortfolioStrings; info: InstitutionStyleInfo }) {
  const url = safeUrl(info.source.url);
  const text = p.source(info.source.name, p.period(info.source.period));
  return url ? (
    <Text style={[portfolioStyles.small, styles.link]} onPress={() => Linking.openURL(url).catch(() => {})}>
      {text}
    </Text>
  ) : (
    <Text style={portfolioStyles.small}>{text}</Text>
  );
}

// Step 1: the four portfolio options as selectable cards, plus the details the chosen option needs.
export default function OptionPicker({ p, preferences, onChange, unavailable, styleInfo }: Props) {
  const { option } = preferences;

  return (
    <View>
      {OPTIONS.map((value) => {
        const locked = unavailable.includes(value);
        const selected = !locked && option === value;
        const info = p.options[value];
        return (
          <Pressable
            key={value}
            disabled={locked}
            onPress={() => onChange({ option: value })}
            style={[styles.card, selected && styles.cardOn, locked && styles.cardLocked]}
            accessibilityRole="radio"
            accessibilityState={{ selected, disabled: locked }}
          >
            <View style={styles.cardHead}>
              <View style={[styles.radio, selected && styles.radioOn]} />
              <Text style={styles.code}>{info.code}</Text>
              <Text style={styles.cardTitle}>{info.title}</Text>
            </View>
            <Text style={portfolioStyles.muted}>{info.description}</Text>
            {locked ? <Text style={[portfolioStyles.small, styles.lockedNote]}>{p.unavailableNote}</Text> : null}
          </Pressable>
        );
      })}

      {unavailable.includes("AINVEST") ? <Text style={portfolioStyles.muted}>{p.ainvestUnavailable}</Text> : null}

      {option === "INSTITUTION" ? (
        <View style={styles.details}>
          <Text style={portfolioStyles.label}>{p.institutionStyleLabel}</Text>
          {INSTITUTION_STYLES.map((style) => {
            const info = styleInfo.find((s) => s.code === style);
            const selected = preferences.institutionStyle === style;
            return (
              <Pressable
                key={style}
                onPress={() => onChange({ institutionStyle: style })}
                style={[styles.style, selected && styles.cardOn]}
                accessibilityRole="radio"
                accessibilityState={{ selected }}
              >
                <View style={styles.cardHead}>
                  <View style={[styles.radio, selected && styles.radioOn]} />
                  <Text style={styles.cardTitle}>
                    {p.useServiceStyleText && info ? info.label : p.styles[style].title}
                  </Text>
                </View>
                <Text style={portfolioStyles.muted}>
                  {p.useServiceStyleText && info ? info.description : p.styles[style].description}
                </Text>
                {info ? <StyleSource p={p} info={info} /> : null}
              </Pressable>
            );
          })}
          {styleInfo.length === 0 ? <Text style={portfolioStyles.small}>{p.styleNoInfo}</Text> : null}
        </View>
      ) : null}

      {option === "CUSTOM" ? (
        <AssetChips
          p={p}
          legend={p.focusLegend}
          hint={p.focusHint}
          assets={FOCUS_ASSETS}
          selected={preferences.focusAssets}
          onToggle={(asset) => onChange({ focusAssets: toggleAsset(preferences.focusAssets, asset) })}
        />
      ) : null}

      {option === "STANDARD" ? (
        <AssetChips
          p={p}
          legend={p.excludedLegend}
          hint={p.excludedHint}
          assets={STANDARD_BASKET}
          selected={preferences.excludedAssets}
          onToggle={(asset) => onChange({ excludedAssets: toggleAsset(preferences.excludedAssets, asset) })}
        />
      ) : null}

      {option === "AINVEST" && !unavailable.includes("AINVEST") ? (
        <View style={styles.details}>
          <Text style={portfolioStyles.body}>{p.ainvestDetails}</Text>
        </View>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 12,
    padding: spacing.md,
    marginBottom: spacing.sm,
    backgroundColor: colors.card,
    gap: spacing.xs,
  },
  cardOn: { borderColor: colors.primary, borderWidth: 2, backgroundColor: colors.background },
  cardLocked: { opacity: 0.55 },
  cardHead: { flexDirection: "row", alignItems: "center", gap: spacing.sm },
  radio: { width: 16, height: 16, borderRadius: 8, borderWidth: 2, borderColor: colors.border },
  radioOn: { borderColor: colors.primary, backgroundColor: colors.primary },
  code: { fontSize: 12, fontWeight: "700", color: colors.primary },
  cardTitle: { fontSize: 14, fontWeight: "700", color: colors.text, flex: 1 },
  lockedNote: { fontStyle: "italic" },
  details: { marginTop: spacing.md },
  style: {
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 10,
    padding: spacing.md,
    marginBottom: spacing.sm,
    gap: spacing.xs,
  },
  link: { color: colors.primary, textDecorationLine: "underline" },
  hint: { marginBottom: spacing.sm },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  chip: {
    paddingVertical: spacing.xs + 2,
    paddingHorizontal: spacing.md,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card,
  },
  chipOn: { backgroundColor: colors.primary, borderColor: colors.primary },
  chipText: { color: colors.text, fontSize: 13, fontWeight: "500" },
  chipTextOn: { color: colors.primaryText },
});
