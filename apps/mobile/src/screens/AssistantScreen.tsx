import { useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
  type ScrollViewInstance,
} from "react-native";
import { ASSISTANT_QUESTION_MAX_LENGTH, askAssistant, type AskResponse } from "../api/assistantApi";
import { ApiError } from "../api/http";
import TextButton from "../components/TextButton";
import { errorText, useLanguage } from "../i18n";
import { assistantStrings } from "../i18n/assistant";
import { colors, spacing } from "../theme";
import type { AuthSession } from "../types";

interface Props {
  session: AuthSession;
}

// one question and what came back for it; the history lives in this screen's state only
type Entry =
  | { id: number; question: string; status: "pending" }
  | { id: number; question: string; status: "answered"; response: AskResponse }
  | { id: number; question: string; status: "failed"; error: unknown };

let nextId = 1;

// trims and collapses whitespace; an empty question is not sent
function normalizeQuestion(text: string): string | null {
  const question = text.replace(/\s+/g, " ").trim();
  return question.length > 0 ? question.slice(0, ASSISTANT_QUESTION_MAX_LENGTH) : null;
}

// Assistant: questions answered from the user's own data (POST /ai/assistant/ask through the gateway).
// The session is read by authorizedRequest; the prop stays for the tab contract in App.tsx.
export default function AssistantScreen(_props: Props) {
  const { lang, t } = useLanguage();
  const s = assistantStrings[lang];
  const [entries, setEntries] = useState<Entry[]>([]);
  const [draft, setDraft] = useState("");
  // epoch ms until which the gateway's 10-per-minute limit blocks sending; null = not limited
  const [blockedUntil, setBlockedUntil] = useState<number | null>(null);
  const [now, setNow] = useState(() => Date.now());
  const scrollRef = useRef<ScrollViewInstance>(null);
  const mounted = useRef(true);
  // set synchronously, so a second tap before the next render cannot send a second request
  const inFlight = useRef(false);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
    };
  }, []);

  // countdown of the rate-limit wait; the block lifts on its own when it runs out
  useEffect(() => {
    if (blockedUntil === null) return;
    const timer = setInterval(() => {
      const current = Date.now();
      setNow(current);
      if (current >= blockedUntil) setBlockedUntil(null);
    }, 1000);
    return () => clearInterval(timer);
  }, [blockedUntil]);

  const pending = entries.some((entry) => entry.status === "pending");
  const blocked = pending || blockedUntil !== null;
  const secondsLeft = blockedUntil === null ? null : Math.max(1, Math.ceil((blockedUntil - now) / 1000));

  const ask = async (text: string) => {
    const question = normalizeQuestion(text);
    if (inFlight.current || blockedUntil !== null || question === null) return;
    inFlight.current = true;
    const id = nextId++;
    setEntries((list) => [...list, { id, question, status: "pending" }]);
    setDraft("");

    try {
      const response = await askAssistant(question);
      if (!mounted.current) return;
      setEntries((list) => list.map((e) => (e.id === id ? { id, question, status: "answered", response } : e)));
    } catch (err) {
      if (!mounted.current) return;
      if (err instanceof ApiError && err.code === "tooManyRequests") {
        // the gateway allows 10 AI requests a minute per user: the question goes back into the input
        const seconds = err.detail.retryAfterSeconds ?? 60;
        setEntries((list) => list.filter((e) => e.id !== id));
        setDraft(question);
        setNow(Date.now());
        setBlockedUntil(Date.now() + seconds * 1000);
        return;
      }
      setEntries((list) => list.map((e) => (e.id === id ? { id, question, status: "failed", error: err } : e)));
    } finally {
      inFlight.current = false;
    }
  };

  const clear = () => {
    if (pending) return;
    setEntries([]);
  };

  const note = (response: AskResponse): { tone: "info" | "warning"; text: string } | null => {
    if (response.fallbackReason === "BLOCKED_INPUT") return { tone: "warning", text: s.blockedNote };
    if (response.fallbackReason === "DATA_UNAVAILABLE") return { tone: "warning", text: s.dataUnavailableNote };
    if (response.intents.includes("MARKET_PRICE")) return { tone: "info", text: s.marketPriceNote };
    return null;
  };

  const canSend = !blocked && normalizeQuestion(draft) !== null;

  return (
    <KeyboardAvoidingView style={styles.fill} behavior={Platform.OS === "ios" ? "padding" : "height"}>
      <ScrollView
        ref={scrollRef}
        style={styles.fill}
        contentContainerStyle={styles.content}
        keyboardShouldPersistTaps="handled"
        onContentSizeChange={() => scrollRef.current?.scrollToEnd({ animated: true })}
      >
        <View style={styles.header}>
          <Text style={styles.title}>{s.title}</Text>
          {entries.length > 0 && !pending ? <TextButton title={s.clear} onPress={clear} /> : null}
        </View>
        {entries.length === 0 ? <Text style={styles.intro}>{s.intro}</Text> : null}

        {entries.map((entry) => (
          <View key={entry.id} style={styles.turn}>
            <View style={[styles.bubble, styles.userBubble]}>
              <Text style={styles.userText}>{entry.question}</Text>
            </View>

            {entry.status === "pending" ? (
              <View style={[styles.bubble, styles.botBubble, styles.thinking]}>
                <ActivityIndicator color={colors.primary} />
                <Text style={styles.thinkingText}>{s.thinking}</Text>
              </View>
            ) : entry.status === "failed" ? (
              <View style={[styles.bubble, styles.errorBubble]}>
                <Text style={styles.errorText}>{errorText(t, entry.error)}</Text>
                {!blocked ? <TextButton title={s.retry} onPress={() => void ask(entry.question)} /> : null}
              </View>
            ) : (
              <View style={[styles.bubble, styles.botBubble]}>
                {entry.response.fallbackUsed || entry.response.intents.length > 0 ? (
                  <View style={styles.badges}>
                    {entry.response.fallbackUsed ? (
                      <Text style={[styles.badge, styles.templateBadge]}>{s.templateBadge}</Text>
                    ) : null}
                    {entry.response.intents.map((intent) => (
                      <Text key={intent} style={styles.badge}>
                        {s.intents[intent] ?? intent}
                      </Text>
                    ))}
                  </View>
                ) : null}
                {/* the AI answers in Turkish whatever the UI language: shown as sent */}
                <Text style={styles.answer}>{entry.response.answer}</Text>
                {(() => {
                  const n = note(entry.response);
                  return n ? (
                    <Text style={[styles.note, n.tone === "warning" ? styles.noteWarning : styles.noteInfo]}>{n.text}</Text>
                  ) : null;
                })()}
              </View>
            )}
          </View>
        ))}

        <Text style={styles.sectionLabel}>{s.suggestionsTitle}</Text>
        <View style={styles.chips}>
          {s.suggestions.map((question) => (
            <Pressable
              key={question}
              onPress={() => void ask(question)}
              disabled={blocked}
              accessibilityRole="button"
              style={({ pressed }) => [styles.chip, (pressed || blocked) && styles.dimmed]}
            >
              <Text style={styles.chipText}>{question}</Text>
            </Pressable>
          ))}
        </View>
      </ScrollView>

      {secondsLeft !== null ? <Text style={styles.rateLimit}>{s.rateLimited(secondsLeft)}</Text> : null}

      <View style={styles.composer}>
        <TextInput
          style={styles.input}
          value={draft}
          onChangeText={setDraft}
          placeholder={s.placeholder}
          placeholderTextColor={colors.placeholder}
          maxLength={ASSISTANT_QUESTION_MAX_LENGTH}
          multiline
          editable={!pending}
        />
        <Pressable
          onPress={() => void ask(draft)}
          disabled={!canSend}
          accessibilityRole="button"
          accessibilityLabel={s.send}
          style={({ pressed }) => [styles.send, (!canSend || pressed) && styles.dimmed]}
        >
          {pending ? (
            <ActivityIndicator color={colors.primaryText} />
          ) : (
            <Text style={styles.sendText}>{s.send}</Text>
          )}
        </Pressable>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.lg, paddingBottom: spacing.xl },
  header: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: spacing.sm },
  title: { fontSize: 22, fontWeight: "700", color: colors.text },
  intro: { fontSize: 14, color: colors.muted, marginBottom: spacing.lg, lineHeight: 20 },
  turn: { marginBottom: spacing.md },
  bubble: { borderRadius: 14, padding: spacing.md, maxWidth: "90%", marginBottom: spacing.sm },
  userBubble: { backgroundColor: colors.primary, alignSelf: "flex-end" },
  userText: { color: colors.primaryText, fontSize: 15, lineHeight: 21 },
  botBubble: { backgroundColor: colors.card, borderWidth: 1, borderColor: colors.border, alignSelf: "flex-start" },
  thinking: { flexDirection: "row", alignItems: "center", gap: spacing.sm },
  thinkingText: { flexShrink: 1, color: colors.muted, fontSize: 14 },
  errorBubble: { backgroundColor: colors.dangerSoft, alignSelf: "flex-start" },
  errorText: { color: colors.danger, fontSize: 14 },
  answer: { color: colors.text, fontSize: 15, lineHeight: 22 },
  badges: { flexDirection: "row", flexWrap: "wrap", gap: spacing.xs, marginBottom: spacing.sm },
  badge: {
    fontSize: 11,
    fontWeight: "600",
    color: colors.muted,
    backgroundColor: colors.track,
    borderRadius: 8,
    paddingHorizontal: spacing.sm,
    paddingVertical: 2,
    overflow: "hidden",
  },
  templateBadge: { color: colors.warning, backgroundColor: colors.warningSoft },
  note: { fontSize: 13, marginTop: spacing.sm, borderRadius: 8, padding: spacing.sm, overflow: "hidden" },
  noteWarning: { color: colors.warning, backgroundColor: colors.warningSoft },
  noteInfo: { color: colors.muted, backgroundColor: colors.track },
  sectionLabel: { fontSize: 13, color: colors.muted, fontWeight: "500", marginTop: spacing.sm, marginBottom: spacing.sm },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  chip: {
    borderWidth: 1,
    borderColor: colors.primary,
    borderRadius: 16,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.xs + 2,
    backgroundColor: colors.card,
  },
  chipText: { color: colors.primary, fontSize: 13 },
  dimmed: { opacity: 0.5 },
  rateLimit: {
    fontSize: 13,
    color: colors.warning,
    backgroundColor: colors.warningSoft,
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.sm,
  },
  composer: {
    flexDirection: "row",
    alignItems: "flex-end",
    gap: spacing.sm,
    padding: spacing.sm,
    borderTopWidth: 1,
    borderTopColor: colors.border,
    backgroundColor: colors.card,
  },
  input: {
    flex: 1,
    maxHeight: 120,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 10,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm,
    fontSize: 15,
    color: colors.text,
    backgroundColor: colors.background,
  },
  send: {
    backgroundColor: colors.primary,
    borderRadius: 10,
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.sm + 2,
    minWidth: 72,
    alignItems: "center",
  },
  sendText: { color: colors.primaryText, fontWeight: "600", fontSize: 15 },
});
