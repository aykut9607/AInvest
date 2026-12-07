import type { MonthlyPayment, MonthlyPaymentCategory } from "../types/api";

// Profile form rows of the monthly payments. Amounts are digit strings while typing (like the other amount fields),
// the day is "" (no fixed day) or "1".."31".

export interface PaymentRow {
  key: string;
  category: MonthlyPaymentCategory;
  name: string;
  amount: string;
  dueDay: string;
}

export const PAYMENT_CATEGORY_ORDER: MonthlyPaymentCategory[] = ["RENT", "HOME", "CAR", "BILLS", "CREDIT", "OTHER"];

let nextKey = 0;
export function emptyRow(category: MonthlyPaymentCategory): PaymentRow {
  nextKey += 1;
  return { key: `row-${nextKey}`, category, name: "", amount: "", dueDay: "" };
}

// the saved payments, plus one empty row for every category that has none (so each category has its own field)
export function rowsFromPayments(payments: MonthlyPayment[] | null | undefined): PaymentRow[] {
  const saved = payments ?? [];
  const rows: PaymentRow[] = [];
  for (const category of PAYMENT_CATEGORY_ORDER) {
    const ofCategory = saved.filter((payment) => payment.category === category);
    if (ofCategory.length === 0) {
      rows.push(emptyRow(category));
      continue;
    }
    for (const payment of ofCategory) {
      rows.push({
        ...emptyRow(category),
        name: payment.name ?? "",
        amount: payment.amount > 0 ? String(Math.round(payment.amount)) : "",
        dueDay: payment.dueDay ? String(payment.dueDay) : "",
      });
    }
  }
  return rows;
}

// what is sent: rows with an amount only, in category order
export function paymentsFromRows(rows: PaymentRow[]): MonthlyPayment[] {
  return PAYMENT_CATEGORY_ORDER.flatMap((category) =>
    rows
      .filter((row) => row.category === category && Number(row.amount) > 0)
      .map((row) => ({
        category,
        name: row.name.trim() || null,
        amount: Number(row.amount),
        dueDay: row.dueDay ? Number(row.dueDay) : null,
      }))
  );
}

export interface PaymentTotals {
  // everything except CREDIT -> the profile's monthly expenses
  expenses: number;
  // CREDIT -> the monthly installment
  credit: number;
  hasExpenses: boolean;
  hasCredit: boolean;
}

// the same rule as Finance Profile: a group with at least one amount sets its total, an empty group leaves the
// typed total alone
export function paymentTotals(rows: PaymentRow[]): PaymentTotals {
  const payments = paymentsFromRows(rows);
  const credit = payments.filter((p) => p.category === "CREDIT");
  const expenses = payments.filter((p) => p.category !== "CREDIT");
  return {
    expenses: expenses.reduce((sum, p) => sum + p.amount, 0),
    credit: credit.reduce((sum, p) => sum + p.amount, 0),
    hasExpenses: expenses.length > 0,
    hasCredit: credit.length > 0,
  };
}
