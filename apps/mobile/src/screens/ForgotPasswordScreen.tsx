import { useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text } from "react-native";
import Field from "../components/Field";
import PrimaryButton from "../components/PrimaryButton";
import { forgotPassword, resetPassword } from "../api/identityApi";
import { errorText, useLanguage } from "../i18n";
import { colors, spacing } from "../theme";

interface Props {
  onBack: () => void;
}

// Forgot password: 1) e-mail -> Identity mails a 6-digit code (same answer whether or not the account exists),
// 2) code + new password -> password changed and every signed-in device signed out. Same flow as the web page.
export default function ForgotPasswordScreen({ onBack }: Props) {
  const { t } = useLanguage();
  const a = t.account;
  const [step, setStep] = useState<"email" | "code" | "done">("email");
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const run = async (action: () => Promise<void>) => {
    setLoading(true);
    setError("");
    try {
      await action();
    } catch (err) {
      setError(errorText(t, err));
    } finally {
      setLoading(false);
    }
  };

  const sendCode = () => {
    if (!email.trim()) {
      setError(a.enterEmail);
      return;
    }
    void run(async () => {
      await forgotPassword(email.trim());
      setStep("code");
    });
  };

  const changePassword = () => {
    if (!/^\d{6}$/.test(code.trim())) {
      setError(a.codeSixDigits);
      return;
    }
    if (password.length < 8 || password.length > 72) {
      setError(t.passwordLength);
      return;
    }
    if (password !== confirm) {
      setError(a.passwordsDiffer);
      return;
    }
    void run(async () => {
      await resetPassword(email.trim(), code.trim(), password);
      setStep("done");
    });
  };

  return (
    <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
        <Text style={styles.heading}>{a.forgotTitle}</Text>
        {step === "email" ? (
          <>
            <Text style={styles.text}>{a.forgotIntro}</Text>
            <Field label={t.email} value={email} onChangeText={setEmail} keyboardType="email-address" autoCapitalize="none" />
            {error ? <Text style={styles.error}>{error}</Text> : null}
            <PrimaryButton title={a.sendCode} onPress={sendCode} loading={loading} />
          </>
        ) : null}
        {step === "code" ? (
          <>
            <Text style={styles.text}>{a.codeSent(email.trim())}</Text>
            <Field label={a.code} value={code} onChangeText={setCode} keyboardType="number-pad" maxLength={6} />
            <Field label={a.newPassword} value={password} onChangeText={setPassword} secureTextEntry />
            <Field label={a.newPasswordAgain} value={confirm} onChangeText={setConfirm} secureTextEntry />
            {error ? <Text style={styles.error}>{error}</Text> : null}
            <PrimaryButton title={a.changePassword} onPress={changePassword} loading={loading} />
            <PrimaryButton title={a.sendNewCode} variant="outline" onPress={() => setStep("email")} />
          </>
        ) : null}
        {step === "done" ? (
          <Text style={styles.success}>{a.passwordChanged}</Text>
        ) : null}
        <PrimaryButton title={a.backToSignIn} variant="outline" onPress={onBack} />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  container: { flexGrow: 1, justifyContent: "center", padding: spacing.xl },
  heading: { fontSize: 22, fontWeight: "700", color: colors.text, marginBottom: spacing.lg },
  text: { color: colors.muted, marginBottom: spacing.md, lineHeight: 20 },
  error: { color: colors.danger, marginBottom: spacing.sm },
  success: { color: colors.success, fontWeight: "600", marginBottom: spacing.lg, lineHeight: 20 },
});
