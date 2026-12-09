import type { MonthlyPayment, MonthlyPaymentCategory, PaymentRow } from "../types";

// Payment item rows of the profile form, the same rules as the web app and the Finance Profile service.

export const PAYMENT_CATEGORY_ORDER: MonthlyPaymentCategory[] = ["RENT", "HOME", "CAR", "BILLS", "CREDIT", "OTHER"];

export const PAYMENT_CATEGORY_LABELS: Record<MonthlyPaymentCategory, string> = {
  RENT: "Rent",
  HOME: "Home",
  CAR: "Car",
  BILLS: "Bills",
  CREDIT: "Credit",
  OTHER: "Other",
};

// limits checked by the Finance Profile service (400 otherwise)
export const MAX_PAYMENT_ITEMS = 30;
export const MAX_PAYMENT_NAME_LENGTH = 60;

let nextKey = 0;
export function emptyRow(category: MonthlyPaymentCategory = "OTHER"): PaymentRow {
  nextKey += 1;
  return { key: `row-${nextKey}`, category, name: "", amount: "", dueDay: "" };
}

// saved items as rows; a saved 1250.50 is shown as 1251 because the amount fields keep digits only
export function rowsFromPayments(payments: MonthlyPayment[] | null | undefined): PaymentRow[] {
  return (payments ?? []).map((payment) => ({
    ...emptyRow(payment.category),
    name: payment.name ?? "",
    amount: payment.amount > 0 ? String(Math.round(payment.amount)) : "",
    dueDay: payment.dueDay ? String(payment.dueDay) : "",
  }));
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

// a group with at least one amount sets its total; an empty group leaves the typed total alone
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

// "" or a whole day 1-31
export function isValidDay(value: string): boolean {
  if (value === "") return true;
  const day = Number(value);
  return Number.isInteger(day) && day >= 1 && day <= 31;
}
