import { useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text } from "react-native";
import Field from "../components/Field";
import PrimaryButton from "../components/PrimaryButton";
import { forgotPassword, resetPassword } from "../api/identityApi";
import { colors, spacing } from "../theme";

interface Props {
  onBack: () => void;
}

// Forgot password: 1) e-mail -> Identity mails a 6-digit code (same answer whether or not the account exists),
// 2) code + new password -> password changed and every signed-in device signed out. Same flow as the web page.
export default function ForgotPasswordScreen({ onBack }: Props) {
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
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  const sendCode = () => {
    if (!email.trim()) {
      setError("Enter your e-mail address.");
      return;
    }
    void run(async () => {
      await forgotPassword(email.trim());
      setStep("code");
    });
  };

  const changePassword = () => {
    if (!/^\d{6}$/.test(code.trim())) {
      setError("The code has 6 digits.");
      return;
    }
    if (password.length < 8 || password.length > 72) {
      setError("Password must be between 8 and 72 characters.");
      return;
    }
    if (password !== confirm) {
      setError("The passwords do not match.");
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
        <Text style={styles.heading}>Forgot password</Text>
        {step === "email" ? (
          <>
            <Text style={styles.text}>Enter your account's e-mail address; we will send you a 6-digit code.</Text>
            <Field label="Email" value={email} onChangeText={setEmail} keyboardType="email-address" autoCapitalize="none" />
            {error ? <Text style={styles.error}>{error}</Text> : null}
            <PrimaryButton title="Send code" onPress={sendCode} loading={loading} />
          </>
        ) : null}
        {step === "code" ? (
          <>
            <Text style={styles.text}>
              If {email.trim()} has an account, a code is on its way. It is valid for 15 minutes; check the spam folder too.
            </Text>
            <Field label="Code" value={code} onChangeText={setCode} keyboardType="number-pad" maxLength={6} />
            <Field label="New password" value={password} onChangeText={setPassword} secureTextEntry />
            <Field label="New password (again)" value={confirm} onChangeText={setConfirm} secureTextEntry />
            {error ? <Text style={styles.error}>{error}</Text> : null}
            <PrimaryButton title="Change password" onPress={changePassword} loading={loading} />
            <PrimaryButton title="Send a new code" variant="outline" onPress={() => setStep("email")} />
          </>
        ) : null}
        {step === "done" ? (
          <Text style={styles.success}>Your password was changed and your other sessions were signed out. Sign in with the new password.</Text>
        ) : null}
        <PrimaryButton title="Back to sign in" variant="outline" onPress={onBack} />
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
