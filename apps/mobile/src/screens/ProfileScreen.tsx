import { useEffect, useState } from "react";
import { ActivityIndicator, KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import Card from "../components/Card";
import Field from "../components/Field";
import OptionGroup from "../components/OptionGroup";
import PaymentItemsEditor from "../components/PaymentItemsEditor";
import PrimaryButton from "../components/PrimaryButton";
import { calculateIq, getProfile, keptFields, saveProfile } from "../api/financeApi";
import { getInbox } from "../api/notificationApi";
import { MAX_PAYMENT_ITEMS, isValidDay, paymentTotals, paymentsFromRows, rowsFromPayments } from "../lib/monthlyPayments";
import { colors, spacing } from "../theme";
import type { AuthSession, IqResult, KeptProfileFields, ProfileForm } from "../types";

interface Props {
  session: AuthSession;
  onCalculated: (result: IqResult) => void;
  onLogout: () => void;
  onOpenNotifications: () => void;
}

const emptyForm: ProfileForm = {
  monthlyIncome: "",
  monthlyExpenses: "",
  monthlyDebtPayment: "",
  totalDebt: "",
  cashReserve: "",
  investmentAmount: "",
  impatienceLevel: 3,
  incomeDay: "",
  payments: [],
};

const impatienceHints: Record<number, string> = {
  1: "Years, I'm in no hurry",
  2: "A year or two",
  3: "Several months",
  4: "A few weeks",
  5: "I want results right away",
};

const FROM_ITEMS_HINT = "Calculated from your payment items below.";

// the form keeps digits only, so a saved 1250.50 (possible from web/API) must be loaded as "1251",
// not "1250.5" - otherwise stripping the dot on save would turn it into 12505
function toWholeAmount(value: number): string {
  return String(Math.round(value));
}

// 15 digits = up to 999,999,999,999,999, the most the Finance Profile database column can store.
// Not a scoring limit: very large incomes and debts are accepted and handled by the IQ rules
const AMOUNT_MAX_DIGITS = 15;

export default function ProfileScreen({ session, onCalculated, onLogout, onOpenNotifications }: Props) {
  const [form, setForm] = useState<ProfileForm>(emptyForm);
  const [kept, setKept] = useState<KeptProfileFields>({});
  const [loadingProfile, setLoadingProfile] = useState(true);
  // PUT replaces the whole profile: saving after a failed load would wipe the fields that were not loaded
  const [loadFailed, setLoadFailed] = useState(false);
  const [loadAttempt, setLoadAttempt] = useState(0);
  const [unread, setUnread] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  // returning users get their saved profile back, new users start with an empty form
  useEffect(() => {
    let active = true;
    setLoadingProfile(true);
    setLoadFailed(false);
    getProfile(session.userId)
      .then((profile) => {
        if (!active) return;
        setError("");
        if (!profile) return;
        setKept(keptFields(profile));
        setForm({
          monthlyIncome: toWholeAmount(profile.monthlyIncome),
          monthlyExpenses: toWholeAmount(profile.monthlyExpenses),
          monthlyDebtPayment: toWholeAmount(profile.monthlyDebtPayment),
          totalDebt: toWholeAmount(profile.totalDebt),
          cashReserve: toWholeAmount(profile.cashReserve),
          investmentAmount: toWholeAmount(profile.investmentAmount),
          impatienceLevel: profile.impatienceLevel,
          incomeDay: profile.incomeDay ? String(profile.incomeDay) : "",
          payments: rowsFromPayments(profile.monthlyPayments),
        });
      })
      .catch((err) => {
        if (!active) return;
        setLoadFailed(true);
        setError(err instanceof Error ? err.message : "Could not load the profile.");
      })
      .finally(() => active && setLoadingProfile(false));
    return () => {
      active = false;
    };
  }, [session.userId, loadAttempt]);

  // unread badge of the notifications button; the Notification Service is optional, so a failure just hides it
  useEffect(() => {
    let active = true;
    getInbox(session.userId, true, 1)
      .then((inbox) => active && setUnread(inbox.unreadCount))
      .catch(() => active && setUnread(0));
    return () => {
      active = false;
    };
  }, [session.userId]);

  // with payment items the Finance service computes expenses and installment from them; shown read-only here
  const totals = paymentTotals(form.payments);

  // amounts are whole numbers: keep digits only, so "30.000" or "30,000" (Turkish/English grouping) becomes 30000
  const update = (key: keyof ProfileForm) => (value: string) =>
    setForm((prev) => ({ ...prev, [key]: value.replace(/\D/g, "") }));

  const handleSubmit = async () => {
    if (loadFailed) {
      setError("Your saved profile could not be loaded, so saving now would overwrite it. Try loading it again first.");
      return;
    }
    if (!(Number(form.monthlyIncome) > 0)) {
      setError("Monthly income must be greater than zero.");
      return;
    }
    if (!isValidDay(form.incomeDay)) {
      setError("Salary day must be between 1 and 31 (or empty).");
      return;
    }
    if (form.payments.some((row) => Number(row.amount) > 0 && !isValidDay(row.dueDay))) {
      setError("Payment days must be between 1 and 31 (or empty).");
      return;
    }
    if (paymentsFromRows(form.payments).length > MAX_PAYMENT_ITEMS) {
      setError(`At most ${MAX_PAYMENT_ITEMS} payment items.`);
      return;
    }

    setSubmitting(true);
    setError("");
    try {
      await saveProfile(session.userId, form, kept);
      const result = await calculateIq(session.userId);
      onCalculated(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loadingProfile) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={colors.primary} />
      </View>
    );
  }

  return (
    <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
        {/* Sign out lives at the bottom: the top-right corner is covered by Expo Go's floating tools button */}
        <View style={styles.header}>
          <Text style={styles.heading}>Financial profile</Text>
          <Text style={styles.email}>{session.email}</Text>
        </View>

        <PrimaryButton
          title={unread > 0 ? `Notifications (${unread} unread)` : "Notifications"}
          variant="outline"
          onPress={onOpenNotifications}
        />
        <View style={styles.gap} />

        <Card title="Monthly">
          <Field label="Income" value={form.monthlyIncome} onChangeText={update("monthlyIncome")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder="e.g. 50000" />
          <Field
            label="Salary day (1-31)"
            value={form.incomeDay}
            onChangeText={(value) => setForm((prev) => ({ ...prev, incomeDay: value.replace(/\D/g, "") }))}
            keyboardType="number-pad"
            maxLength={2}
            placeholder="No fixed day"
            hint="Payment reminders and the cash forecast use it."
          />
          <Field
            label="Expenses"
            value={totals.hasExpenses ? String(totals.expenses) : form.monthlyExpenses}
            onChangeText={update("monthlyExpenses")}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder="e.g. 25000"
            editable={!totals.hasExpenses}
            hint={totals.hasExpenses ? FROM_ITEMS_HINT : undefined}
          />
          <Field
            label="Debt payment"
            value={totals.hasCredit ? String(totals.credit) : form.monthlyDebtPayment}
            onChangeText={update("monthlyDebtPayment")}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder="e.g. 5000"
            editable={!totals.hasCredit}
            hint={totals.hasCredit ? FROM_ITEMS_HINT : undefined}
          />
        </Card>

        <Card title="Monthly payments">
          <PaymentItemsEditor
            rows={form.payments}
            onChange={(payments) => setForm((prev) => ({ ...prev, payments }))}
            amountMaxDigits={AMOUNT_MAX_DIGITS}
          />
        </Card>

        <Card title="Balances">
          <Field label="Total debt" value={form.totalDebt} onChangeText={update("totalDebt")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder="e.g. 100000" />
          <Field label="Cash reserve" value={form.cashReserve} onChangeText={update("cashReserve")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder="e.g. 30000" />
          <Field label="Investments" value={form.investmentAmount} onChangeText={update("investmentAmount")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder="e.g. 10000" />
        </Card>

        <Card title="About you">
          <OptionGroup<number>
            label="How long can you wait to see a return?"
            value={form.impatienceLevel}
            onChange={(impatienceLevel) => setForm((prev) => ({ ...prev, impatienceLevel }))}
            options={[1, 2, 3, 4, 5].map((level) => ({ value: level, label: String(level) }))}
            hint={impatienceHints[form.impatienceLevel]}
          />
        </Card>

        {error ? <Text style={styles.error}>{error}</Text> : null}
        {loadFailed ? (
          <PrimaryButton title="Load my profile again" variant="outline" onPress={() => setLoadAttempt((n) => n + 1)} />
        ) : null}

        <PrimaryButton title="Save & calculate Financial IQ" onPress={handleSubmit} loading={submitting} />
        <PrimaryButton title="Sign out" variant="outline" onPress={onLogout} />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  center: { flex: 1, alignItems: "center", justifyContent: "center" },
  container: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  header: { marginBottom: spacing.lg },
  heading: { fontSize: 24, fontWeight: "700", color: colors.text },
  email: { color: colors.muted, marginTop: 2 },
  gap: { height: spacing.lg },
  error: { color: colors.danger, marginBottom: spacing.sm },
});
