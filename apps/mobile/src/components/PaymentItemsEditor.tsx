import { StyleSheet, Text, View } from "react-native";
import ChipGroup from "./ChipGroup";
import Field from "./Field";
import TextButton from "./TextButton";
import {
  MAX_PAYMENT_ITEMS,
  MAX_PAYMENT_NAME_LENGTH,
  PAYMENT_CATEGORY_ORDER,
  emptyRow,
  paymentTotals,
} from "../lib/monthlyPayments";
import { useLanguage } from "../i18n";
import { colors, spacing } from "../theme";
import type { PaymentRow } from "../types";

interface Props {
  rows: PaymentRow[];
  onChange: (rows: PaymentRow[]) => void;
  amountMaxDigits: number;
}

// The regular monthly payments one by one (rent, bills, credit...): category, name, amount and the day it is paid.
// Rows without an amount are not sent. Credit items make up the installment, the others the expenses.
export default function PaymentItemsEditor({ rows, onChange, amountMaxDigits }: Props) {
  const { t } = useLanguage();
  const categoryOptions = PAYMENT_CATEGORY_ORDER.map((category) => ({ value: category, label: t.paymentCategories[category] }));
  const update = (key: string, change: Partial<PaymentRow>) =>
    onChange(rows.map((row) => (row.key === key ? { ...row, ...change } : row)));
  const remove = (key: string) => onChange(rows.filter((row) => row.key !== key));

  const totals = paymentTotals(rows);

  return (
    <View>
      {rows.length === 0 ? (
        <Text style={styles.muted}>{t.noPaymentItems}</Text>
      ) : null}

      {rows.map((row, index) => (
        <View key={row.key} style={styles.row}>
          <View style={styles.rowHeader}>
            <Text style={styles.rowTitle}>{t.paymentNumber(index + 1)}</Text>
            <TextButton title={t.remove} tone="danger" onPress={() => remove(row.key)} />
          </View>
          <ChipGroup
            options={categoryOptions}
            value={row.category}
            onChange={(category) => update(row.key, { category })}
          />
          <Field
            label={t.name}
            value={row.name}
            onChangeText={(name) => update(row.key, { name })}
            placeholder={t.namePlaceholder}
            autoCapitalize="sentences"
            maxLength={MAX_PAYMENT_NAME_LENGTH}
          />
          <View style={styles.pair}>
            <View style={styles.amount}>
              <Field
                label={t.amount}
                value={row.amount}
                onChangeText={(amount) => update(row.key, { amount: amount.replace(/\D/g, "") })}
                keyboardType="number-pad"
                maxLength={amountMaxDigits}
                placeholder={t.example("1500")}
              />
            </View>
            <View style={styles.day}>
              <Field
                label={t.dayLabel}
                value={row.dueDay}
                onChangeText={(dueDay) => update(row.key, { dueDay: dueDay.replace(/\D/g, "") })}
                keyboardType="number-pad"
                maxLength={2}
                placeholder={t.dayPlaceholder}
              />
            </View>
          </View>
        </View>
      ))}

      <TextButton
        title={t.addPayment}
        onPress={() => onChange([...rows, emptyRow()])}
        disabled={rows.length >= MAX_PAYMENT_ITEMS}
      />

      <Text style={styles.totals}>
        {t.totalExpenses}: {t.formatMoney(totals.expenses)}
        {"\n"}{t.totalInstallments}: {t.formatMoney(totals.credit)}
        {"\n"}{t.total}: {t.formatMoney(totals.expenses + totals.credit)}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  muted: { color: colors.muted, marginBottom: spacing.sm },
  row: { borderTopWidth: 1, borderTopColor: colors.border, paddingTop: spacing.md, marginBottom: spacing.sm },
  rowHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: spacing.sm },
  rowTitle: { fontWeight: "600", color: colors.text },
  pair: { flexDirection: "row", gap: spacing.md },
  amount: { flex: 2 },
  day: { flex: 1 },
  totals: { color: colors.text, marginTop: spacing.md, lineHeight: 20, fontVariant: ["tabular-nums"] },
});
