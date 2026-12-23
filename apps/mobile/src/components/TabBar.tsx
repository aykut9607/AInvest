import { useEffect, useState } from "react";
import { Keyboard, Pressable, StyleSheet, Text, View } from "react-native";
import { useLanguage } from "../i18n";
import { colors, spacing } from "../theme";

export type Tab = "panel" | "profile" | "assistant" | "portfolio" | "market" | "notifications";

export const TABS: Tab[] = ["panel", "profile", "assistant", "portfolio", "market", "notifications"];

interface Props {
  active: Tab;
  onChange: (tab: Tab) => void;
}

// bottom tab bar; six screens are few enough that a navigation library would only add weight
export default function TabBar({ active, onChange }: Props) {
  const { t } = useLanguage();
  const [keyboardOpen, setKeyboardOpen] = useState(() => Keyboard.isVisible());

  // hidden while typing: above the keyboard it would only take room from the text field
  useEffect(() => {
    const show = Keyboard.addListener("keyboardDidShow", () => setKeyboardOpen(true));
    const hide = Keyboard.addListener("keyboardDidHide", () => setKeyboardOpen(false));
    return () => {
      show.remove();
      hide.remove();
    };
  }, []);

  if (keyboardOpen) return null;
  return (
    <View style={styles.bar} accessibilityRole="tablist">
      {TABS.map((tab) => {
        const selected = tab === active;
        return (
          <Pressable
            key={tab}
            onPress={() => onChange(tab)}
            style={styles.item}
            accessibilityRole="tab"
            accessibilityState={{ selected }}
          >
            <View style={[styles.marker, selected && styles.markerActive]} />
            <Text style={[styles.label, selected && styles.labelActive]} numberOfLines={1}>
              {t.tabs[tab]}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  bar: {
    flexDirection: "row",
    backgroundColor: colors.card,
    borderTopWidth: 1,
    borderTopColor: colors.border,
    paddingBottom: spacing.xs,
  },
  item: { flex: 1, alignItems: "center", paddingTop: spacing.xs, paddingBottom: spacing.sm, minHeight: 48 },
  marker: { height: 3, width: 24, borderRadius: 2, backgroundColor: "transparent", marginBottom: spacing.sm },
  markerActive: { backgroundColor: colors.primary },
  label: { fontSize: 12, color: colors.muted },
  labelActive: { color: colors.primary, fontWeight: "700" },
});
