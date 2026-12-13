import { StyleSheet, Text, View } from "react-native";
import TextButton from "./TextButton";
import { useLanguage } from "../i18n";
import { colors, spacing } from "../theme";

interface Props {
  onVerify: () => void;
  onDismiss: () => void;
}

// An unverified account is reminded, not stopped: the verification screen itself comes once, right after
// registration (the web app does the same). "Verify" mails a fresh code and opens that screen.
export default function VerifyReminder({ onVerify, onDismiss }: Props) {
  const { t } = useLanguage();
  const a = t.account;
  return (
    <View style={styles.box} accessibilityRole="alert">
      <Text style={styles.title}>{a.reminderTitle}</Text>
      <Text style={styles.text}>{a.reminderText}</Text>
      <View style={styles.actions}>
        <TextButton title={a.verify} onPress={onVerify} />
        <TextButton title={a.later} onPress={onDismiss} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  box: {
    backgroundColor: colors.warningSoft,
    borderLeftWidth: 4,
    borderLeftColor: colors.warning,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm,
  },
  title: { fontWeight: "700", color: colors.text },
  text: { color: colors.text, marginTop: 2 },
  actions: { flexDirection: "row", gap: spacing.lg },
});
