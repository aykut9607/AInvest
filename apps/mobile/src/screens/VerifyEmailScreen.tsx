import { useState } from "react";
import { ScrollView, StyleSheet, Text } from "react-native";
import Field from "../components/Field";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import { resendVerification, verifyEmail } from "../api/identityApi";
import { colors, spacing } from "../theme";

interface Props {
  email: string;
  onDone: () => void;
}

// shown right after registration: Identity mailed a 6-digit code. "Later" is allowed (same as the web page);
// a verified address is what makes "forgot password" reach the right person.
export default function VerifyEmailScreen({ email, onDone }: Props) {
  const [code, setCode] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");

  const submit = async () => {
    if (!/^\d{6}$/.test(code.trim())) {
      setError("The code has 6 digits.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      await verifyEmail(email, code.trim());
      onDone();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
      setLoading(false);
    }
  };

  const resend = async () => {
    setError("");
    try {
      await resendVerification(email);
      setInfo("A new code was sent.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
      <Text style={styles.heading}>Verify your e-mail</Text>
      <Text style={styles.text}>We sent a 6-digit code to {email} (valid for 15 minutes).</Text>
      <Field label="Code" value={code} onChangeText={setCode} keyboardType="number-pad" maxLength={6} />
      {info ? <Text style={styles.info}>{info}</Text> : null}
      {error ? <Text style={styles.error}>{error}</Text> : null}
      <PrimaryButton title="Verify" onPress={submit} loading={loading} />
      <PrimaryButton title="Send a new code" variant="outline" onPress={resend} />
      <TextButton title="Later" onPress={onDone} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, justifyContent: "center", padding: spacing.xl },
  heading: { fontSize: 22, fontWeight: "700", color: colors.text, marginBottom: spacing.lg },
  text: { color: colors.muted, marginBottom: spacing.md, lineHeight: 20 },
  info: { color: colors.success, marginBottom: spacing.sm },
  error: { color: colors.danger, marginBottom: spacing.sm },
});
