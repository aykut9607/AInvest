import { Pressable, StyleSheet, Text } from "react-native";
import { colors, spacing } from "../theme";

interface Props {
  title: string;
  onPress: () => void;
  disabled?: boolean;
  tone?: "primary" | "danger";
}

// small inline action (remove a row, mark as read) where the full-width PrimaryButton is too heavy
export default function TextButton({ title, onPress, disabled = false, tone = "primary" }: Props) {
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      hitSlop={8}
      accessibilityRole="button"
      style={({ pressed }) => [styles.button, (pressed || disabled) && styles.dimmed]}
    >
      <Text style={[styles.title, tone === "danger" && styles.danger]}>{title}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: { paddingVertical: spacing.xs, alignSelf: "flex-start" },
  dimmed: { opacity: 0.5 },
  title: { color: colors.primary, fontWeight: "600", fontSize: 14 },
  danger: { color: colors.danger },
});
