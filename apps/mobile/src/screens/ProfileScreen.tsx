import { useEffect, useState } from "react";
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from "react-native";
import Card from "../components/Card";
import Field from "../components/Field";
import LanguageToggle from "../components/LanguageToggle";
import OptionGroup from "../components/OptionGroup";
import PaymentItemsEditor from "../components/PaymentItemsEditor";
import PrimaryButton from "../components/PrimaryButton";
import { calculateIq, getProfile, keptFields, saveProfile } from "../api/financeApi";
import { getInbox } from "../api/notificationApi";
import { errorText, useLanguage } from "../i18n";
import { MAX_PAYMENT_ITEMS, isValidDay, paymentTotals, paymentsFromRows, rowsFromPayments } from "../lib/monthlyPayments";
import { colors, spacing } from "../theme";
import type { AuthSession, IqResult, KeptProfileFields, ProfileForm } from "../types";

interface Props {
  session: AuthSession;
  // changes when the notifications screen closes; the unread badge is fetched again then
  inboxVersion: number;
  // the cash saved from the notifications screen (a new object per change); null = none yet
  savedCash: { amount: number } | null;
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

// the form keeps digits only, so a saved 1250.50 (possible from web/API) must be loaded as "1251",
// not "1250.5" - otherwise stripping the dot on save would turn it into 12505
function toWholeAmount(value: number): string {
  return String(Math.round(value));
}

// 15 digits = up to 999,999,999,999,999, the most the Finance Profile database column can store.
// Not a scoring limit: very large incomes and debts are accepted and handled by the IQ rules
const AMOUNT_MAX_DIGITS = 15;

export default function ProfileScreen({ session, inboxVersion, savedCash, onCalculated, onLogout, onOpenNotifications }: Props) {
  const { t } = useLanguage();
  const [form, setForm] = useState<ProfileForm>(emptyForm);
  const [kept, setKept] = useState<KeptProfileFields>({});
  const [loadingProfile, setLoadingProfile] = useState(true);
  // PUT replaces the whole profile: saving after a failed load would wipe the fields that were not loaded
  const [loadFailed, setLoadFailed] = useState(false);
  const [loadAttempt, setLoadAttempt] = useState(0);
  const [unread, setUnread] = useState(0);
  const [submitting, setSubmitting] = useState(false);

  // the form stays mounted under the other tabs: without this, saving it later would put the old cash back
  useEffect(() => {
    if (!savedCash) return;
    setForm((prev) => ({ ...prev, cashReserve: toWholeAmount(savedCash.amount) }));
  }, [savedCash]);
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
        setError(errorText(t, err));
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
  }, [session.userId, inboxVersion]);

  // with payment items the Finance service computes expenses and installment from them; shown read-only here
  const totals = paymentTotals(form.payments);

  // amounts are whole numbers: keep digits only, so "30.000" or "30,000" (Turkish/English grouping) becomes 30000
  const update = (key: keyof ProfileForm) => (value: string) =>
    setForm((prev) => ({ ...prev, [key]: value.replace(/\D/g, "") }));

  const handleSubmit = async () => {
    if (loadFailed) {
      setError(t.loadFailedSaveBlocked);
      return;
    }
    if (!(Number(form.monthlyIncome) > 0)) {
      setError(t.incomeRequired);
      return;
    }
    if (!isValidDay(form.incomeDay)) {
      setError(t.salaryDayInvalid);
      return;
    }
    if (form.payments.some((row) => Number(row.amount) > 0 && !isValidDay(row.dueDay))) {
      setError(t.paymentDayInvalid);
      return;
    }
    if (paymentsFromRows(form.payments).length > MAX_PAYMENT_ITEMS) {
      setError(t.tooManyPaymentItems(MAX_PAYMENT_ITEMS));
      return;
    }

    setSubmitting(true);
    setError("");
    try {
      await saveProfile(session.userId, form, kept);
      const result = await calculateIq(session.userId);
      onCalculated(result);
    } catch (err) {
      setError(errorText(t, err));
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
    <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
      {/* Sign out lives at the bottom: the top-right corner is covered by Expo Go's floating tools button */}
      <View style={styles.header}>
        <Text style={styles.heading}>{t.financialProfile}</Text>
        <Text style={styles.email}>{session.email}</Text>
        <View style={styles.toggle}>
          <LanguageToggle />
        </View>
      </View>

      <PrimaryButton
        title={unread > 0 ? t.notificationsUnread(unread) : t.notifications}
        variant="outline"
        onPress={onOpenNotifications}
      />
      <View style={styles.gap} />

      <Card title={t.cardMonthly}>
        <Field label={t.income} value={form.monthlyIncome} onChangeText={update("monthlyIncome")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder={t.example("50000")} />
        <Field
          label={t.salaryDay}
          value={form.incomeDay}
          onChangeText={(value) => setForm((prev) => ({ ...prev, incomeDay: value.replace(/\D/g, "") }))}
          keyboardType="number-pad"
          maxLength={2}
          placeholder={t.noFixedDay}
          hint={t.salaryDayHint}
        />
        <Field
          label={t.expenses}
          value={totals.hasExpenses ? String(totals.expenses) : form.monthlyExpenses}
          onChangeText={update("monthlyExpenses")}
          keyboardType="number-pad"
          maxLength={AMOUNT_MAX_DIGITS}
          placeholder={t.example("25000")}
          editable={!totals.hasExpenses}
          hint={totals.hasExpenses ? t.fromItemsHint : undefined}
        />
        <Field
          label={t.debtPayment}
          value={totals.hasCredit ? String(totals.credit) : form.monthlyDebtPayment}
          onChangeText={update("monthlyDebtPayment")}
          keyboardType="number-pad"
          maxLength={AMOUNT_MAX_DIGITS}
          placeholder={t.example("5000")}
          editable={!totals.hasCredit}
          hint={totals.hasCredit ? t.fromItemsHint : undefined}
        />
      </Card>

      <Card title={t.cardMonthlyPayments}>
        <PaymentItemsEditor
          rows={form.payments}
          onChange={(payments) => setForm((prev) => ({ ...prev, payments }))}
          amountMaxDigits={AMOUNT_MAX_DIGITS}
        />
      </Card>

      <Card title={t.cardBalances}>
        <Field label={t.totalDebt} value={form.totalDebt} onChangeText={update("totalDebt")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder={t.example("100000")} />
        <Field label={t.cashReserve} value={form.cashReserve} onChangeText={update("cashReserve")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder={t.example("30000")} />
        <Field label={t.investments} value={form.investmentAmount} onChangeText={update("investmentAmount")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder={t.example("10000")} />
      </Card>

      <Card title={t.cardAboutYou}>
        <OptionGroup<number>
          label={t.impatienceQuestion}
          value={form.impatienceLevel}
          onChange={(impatienceLevel) => setForm((prev) => ({ ...prev, impatienceLevel }))}
          options={[1, 2, 3, 4, 5].map((level) => ({ value: level, label: String(level) }))}
          hint={t.impatienceHints[form.impatienceLevel]}
        />
      </Card>

      {error ? <Text style={styles.error}>{error}</Text> : null}
      {loadFailed ? (
        <PrimaryButton title={t.reloadProfile} variant="outline" onPress={() => setLoadAttempt((n) => n + 1)} />
      ) : null}

      <PrimaryButton title={t.saveAndCalculate} onPress={handleSubmit} loading={submitting} />
      <PrimaryButton title={t.signOut} variant="outline" onPress={onLogout} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, alignItems: "center", justifyContent: "center" },
  container: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  header: { marginBottom: spacing.lg },
  heading: { fontSize: 24, fontWeight: "700", color: colors.text },
  email: { color: colors.muted, marginTop: 2 },
  toggle: { marginTop: spacing.sm, alignSelf: "flex-start" },
  gap: { height: spacing.lg },
  error: { color: colors.danger, marginBottom: spacing.sm },
});
