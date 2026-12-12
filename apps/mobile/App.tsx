import { useEffect, useState } from "react";
import { BackHandler, StyleSheet, Text, View } from "react-native";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import AdminScreen from "./src/screens/AdminScreen";
import AuthScreen from "./src/screens/AuthScreen";
import NotificationsScreen from "./src/screens/NotificationsScreen";
import ProfileScreen from "./src/screens/ProfileScreen";
import ResultScreen from "./src/screens/ResultScreen";
import VerifyEmailScreen from "./src/screens/VerifyEmailScreen";
import { getLatestIq } from "./src/api/financeApi";
import { onSessionExpired, setSession as storeSession } from "./src/api/session";
import { colors, segmentColor, spacing } from "./src/theme";
import type { AuthSession, IqResult, Segment } from "./src/types";

// advisor, 12 Dec: the latest Financial IQ stays on screen above every user screen
function IqBar({ iq }: { iq: { score: number; segment: Segment } | null | undefined }) {
  if (iq === undefined) return null;
  return (
    <View style={styles.iqBar}>
      <Text style={styles.iqBarBrand}>AInvest</Text>
      {iq ? (
        <Text style={[styles.iqBarScore, { color: segmentColor[iq.segment] }]}>
          IQ {iq.score} · {iq.segment}
        </Text>
      ) : (
        <Text style={styles.iqBarEmpty}>IQ not calculated yet</Text>
      )}
    </View>
  );
}

// a handful of screens, so a small state machine replaces a navigation library
export default function App() {
  const [session, setSession] = useState<AuthSession | null>(null);
  const [result, setResult] = useState<IqResult | null>(null);
  // notifications screen, opened from the profile screen
  const [showNotifications, setShowNotifications] = useState(false);
  // shown on the sign-in screen after the session ran out (refresh token rejected)
  const [notice, setNotice] = useState("");
  // after registration the verification screen comes first, until the code is entered or "Later" is pressed
  const [verifyPending, setVerifyPending] = useState(false);
  // latest IQ for the top bar: undefined = unknown / unreachable, null = nothing calculated yet
  const [headerIq, setHeaderIq] = useState<{ score: number; segment: Segment } | null | undefined>(undefined);
  const isAdmin = session?.role === "ADMIN";

  // re-read on sign-in and whenever the user moves between screens (a new calculation shows up at once)
  useEffect(() => {
    if (!session || isAdmin) return;
    let cancelled = false;
    getLatestIq(session.userId).then(
      (iq) => {
        if (!cancelled) setHeaderIq(iq);
      },
      () => {
        if (!cancelled) setHeaderIq(undefined);
      }
    );
    return () => {
      cancelled = true;
    };
  }, [session, isAdmin, result, showNotifications]);

  // the API layer refreshes the access token by itself; only when that fails does the user sign in again
  useEffect(() => {
    onSessionExpired(() => {
      setResult(null);
      setShowNotifications(false);
      setVerifyPending(false);
      setHeaderIq(undefined);
      setSession(null);
      setNotice("Your session has expired. Please sign in again.");
    });
    return () => onSessionExpired(null);
  }, []);

  const signIn = (newSession: AuthSession) => {
    storeSession(newSession);
    setNotice("");
    setVerifyPending(newSession.emailVerified === false);
    setSession(newSession);
  };

  // Android back button: result or notifications -> profile, otherwise default behaviour (leave the app)
  useEffect(() => {
    const subscription = BackHandler.addEventListener("hardwareBackPress", () => {
      if (result) {
        setResult(null);
        return true;
      }
      if (showNotifications) {
        setShowNotifications(false);
        return true;
      }
      return false;
    });
    return () => subscription.remove();
  }, [result, showNotifications]);

  const logout = () => {
    storeSession(null);
    setResult(null);
    setShowNotifications(false);
    setVerifyPending(false);
    setHeaderIq(undefined);
    setSession(null);
  };

  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.root}>
        <StatusBar style="dark" />
        {session && !isAdmin && !verifyPending ? <IqBar iq={headerIq} /> : null}
        {!session ? (
          <AuthScreen onAuthenticated={signIn} notice={notice} />
        ) : isAdmin ? (
          <AdminScreen onLogout={logout} />
        ) : verifyPending ? (
          <VerifyEmailScreen email={session.email} onDone={() => setVerifyPending(false)} />
        ) : result ? (
          <ResultScreen result={result} onEditProfile={() => setResult(null)} />
        ) : showNotifications ? (
          <NotificationsScreen session={session} onBack={() => setShowNotifications(false)} />
        ) : (
          <ProfileScreen
            session={session}
            onCalculated={setResult}
            onLogout={logout}
            onOpenNotifications={() => setShowNotifications(true)}
          />
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.background },
  iqBar: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.sm,
    backgroundColor: colors.card,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  iqBarBrand: { fontWeight: "800", color: colors.primary },
  iqBarScore: { fontWeight: "800" },
  iqBarEmpty: { color: colors.muted },
});
