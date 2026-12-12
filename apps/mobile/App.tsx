import { useEffect, useState } from "react";
import { BackHandler, StyleSheet, View } from "react-native";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import TabBar, { type Tab } from "./src/components/TabBar";
import AssistantScreen from "./src/screens/AssistantScreen";
import AuthScreen from "./src/screens/AuthScreen";
import MarketScreen from "./src/screens/MarketScreen";
import NotificationsScreen from "./src/screens/NotificationsScreen";
import PortfolioScreen from "./src/screens/PortfolioScreen";
import ProfileScreen from "./src/screens/ProfileScreen";
import ResultScreen from "./src/screens/ResultScreen";
import { onSessionExpired, setSession as storeSession } from "./src/api/session";
import { LanguageProvider } from "./src/i18n";
import { colors } from "./src/theme";
import type { AuthSession, IqResult } from "./src/types";

// six screens behind a bottom tab bar; a small state machine instead of a navigation library
export default function App() {
  const [session, setSession] = useState<AuthSession | null>(null);
  // the result of the last "save & calculate"; the panel loads the latest score itself when there is none
  const [result, setResult] = useState<IqResult | null>(null);
  const [tab, setTab] = useState<Tab>("profile");
  // the sign-in screen says why after the session ran out (refresh token rejected)
  const [sessionExpired, setSessionExpired] = useState(false);
  // bumped when the notifications tab is left, so the profile's unread badge is fetched again
  const [inboxVersion, setInboxVersion] = useState(0);

  const openTab = (next: Tab) => {
    if (tab === "notifications" && next !== "notifications") setInboxVersion((v) => v + 1);
    setTab(next);
  };

  const reset = () => {
    setResult(null);
    setTab("profile");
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

  const signIn = (newSession: AuthSession) => {
    storeSession(newSession);
    setSessionExpired(false);
    setTab("profile");
    setSession(newSession);
  };

  // Android back button: any tab -> profile, on the profile the default behaviour (leave the app)
  useEffect(() => {
    const subscription = BackHandler.addEventListener("hardwareBackPress", () => {
      if (session && tab !== "profile") {
        openTab("profile");
        return true;
      }
      return false;
    });
    return () => subscription.remove();
  }, [session, tab]);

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
          {!session ? (
            <AuthScreen onAuthenticated={signIn} sessionExpired={sessionExpired} />
          ) : (
            <>
              <View style={styles.fill}>
                {/* the profile stays mounted under the other tabs, so unsaved edits survive a visit to them */}
                <View style={[styles.fill, tab !== "profile" && styles.hidden]}>
                  <ProfileScreen
                    session={session}
                    inboxVersion={inboxVersion}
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
                  <NotificationsScreen session={session} onBack={() => openTab("profile")} />
                ) : null}
              </View>
              <TabBar active={tab} onChange={openTab} />
            </>
          )}
        </SafeAreaView>
      </SafeAreaProvider>
    </LanguageProvider>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.background },
  fill: { flex: 1 },
  hidden: { display: "none" },
});
