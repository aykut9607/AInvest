import { useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import Field from "../components/Field";
import LanguageToggle from "../components/LanguageToggle";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import ForgotPasswordScreen from "./ForgotPasswordScreen";
import { login, register } from "../api/identityApi";
import { errorText, useLanguage } from "../i18n";
import { colors, spacing } from "../theme";
import type { AuthSession } from "../types";

interface Props {
  // isNew: the account was just registered (the app then asks for the e-mailed code once)
  onAuthenticated: (session: AuthSession, isNew: boolean) => void;
  // the previous session ran out: say so until the user acts
  sessionExpired?: boolean;
}

export default function AuthScreen({ onAuthenticated, sessionExpired = false }: Props) {
  const { t } = useLanguage();
  const [mode, setMode] = useState<"login" | "register" | "forgot">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showExpired, setShowExpired] = useState(sessionExpired);
  const shownError = error || (showExpired ? t.errors.sessionExpired({}) : "");

  const isLogin = mode === "login";

  const handleSubmit = async () => {
    setShowExpired(false);
    if (!email.trim() || !password) {
      setError(t.emailPasswordRequired);
      return;
    }
    // same rule as the Identity service (8-72 characters), checked here to save a round trip
    if (!isLogin && (password.length < 8 || password.length > 72)) {
      setError(t.passwordLength);
      return;
    }

    setLoading(true);
    setError("");
    try {
      const session = isLogin
        ? await login(email.trim(), password)
        : await register(email.trim(), password);
      onAuthenticated(session, !isLogin);
    } catch (err) {
      setError(errorText(t, err));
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
        <View style={styles.toggle}>
          <LanguageToggle />
        </View>
        <View style={styles.brand}>
          <Text style={styles.logo}>AInvest</Text>
          <Text style={styles.tagline}>{t.tagline}</Text>
        </View>

        <Text style={styles.heading}>{isLogin ? t.signIn : t.createAccount}</Text>

        <Field
          label={t.email}
          value={email}
          onChangeText={setEmail}
          placeholder="demo@ainvest.dev"
          keyboardType="email-address"
        />
        <Field label={t.password} value={password} onChangeText={setPassword} secureTextEntry />

        {shownError ? <Text style={styles.error}>{shownError}</Text> : null}

        <PrimaryButton title={isLogin ? t.signIn : t.register} onPress={handleSubmit} loading={loading} />
        {isLogin ? (
          <TextButton
            title={t.forgotPassword}
            onPress={() => {
              setMode("forgot");
              setError("");
              setShowExpired(false);
            }}
          />
        ) : null}
        <PrimaryButton
          title={isLogin ? t.switchToRegister : t.switchToSignIn}
          variant="outline"
          onPress={() => {
            setMode(isLogin ? "register" : "login");
            setError("");
            setShowExpired(false);
          }}
        />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  container: { flexGrow: 1, justifyContent: "center", padding: spacing.xl },
  toggle: { alignItems: "center", marginBottom: spacing.lg },
  brand: { alignItems: "center", marginBottom: spacing.xl * 1.5 },
  logo: { fontSize: 36, fontWeight: "800", color: colors.primary },
  tagline: { fontSize: 15, color: colors.muted, marginTop: spacing.xs },
  heading: { fontSize: 22, fontWeight: "700", color: colors.text, marginBottom: spacing.lg },
  error: { color: colors.danger, marginBottom: spacing.sm },
});
