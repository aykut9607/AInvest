import { StyleSheet, Text, View } from "react-native";
import { getProfile } from "../../api/financeApi";
import { useLanguage } from "../../i18n";
import { panelStrings } from "../../i18n/panel";
import { colors, spacing } from "../../theme";
import Card from "../Card";
import { ErrorRow, LoadingRow, Subtitle, loadErrorText, useLoad } from "./common";

const QUESTIONS = ["billsOnTime", "minimumPaymentMonths", "latePayments"] as const;

interface Props {
  userId: string;
  reloadKey: string;
}

// The user's own payment habit answers from the saved profile (GET /api/Profiles/{userId}), shown as given.
// Nothing is scored here: payment habits are not part of the IQ score yet. The app does not edit them (the web does).
export default function PaymentHabitsCard({ userId, reloadKey }: Props) {
  const { t, lang } = useLanguage();
  const p = panelStrings[lang];
  const profile = useLoad(() => getProfile(userId), `${userId}|${reloadKey}`);

  let body;
  if (profile.data !== undefined) {
    // an unknown value (a newer server may add options) counts as not answered
    const rows = QUESTIONS.map((key) => {
      const value = profile.data?.[key];
      return { key, question: p.habitQuestions[key], answer: value ? p.habitAnswers[key][value] ?? null : null };
    });
    body = rows.every((row) => row.answer === null) ? (
      <Text style={styles.muted}>{p.habitsEmpty}</Text>
    ) : (
      rows.map((row) => (
        <View key={row.key} style={styles.row}>
          <Text style={styles.question}>{row.question}</Text>
          <Text style={styles.answer}>{row.answer ?? p.notAnswered}</Text>
        </View>
      ))
    );
  } else if (profile.loading) {
    body = <LoadingRow label={p.habitsLoading} />;
  } else {
    body = <ErrorRow message={loadErrorText(t, p.habitsFailed, profile.error)} retryLabel={p.retry} onRetry={profile.reload} />;
  }

  return (
    <Card title={p.habitsTitle}>
      <Subtitle text={p.habitsSubtitle} />
      {body}
    </Card>
  );
}

const styles = StyleSheet.create({
  muted: { color: colors.muted, lineHeight: 20 },
  row: { marginBottom: spacing.md },
  question: { color: colors.muted, fontSize: 13, marginBottom: 2 },
  answer: { color: colors.text, fontWeight: "600" },
});
