import { useState } from "react";
import { ScrollView, StyleSheet, Text } from "react-native";
import Field from "../components/Field";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import { resendVerification, verifyEmail } from "../api/identityApi";
import { errorText, useLanguage } from "../i18n";
import { colors, spacing } from "../theme";

interface Props {
  email: string;
  onDone: () => void;
}

// shown right after registration: Identity mailed a 6-digit code. "Later" is allowed (same as the web page);
// a verified address is what makes "forgot password" reach the right person.
export default function VerifyEmailScreen({ email, onDone }: Props) {
  const { t } = useLanguage();
  const a = t.account;
  const [code, setCode] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");

  const submit = async () => {
    if (!/^\d{6}$/.test(code.trim())) {
      setError(a.codeSixDigits);
      return;
    }
    setLoading(true);
    setError("");
    try {
      await verifyEmail(email, code.trim());
      onDone();
    } catch (err) {
      setError(errorText(t, err));
      setLoading(false);
    }
  };

  const resend = async () => {
    setError("");
    try {
      await resendVerification(email);
      setInfo(a.newCodeSent);
    } catch (err) {
      setError(errorText(t, err));
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
      <Text style={styles.heading}>{a.verifyTitle}</Text>
      <Text style={styles.text}>{a.verifyIntro(email)}</Text>
      <Field label={a.code} value={code} onChangeText={setCode} keyboardType="number-pad" maxLength={6} />
      {info ? <Text style={styles.info}>{info}</Text> : null}
      {error ? <Text style={styles.error}>{error}</Text> : null}
      <PrimaryButton title={a.verify} onPress={submit} loading={loading} />
      <PrimaryButton title={a.sendNewCode} variant="outline" onPress={resend} />
      <TextButton title={a.later} onPress={onDone} />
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
