import { Pressable, StyleSheet, Text, View } from "react-native";
import { useLanguage, type Lang } from "../i18n";
import { colors, spacing } from "../theme";

const OPTIONS: { value: Lang; label: string }[] = [
  { value: "tr", label: "TR" },
  { value: "en", label: "EN" },
];

// "TR | EN": the active language in bold
export default function LanguageToggle() {
  const { lang, setLang, t } = useLanguage();
  return (
    <View style={styles.row} accessibilityLabel={t.languageLabel}>
      {OPTIONS.map((option, index) => {
        const active = option.value === lang;
        return (
          <View key={option.value} style={styles.row}>
            {index > 0 ? <Text style={styles.separator}>|</Text> : null}
            <Pressable
              onPress={() => setLang(option.value)}
              hitSlop={8}
              accessibilityRole="button"
              accessibilityState={{ selected: active }}
            >
              <Text style={[styles.option, active && styles.active]}>{option.label}</Text>
            </Pressable>
          </View>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center" },
  separator: { color: colors.muted, marginHorizontal: spacing.sm },
  option: { color: colors.muted, fontSize: 14 },
  active: { color: colors.primary, fontWeight: "700" },
});
