import { describe, expect, it } from "vitest";
import { PAYMENT_CATEGORY_ORDER, paymentTotals, paymentsFromRows, rowsFromPayments } from "./monthlyPayments";

describe("monthly payment rows", () => {
  it("gives every category its own empty row when nothing is saved", () => {
    const rows = rowsFromPayments(null);

    expect(rows.map((row) => row.category)).toEqual(PAYMENT_CATEGORY_ORDER);
    expect(rows.every((row) => row.amount === "" && row.dueDay === "" && row.name === "")).toBe(true);
    expect(new Set(rows.map((row) => row.key)).size).toBe(rows.length);
  });

  it("restores saved items in category order and keeps the categories without items", () => {
    const rows = rowsFromPayments([
      { category: "BILLS", name: "Elektrik", amount: 900, dueDay: 20 },
      { category: "RENT", name: null, amount: 15000, dueDay: 1 },
      { category: "BILLS", name: "İnternet", amount: 450.4, dueDay: null },
    ]);

    expect(rows.map((row) => row.category)).toEqual(["RENT", "HOME", "CAR", "BILLS", "BILLS", "CREDIT", "OTHER"]);
    expect(rows[0]).toMatchObject({ amount: "15000", dueDay: "1", name: "" });
    expect(rows[3]).toMatchObject({ name: "Elektrik", amount: "900", dueDay: "20" });
    expect(rows[4]).toMatchObject({ name: "İnternet", amount: "450", dueDay: "" });
  });

  it("sends only rows with an amount, with a trimmed name and a numeric day", () => {
    const rows = rowsFromPayments(null).map((row) =>
      row.category === "CAR" ? { ...row, amount: "3000", name: "  Kasko  ", dueDay: "31" } : row
    );

    expect(paymentsFromRows(rows)).toEqual([{ category: "CAR", name: "Kasko", amount: 3000, dueDay: 31 }]);
  });

  it("counts credit apart from the other expenses (credit is the installment, not an expense)", () => {
    const rows = rowsFromPayments([
      { category: "RENT", amount: 15000, dueDay: 1 },
      { category: "OTHER", amount: 2000 },
      { category: "CREDIT", amount: 4000, dueDay: 15 },
    ]);

    expect(paymentTotals(rows)).toEqual({ expenses: 17000, credit: 4000, hasExpenses: true, hasCredit: true });
    expect(paymentTotals(rowsFromPayments(null))).toEqual({ expenses: 0, credit: 0, hasExpenses: false, hasCredit: false });
  });
});
