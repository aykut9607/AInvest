import { useEffect, useState } from "react";
import { ActivityIndicator, BackHandler, KeyboardAvoidingView, StyleSheet, Text, View } from "react-native";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import TabBar, { type Tab } from "./src/components/TabBar";
import VerifyReminder from "./src/components/VerifyReminder";
import AdminScreen from "./src/screens/AdminScreen";
import AssistantScreen from "./src/screens/AssistantScreen";
import AuthScreen from "./src/screens/AuthScreen";
import MarketScreen from "./src/screens/MarketScreen";
import NotificationsScreen from "./src/screens/NotificationsScreen";
import PortfolioScreen from "./src/screens/PortfolioScreen";
import ProfileScreen from "./src/screens/ProfileScreen";
import ResultScreen from "./src/screens/ResultScreen";
import VerifyEmailScreen from "./src/screens/VerifyEmailScreen";
import { getLatestIq } from "./src/api/financeApi";
import { resumeSession } from "./src/api/resumeSession";
import { getSession, onSessionExpired, setSession as storeSession } from "./src/api/session";
import { LanguageProvider, useLanguage } from "./src/i18n";
import { colors, segmentColor, spacing } from "./src/theme";
import type { AuthSession, IqResult, Segment } from "./src/types";

type HeaderIq = { score: number; segment: Segment } | null | undefined;

// advisor, 12 Dec: the latest Financial IQ stays on screen above every user screen
function IqBar({ iq }: { iq: HeaderIq }) {
  const { t } = useLanguage();
  if (iq === undefined) return null;
  return (
    <View style={styles.iqBar}>
      <Text style={styles.iqBarBrand}>AInvest</Text>
      {iq ? (
        <Text style={[styles.iqBarScore, { color: segmentColor[iq.segment] }]}>
          IQ {iq.score} · {t.segments[iq.segment] ?? iq.segment}
        </Text>
      ) : (
        <Text style={styles.iqBarEmpty}>{t.iqNotCalculated}</Text>
      )}
    </View>
  );
}

// six screens behind a bottom tab bar (admin: one screen); a small state machine instead of a navigation library
export default function App() {
  const [session, setSession] = useState<AuthSession | null>(null);
  // the result of the last "save & calculate"; the panel loads the latest score itself when there is none
  const [result, setResult] = useState<IqResult | null>(null);
  const [tab, setTab] = useState<Tab>("profile");
  // the sign-in screen says why after the session ran out (refresh token rejected)
  const [sessionExpired, setSessionExpired] = useState(false);
  // bumped when the notifications tab is left, so the profile's unread badge is fetched again
  const [inboxVersion, setInboxVersion] = useState(0);
  // right after registration the verification screen comes first, until the code or "Later"; from the reminder
  // it opens again with a fresh code (verifySendCode)
  const [verifyPending, setVerifyPending] = useState(false);
  const [verifySendCode, setVerifySendCode] = useState(false);
  // "Later" on the reminder hides it until the app is started again
  const [reminderDismissed, setReminderDismissed] = useState(false);
  // true while the stored refresh token is traded for a new pair at start-up
  const [restoring, setRestoring] = useState(true);
  // latest IQ for the top bar: undefined = unknown / unreachable, null = nothing calculated yet
  const [headerIq, setHeaderIq] = useState<HeaderIq>(undefined);
  // cash changed on the notifications screen after a spending; the profile form (still mounted) takes it over
  const [savedCash, setSavedCash] = useState<{ amount: number } | null>(null);
  const isAdmin = session?.role === "ADMIN";

  // re-read on sign-in and whenever the user moves between tabs (a new calculation shows up at once)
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
  }, [session, isAdmin, result, tab]);

  const openTab = (next: Tab) => {
    if (tab === "notifications" && next !== "notifications") setInboxVersion((v) => v + 1);
    setTab(next);
  };

  const reset = () => {
    setResult(null);
    setSavedCash(null);
    setTab("profile");
    setVerifyPending(false);
    setVerifySendCode(false);
    setReminderDismissed(false);
    setHeaderIq(undefined);
    setSession(null);
  };

  // the API layer refreshes the access token by itself; only when that fails does the user sign in again
  useEffect(() => {
    onSessionExpired(() => {
      reset();
      setSessionExpired(true);
    });
    return () => onSessionExpired(null);
  }, []);

  // isNew: just registered, so the verification screen opens once; a later sign-in only gets the reminder
  const signIn = (newSession: AuthSession, isNew = false) => {
    storeSession(newSession);
    setSessionExpired(false);
    setTab("profile");
    setVerifySendCode(false);
    setVerifyPending(isNew && newSession.emailVerified === false);
    setSession(newSession);
  };

  // opens signed in when the device still holds an accepted refresh token
  useEffect(() => {
    let cancelled = false;
    resumeSession()
      .then((resumed) => {
        if (!cancelled && resumed) signIn(resumed);
      })
      .finally(() => {
        if (!cancelled) setRestoring(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const verificationDone = (verified: boolean) => {
    setVerifyPending(false);
    setVerifySendCode(false);
    if (verified && session) {
      // the API layer may have refreshed the tokens meanwhile: start from its copy
      const updated = { ...(getSession() ?? session), emailVerified: true };
      storeSession(updated);
      setSession(updated);
    }
  };

  // Android back button: any tab -> profile, on the profile the default behaviour (leave the app)
  useEffect(() => {
    const subscription = BackHandler.addEventListener("hardwareBackPress", () => {
      if (session && !isAdmin && !verifyPending && tab !== "profile") {
        openTab("profile");
        return true;
      }
      return false;
    });
    return () => subscription.remove();
  }, [session, isAdmin, verifyPending, tab]);

  const logout = () => {
    storeSession(null);
    reset();
  };

  const showCalculated = (calculated: IqResult) => {
    setResult(calculated);
    setTab("panel");
  };

  return (
    <LanguageProvider>
      <SafeAreaProvider>
        <SafeAreaView style={styles.root}>
          <StatusBar style="dark" />
          {/* The app draws edge to edge, so Android does not resize the window for the keyboard. This view measures
              itself against its parent only: it has to stay here, at the top of the screen, to get the overlap right;
              inside a screen (below the IQ bar) the bottom of the content stays under the keyboard. */}
          <KeyboardAvoidingView style={styles.fill} behavior="padding">
            {restoring ? (
              <View style={styles.splash}>
                <Text style={styles.splashBrand}>AInvest</Text>
                <ActivityIndicator color={colors.primary} />
              </View>
            ) : !session ? (
              <AuthScreen onAuthenticated={signIn} sessionExpired={sessionExpired} />
            ) : isAdmin ? (
              <AdminScreen onLogout={logout} />
            ) : verifyPending ? (
              <VerifyEmailScreen email={session.email} onDone={verificationDone} sendOnOpen={verifySendCode} />
            ) : (
              <>
                <IqBar iq={headerIq} />
                {session.emailVerified === false && !reminderDismissed ? (
                  <VerifyReminder
                    onVerify={() => {
                      setVerifySendCode(true);
                      setVerifyPending(true);
                    }}
                    onDismiss={() => setReminderDismissed(true)}
                  />
                ) : null}
                <View style={styles.fill}>
                  {/* the profile stays mounted under the other tabs, so unsaved edits survive a visit to them */}
                  <View style={[styles.fill, tab !== "profile" && styles.hidden]}>
                    <ProfileScreen
                      session={session}
                      inboxVersion={inboxVersion}
                      savedCash={savedCash}
                      onCalculated={showCalculated}
                      onLogout={logout}
                      onOpenNotifications={() => openTab("notifications")}
                    />
                  </View>
                  {/* the assistant stays mounted too, so the conversation survives switching tabs */}
                  <View style={[styles.fill, tab !== "assistant" && styles.hidden]}>
                    <AssistantScreen session={session} />
                  </View>
                  {tab === "panel" ? (
                    <ResultScreen session={session} result={result} onEditProfile={() => openTab("profile")} />
                  ) : tab === "portfolio" ? (
                    <PortfolioScreen session={session} />
                  ) : tab === "market" ? (
                    <MarketScreen session={session} />
                  ) : tab === "notifications" ? (
                    <NotificationsScreen
                      session={session}
                      onBack={() => openTab("profile")}
                      onCashUpdated={(amount) => setSavedCash({ amount })}
                      onCalculated={setResult}
                    />
                  ) : null}
                </View>
                <TabBar active={tab} onChange={openTab} />
              </>
            )}
          </KeyboardAvoidingView>
        </SafeAreaView>
      </SafeAreaProvider>
    </LanguageProvider>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.background },
  fill: { flex: 1 },
  hidden: { display: "none" },
  splash: { flex: 1, alignItems: "center", justifyContent: "center", gap: spacing.md },
  splashBrand: { fontSize: 32, fontWeight: "800", color: colors.primary },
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
