import { useEffect, useState } from "react";
import { ActivityIndicator, KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import Card from "../components/Card";
import Field from "../components/Field";
import OptionGroup from "../components/OptionGroup";
import PrimaryButton from "../components/PrimaryButton";
import { calculateIq, getProfile, keptFields, saveProfile } from "../api/financeApi";
import { colors, spacing } from "../theme";
import type { AuthSession, IqResult, KeptProfileFields, ProfileForm } from "../types";

interface Props {
  session: AuthSession;
  onCalculated: (result: IqResult) => void;
  onLogout: () => void;
}

const emptyForm: ProfileForm = {
  monthlyIncome: "",
  monthlyExpenses: "",
  monthlyDebtPayment: "",
  totalDebt: "",
  cashReserve: "",
  investmentAmount: "",
  impatienceLevel: 3,
};

const impatienceHints: Record<number, string> = {
  1: "Years, I'm in no hurry",
  2: "A year or two",
  3: "Several months",
  4: "A few weeks",
  5: "I want results right away",
};

const FROM_ITEMS_HINT = "Total of your monthly payment items (edit them on the web).";

// the form keeps digits only, so a saved 1250.50 (possible from web/API) must be loaded as "1251",
// not "1250.5" - otherwise stripping the dot on save would turn it into 12505
function toWholeAmount(value: number): string {
  return String(Math.round(value));
}

// 15 digits = up to 999,999,999,999,999, the most the Finance Profile database column can store.
// Not a scoring limit: very large incomes and debts are accepted and handled by the IQ rules
const AMOUNT_MAX_DIGITS = 15;

export default function ProfileScreen({ session, onCalculated, onLogout }: Props) {
  const [form, setForm] = useState<ProfileForm>(emptyForm);
  const [kept, setKept] = useState<KeptProfileFields>({});
  const [loadingProfile, setLoadingProfile] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  // returning users get their saved profile back, new users start with an empty form
  useEffect(() => {
    let active = true;
    getProfile(session.userId)
      .then((profile) => {
        if (!active || !profile) return;
        setKept(keptFields(profile));
        setForm({
          monthlyIncome: toWholeAmount(profile.monthlyIncome),
          monthlyExpenses: toWholeAmount(profile.monthlyExpenses),
          monthlyDebtPayment: toWholeAmount(profile.monthlyDebtPayment),
          totalDebt: toWholeAmount(profile.totalDebt),
          cashReserve: toWholeAmount(profile.cashReserve),
          investmentAmount: toWholeAmount(profile.investmentAmount),
          impatienceLevel: profile.impatienceLevel,
        });
      })
      .catch((err) => active && setError(err instanceof Error ? err.message : "Could not load the profile."))
      .finally(() => active && setLoadingProfile(false));
    return () => {
      active = false;
    };
  }, [session.userId]);

  // with payment items (entered on the web) the Finance service computes these two totals from them
  const items = kept.monthlyPayments ?? [];
  const fromItems = {
    expenses: items.some((item) => item.category !== "CREDIT"),
    credit: items.some((item) => item.category === "CREDIT"),
  };

  // amounts are whole numbers: keep digits only, so "30.000" or "30,000" (Turkish/English grouping) becomes 30000
  const update = (key: keyof ProfileForm) => (value: string) =>
    setForm((prev) => ({ ...prev, [key]: value.replace(/\D/g, "") }));

  const handleSubmit = async () => {
    if (!(Number(form.monthlyIncome) > 0)) {
      setError("Monthly income must be greater than zero.");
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

        <Card title="Monthly">
          <Field label="Income" value={form.monthlyIncome} onChangeText={update("monthlyIncome")} keyboardType="number-pad" maxLength={AMOUNT_MAX_DIGITS} placeholder="e.g. 50000" />
          <Field
            label="Expenses"
            value={form.monthlyExpenses}
            onChangeText={update("monthlyExpenses")}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder="e.g. 25000"
            editable={!fromItems.expenses}
            hint={fromItems.expenses ? FROM_ITEMS_HINT : undefined}
          />
          <Field
            label="Debt payment"
            value={form.monthlyDebtPayment}
            onChangeText={update("monthlyDebtPayment")}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder="e.g. 5000"
            editable={!fromItems.credit}
            hint={fromItems.credit ? FROM_ITEMS_HINT : undefined}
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
  error: { color: colors.danger, marginBottom: spacing.sm },
});
