import { StyleSheet, Text, View } from "react-native";
import ChipGroup from "./ChipGroup";
import Field from "./Field";
import TextButton from "./TextButton";
import {
  MAX_PAYMENT_ITEMS,
  MAX_PAYMENT_NAME_LENGTH,
  PAYMENT_CATEGORY_LABELS,
  PAYMENT_CATEGORY_ORDER,
  emptyRow,
  paymentTotals,
} from "../lib/monthlyPayments";
import { formatMoney } from "../lib/format";
import { colors, spacing } from "../theme";
import type { PaymentRow } from "../types";

interface Props {
  rows: PaymentRow[];
  onChange: (rows: PaymentRow[]) => void;
  amountMaxDigits: number;
}

const CATEGORY_OPTIONS = PAYMENT_CATEGORY_ORDER.map((category) => ({ value: category, label: PAYMENT_CATEGORY_LABELS[category] }));

// The regular monthly payments one by one (rent, bills, credit...): category, name, amount and the day it is paid.
// Rows without an amount are not sent. Credit items make up the installment, the others the expenses.
export default function PaymentItemsEditor({ rows, onChange, amountMaxDigits }: Props) {
  const update = (key: string, change: Partial<PaymentRow>) =>
    onChange(rows.map((row) => (row.key === key ? { ...row, ...change } : row)));
  const remove = (key: string) => onChange(rows.filter((row) => row.key !== key));

  const totals = paymentTotals(rows);

  return (
    <View>
      {rows.length === 0 ? (
        <Text style={styles.muted}>No payment items yet. Add rent, bills, credit installments and other regular payments.</Text>
      ) : null}

      {rows.map((row, index) => (
        <View key={row.key} style={styles.row}>
          <View style={styles.rowHeader}>
            <Text style={styles.rowTitle}>Payment {index + 1}</Text>
            <TextButton title="Remove" tone="danger" onPress={() => remove(row.key)} />
          </View>
          <ChipGroup
            options={CATEGORY_OPTIONS}
            value={row.category}
            onChange={(category) => update(row.key, { category })}
          />
          <Field
            label="Name"
            value={row.name}
            onChangeText={(name) => update(row.key, { name })}
            placeholder="e.g. Electricity"
            autoCapitalize="sentences"
            maxLength={MAX_PAYMENT_NAME_LENGTH}
          />
          <View style={styles.pair}>
            <View style={styles.amount}>
              <Field
                label="Amount"
                value={row.amount}
                onChangeText={(amount) => update(row.key, { amount: amount.replace(/\D/g, "") })}
                keyboardType="number-pad"
                maxLength={amountMaxDigits}
                placeholder="e.g. 1500"
              />
            </View>
            <View style={styles.day}>
              <Field
                label="Day (1-31)"
                value={row.dueDay}
                onChangeText={(dueDay) => update(row.key, { dueDay: dueDay.replace(/\D/g, "") })}
                keyboardType="number-pad"
                maxLength={2}
                placeholder="none"
              />
            </View>
          </View>
        </View>
      ))}

      <TextButton
        title="+ Add payment"
        onPress={() => onChange([...rows, emptyRow()])}
        disabled={rows.length >= MAX_PAYMENT_ITEMS}
      />

      <Text style={styles.totals}>
        Expenses (without credit): {formatMoney(totals.expenses)}
        {"\n"}Installments (credit): {formatMoney(totals.credit)}
        {"\n"}Total: {formatMoney(totals.expenses + totals.credit)}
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
