import { useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import Field from "../components/Field";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import ForgotPasswordScreen from "./ForgotPasswordScreen";
import { login, register } from "../api/identityApi";
import { colors, spacing } from "../theme";
import type { AuthSession } from "../types";

interface Props {
  onAuthenticated: (session: AuthSession) => void;
  // message carried over from the previous screen, e.g. "session expired"
  notice?: string;
}

export default function AuthScreen({ onAuthenticated, notice = "" }: Props) {
  const [mode, setMode] = useState<"login" | "register" | "forgot">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(notice);

  const isLogin = mode === "login";

  const handleSubmit = async () => {
    if (!email.trim() || !password) {
      setError("Email and password are required.");
      return;
    }
    // same rule as the Identity service (8-72 characters), checked here to save a round trip
    if (!isLogin && (password.length < 8 || password.length > 72)) {
      setError("Password must be between 8 and 72 characters.");
      return;
    }

    setLoading(true);
    setError("");
    try {
      const session = isLogin
        ? await login(email.trim(), password)
        : await register(email.trim(), password);
      onAuthenticated(session);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  if (mode === "forgot") {
    return <ForgotPasswordScreen onBack={() => setMode("login")} />;
  }

  return (
    <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
        <View style={styles.brand}>
          <Text style={styles.logo}>AInvest</Text>
          <Text style={styles.tagline}>Know your Financial IQ</Text>
        </View>

        <Text style={styles.heading}>{isLogin ? "Sign in" : "Create account"}</Text>

        <Field
          label="Email"
          value={email}
          onChangeText={setEmail}
          placeholder="demo@ainvest.dev"
          keyboardType="email-address"
        />
        <Field label="Password" value={password} onChangeText={setPassword} secureTextEntry />

        {error ? <Text style={styles.error}>{error}</Text> : null}

        <PrimaryButton title={isLogin ? "Sign in" : "Register"} onPress={handleSubmit} loading={loading} />
        {isLogin ? (
          <TextButton
            title="Forgot password?"
            onPress={() => {
              setMode("forgot");
              setError("");
            }}
          />
        ) : null}
        <PrimaryButton
          title={isLogin ? "No account? Register" : "Have an account? Sign in"}
          variant="outline"
          onPress={() => {
            setMode(isLogin ? "register" : "login");
            setError("");
          }}
        />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  container: { flexGrow: 1, justifyContent: "center", padding: spacing.xl },
  brand: { alignItems: "center", marginBottom: spacing.xl * 1.5 },
  logo: { fontSize: 36, fontWeight: "800", color: colors.primary },
  tagline: { fontSize: 15, color: colors.muted, marginTop: spacing.xs },
  heading: { fontSize: 22, fontWeight: "700", color: colors.text, marginBottom: spacing.lg },
  error: { color: colors.danger, marginBottom: spacing.sm },
});
