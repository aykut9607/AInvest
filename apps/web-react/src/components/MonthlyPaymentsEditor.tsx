import { PAYMENT_CATEGORY_LABELS } from "../lib/labels";
import { PAYMENT_CATEGORY_ORDER, emptyRow, paymentTotals, type PaymentRow } from "../lib/monthlyPayments";
import { formatMoney } from "../lib/format";
import type { MonthlyPaymentCategory } from "../types/api";
import AmountField from "./AmountField";
import Button from "./Button";
import DaySelect from "./DaySelect";
import Field from "./Field";
import { tx } from "../lib/i18n";

export interface MonthlyPaymentsEditorProps {
  rows: PaymentRow[];
  onChange: (rows: PaymentRow[]) => void;
}

// The monthly payments, category by category (kira, ev, araba, fatura, kredi, diğer): amount, an optional name and
// the day it is paid. More than one item per category ("Elektrik", "Su"...). Empty amounts are not sent.
export default function MonthlyPaymentsEditor({ rows, onChange }: MonthlyPaymentsEditorProps) {
  const update = (key: string, change: Partial<PaymentRow>) =>
    onChange(rows.map((row) => (row.key === key ? { ...row, ...change } : row)));
  const remove = (key: string) => onChange(rows.filter((row) => row.key !== key));
  const add = (category: MonthlyPaymentCategory) => {
    // the new row goes right after the last row of its category
    const lastIndex = rows.map((row) => row.category).lastIndexOf(category);
    const next = [...rows];
    next.splice(lastIndex + 1, 0, emptyRow(category));
    onChange(next);
  };

  const totals = paymentTotals(rows);

  return (
    <div className="stack">
      {PAYMENT_CATEGORY_ORDER.map((category) => {
        const info = PAYMENT_CATEGORY_LABELS[category];
        const ofCategory = rows.filter((row) => row.category === category);
        return (
          <fieldset key={category} className="payment-group" data-category={category}>
            <legend className="payment-group-title">{info.label}</legend>
            <p className="field-hint">{info.hint}</p>
            {ofCategory.map((row, index) => {
              const label = ofCategory.length > 1 ? `${info.label} ${index + 1}` : info.label;
              return (
                <div key={row.key} className="payment-row">
                  <AmountField name={`${category}-amount-${index}`} label={tx("{0} tutarı", label)} value={row.amount} onChange={(amount) => update(row.key, { amount })} />
                  <Field
                    name={`${category}-name-${index}`}
                    label={tx("{0} açıklaması", label)}
                    placeholder={info.namePlaceholder}
                    maxLength={60}
                    value={row.name}
                    onChange={(event) => update(row.key, { name: event.target.value })}
                  />
                  <DaySelect name={`${category}-day-${index}`} label={tx("{0} ödeme günü", label)} value={row.dueDay} onChange={(dueDay) => update(row.key, { dueDay })} />
                  {ofCategory.length > 1 ? (
                    <Button variant="ghost" size="sm" className="payment-remove" onClick={() => remove(row.key)} aria-label={tx("{0} kalemini kaldır", label)}>
                      {tx("Kaldır")}
                    </Button>
                  ) : null}
                </div>
              );
            })}
            <div>
              <Button variant="ghost" size="sm" onClick={() => add(category)}>
                + {info.label} {tx("kalemi ekle")}
              </Button>
            </div>
          </fieldset>
        );
      })}

      <p className="payment-totals" data-testid="payment-totals">
        {tx("Aylık gider (kredi hariç):")} <strong>{formatMoney(totals.expenses)}</strong> {tx("· Aylık taksit:")} <strong>{formatMoney(totals.credit)}</strong> {tx("· Toplam:")} <strong>{formatMoney(totals.expenses + totals.credit)}</strong>
      </p>
    </div>
  );
}
