import { useState } from "react";
import { StyleSheet, Text, View } from "react-native";
import { calculateIq, getLatestIq, updateCashReserve } from "../api/financeApi";
import { errorText, useLanguage } from "../i18n";
import { formatDate } from "../lib/format";
import { colors, spacing } from "../theme";
import type { IqResult } from "../types";
import Field from "./Field";
import PrimaryButton from "./PrimaryButton";
import TextButton from "./TextButton";

interface Props {
  userId: string;
  // the Notification Service's cash estimate for today, this spending already taken off
  cashNow: number;
  // the day the profile was saved; the estimate starts from it
  cashAsOf: string;
  // the profile now holds this cash
  onCashUpdated: (cash: number) => void;
  onCalculated: (result: IqResult) => void;
}

// same technical limit as the other amounts (15 digits)
const AMOUNT_MAX_DIGITS = 15;

// After a spending: should the profile's cash, and with it the Financial IQ, follow? Asked, never done silently: the
// money may have come from a credit card. The proposal is the service's estimate and not "saved cash - spending":
// saving the profile restarts the forecast from the new amount, so the payments made since the last save would
// otherwise come back as cash. Same behaviour as the web app.
export default function SpendingCashPrompt({ userId, cashNow, cashAsOf, onCashUpdated, onCalculated }: Props) {
  const { t } = useLanguage();
  const [cash, setCash] = useState(() => String(Math.max(0, Math.round(cashNow))));
  const [skipped, setSkipped] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [cashSaved, setCashSaved] = useState(false);
  const [updated, setUpdated] = useState<{ cash: number; before: number | null; after: number } | null>(null);

  const handleUpdate = async () => {
    const amount = Number(cash || "0");
    setBusy(true);
    setError("");
    setCashSaved(false);
    let saved = false;
    try {
      // only for "62 -> 58"; the update does not depend on it
      const before = await getLatestIq(userId).then((iq) => iq?.score ?? null, () => null);
      await updateCashReserve(userId, amount);
      saved = true;
      setCashSaved(true);
      onCashUpdated(amount);
      const result = await calculateIq(userId);
      setUpdated({ cash: amount, before, after: result.score });
      onCalculated(result);
    } catch (err) {
      setError(saved ? `${t.cashSavedScoreFailed} ${errorText(t, err)}` : errorText(t, err));
    } finally {
      setBusy(false);
    }
  };

  if (updated) {
    return (
      <View style={[styles.box, styles.done]}>
        <Text style={styles.title}>{t.cashUpdated(t.formatMoney(updated.cash))}</Text>
        <Text style={styles.body}>{t.scoreChange(updated.before, updated.after)}</Text>
      </View>
    );
  }
  if (skipped) return <Text style={styles.muted}>{t.cashUnchanged}</Text>;

  return (
    <View style={styles.box}>
      <Text style={styles.title}>{t.cashPromptTitle}</Text>
      <Text style={styles.body}>{t.cashPromptText}</Text>
      <View style={styles.gap} />
      <Field
        label={t.cashNowLabel}
        value={cash}
        onChangeText={(value) => setCash(value.replace(/\D/g, ""))}
        keyboardType="number-pad"
        maxLength={AMOUNT_MAX_DIGITS}
        hint={t.cashNowHint(formatDate(cashAsOf))}
      />
      {error ? <Text style={styles.error}>{error}</Text> : null}
      <PrimaryButton title={t.cashPromptUpdate} onPress={handleUpdate} loading={busy} />
      {!cashSaved && !busy ? <TextButton title={t.cashPromptSkip} onPress={() => setSkipped(true)} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  box: {
    marginTop: spacing.lg,
    padding: spacing.md,
    borderWidth: 1,
    borderColor: colors.border,
    borderLeftWidth: 4,
    borderLeftColor: colors.primary,
    borderRadius: 10,
  },
  done: { borderLeftColor: colors.success, backgroundColor: colors.successSoft },
  gap: { height: spacing.md },
  title: { color: colors.text, fontWeight: "700", marginBottom: spacing.xs },
  body: { color: colors.text, lineHeight: 20 },
  muted: { color: colors.muted, marginTop: spacing.md },
  error: { color: colors.danger, marginTop: spacing.sm },
});
