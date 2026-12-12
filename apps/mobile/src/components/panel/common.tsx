import { useEffect, useRef, useState } from "react";
import { ActivityIndicator, StyleSheet, Text, View } from "react-native";
import { PanelLoadError } from "../../api/panelApi";
import { errorText, type Strings } from "../../i18n";
import { colors, spacing } from "../../theme";
import TextButton from "../TextButton";

// shared pieces of the panel cards: a load hook, loading / error rows and the card subtitle

export interface LoadState<T> {
  // last successful result (kept while a reload is on the way); undefined = never loaded
  data: T | undefined;
  error: unknown;
  loading: boolean;
  reload: () => void;
}

// runs `load` on mount and whenever `key` changes (or reload() is called); a late answer of an older run is dropped
export function useLoad<T>(load: () => Promise<T>, key: string): LoadState<T> {
  const loadRef = useRef(load);
  loadRef.current = load;
  const [run, setRun] = useState(0);
  const [state, setState] = useState<{ data: T | undefined; error: unknown; loading: boolean }>({
    data: undefined,
    error: null,
    loading: true,
  });

  useEffect(() => {
    let active = true;
    setState((previous) => ({ ...previous, error: null, loading: true }));
    loadRef.current().then(
      (data) => {
        if (active) setState({ data, error: null, loading: false });
      },
      (error: unknown) => {
        if (active) setState((previous) => ({ data: previous.data, error, loading: false }));
      }
    );
    return () => {
      active = false;
    };
  }, [key, run]);

  return { ...state, reload: () => setRun((value) => value + 1) };
}

// the service's own message, else the card's "could not load" text; transport errors in the app's wording
export function loadErrorText(t: Strings, fallback: string, err: unknown): string {
  if (err instanceof PanelLoadError) return err.serverMessage ?? fallback;
  return `${fallback} ${errorText(t, err)}`;
}

export function Subtitle({ text }: { text: string }) {
  return <Text style={styles.subtitle}>{text}</Text>;
}

export function LoadingRow({ label }: { label: string }) {
  return (
    <View style={styles.row}>
      <ActivityIndicator color={colors.primary} />
      <Text style={styles.muted}>{label}</Text>
    </View>
  );
}

export function ErrorRow({ message, retryLabel, onRetry }: { message: string; retryLabel?: string; onRetry?: () => void }) {
  return (
    <View style={styles.error}>
      <Text style={styles.errorText}>{message}</Text>
      {onRetry && retryLabel ? <TextButton title={retryLabel} onPress={onRetry} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  subtitle: { color: colors.muted, fontSize: 13, marginTop: -spacing.sm, marginBottom: spacing.md },
  row: { flexDirection: "row", alignItems: "center", gap: spacing.sm, paddingVertical: spacing.sm },
  muted: { color: colors.muted },
  error: { backgroundColor: colors.dangerSoft, borderRadius: 10, padding: spacing.md, marginBottom: spacing.sm },
  errorText: { color: colors.danger },
});
