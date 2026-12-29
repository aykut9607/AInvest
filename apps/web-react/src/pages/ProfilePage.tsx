import { useCallback, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { calculateIq, getProfile, saveProfile } from "../api/financeApi";
import AmountField from "../components/AmountField";
import Button from "../components/Button";
import Card from "../components/Card";
import DaySelect from "../components/DaySelect";
import ErrorBox from "../components/ErrorBox";
import MonthlyPaymentsEditor from "../components/MonthlyPaymentsEditor";
import Notice from "../components/Notice";
import PageHeader from "../components/PageHeader";
import SegmentedControl from "../components/SegmentedControl";
import Spinner from "../components/Spinner";
import SpendingQuickAdd from "../components/notifications/SpendingQuickAdd";
import "../components/notifications/notifications.css";
import { wholeAmountDigits } from "../lib/format";
import {
  BILLS_ON_TIME_OPTIONS,
  BILLS_ON_TIME_QUESTION,
  IMPATIENCE_HINTS,
  IMPATIENCE_LEVELS,
  LATE_PAYMENTS_OPTIONS,
  LATE_PAYMENTS_QUESTION,
  MINIMUM_PAYMENT_OPTIONS,
  MINIMUM_PAYMENT_QUESTION,
} from "../lib/labels";
import { paymentTotals, paymentsFromRows, rowsFromPayments, type PaymentRow } from "../lib/monthlyPayments";
import { ROUTES, type DashboardLocationState } from "../lib/routes";
import { useAsync } from "../lib/useAsync";
import type { BillsOnTime, FinancialProfile, LatePayments, MinimumPaymentMonths, ProfileInput } from "../types/api";
import { tx } from "../lib/i18n";

type HabitKey = "billsOnTime" | "minimumPaymentMonths" | "latePayments";
type AmountKey = Exclude<keyof ProfileInput, "impatienceLevel" | HabitKey | "incomeDay" | "monthlyPayments">;

// "" = not answered (sent as nothing, stored as null)
const UNANSWERED = "";
const UNANSWERED_LABEL = tx("Boş bırak");

// amounts as digit strings while typing, converted on submit; empty fields count as 0
interface FormValues extends Record<AmountKey, string> {
  impatienceLevel: number;
  billsOnTime: BillsOnTime | typeof UNANSWERED;
  minimumPaymentMonths: MinimumPaymentMonths | typeof UNANSWERED;
  latePayments: LatePayments | typeof UNANSWERED;
}

const EMPTY_FORM: FormValues = {
  monthlyIncome: "",
  monthlyExpenses: "",
  monthlyDebtPayment: "",
  totalDebt: "",
  cashReserve: "",
  investmentAmount: "",
  impatienceLevel: 3,
  billsOnTime: UNANSWERED,
  minimumPaymentMonths: UNANSWERED,
  latePayments: UNANSWERED,
};

// a stored answer the form knows, otherwise unanswered
function knownAnswer<T extends string>(options: { value: T }[], value: T | null | undefined): T | typeof UNANSWERED {
  return options.some((option) => option.value === value) ? (value as T) : UNANSWERED;
}

function formFromProfile(profile: FinancialProfile | null): FormValues {
  if (!profile) return EMPTY_FORM;
  return {
    monthlyIncome: wholeAmountDigits(profile.monthlyIncome),
    monthlyExpenses: wholeAmountDigits(profile.monthlyExpenses),
    monthlyDebtPayment: wholeAmountDigits(profile.monthlyDebtPayment),
    totalDebt: wholeAmountDigits(profile.totalDebt),
    cashReserve: wholeAmountDigits(profile.cashReserve),
    investmentAmount: wholeAmountDigits(profile.investmentAmount),
    impatienceLevel: profile.impatienceLevel >= 1 && profile.impatienceLevel <= 5 ? profile.impatienceLevel : 3,
    billsOnTime: knownAnswer(BILLS_ON_TIME_OPTIONS, profile.billsOnTime),
    minimumPaymentMonths: knownAnswer(MINIMUM_PAYMENT_OPTIONS, profile.minimumPaymentMonths),
    latePayments: knownAnswer(LATE_PAYMENTS_OPTIONS, profile.latePayments),
  };
}

const toAmount = (digits: string) => (digits ? Number(digits) : 0);

const MONTHLY_FIELDS: { key: AmountKey; label: string; hint: string }[] = [
  { key: "monthlyIncome", label: tx("Aylık gelir"), hint: tx("Maaş ve diğer düzenli gelirlerin toplamı (net).") },
  { key: "monthlyExpenses", label: tx("Aylık gider"), hint: tx("Kira, faturalar, mutfak gibi düzenli harcamalar (taksitler hariç).") },
  { key: "monthlyDebtPayment", label: tx("Aylık taksit"), hint: tx("Kredi ve kart taksitlerinin aylık toplamı.") },
];

const BALANCE_FIELDS: { key: AmountKey; label: string; hint: string }[] = [
  { key: "totalDebt", label: tx("Toplam borç"), hint: tx("Kalan kredi ve kart borçlarının toplamı.") },
  { key: "cashReserve", label: tx("Nakit birikim"), hint: tx("Hemen kullanılabilir nakit ve vadesiz/vadeli mevduat.") },
  { key: "investmentAmount", label: tx("Yatırımlar"), hint: tx("Altın, döviz, fon, hisse gibi yatırımların bugünkü değeri.") },
];

// savedCash: the cash was changed below the form (a spending taken off it); the field follows, so saving the form later
// does not put the old amount back. A new object per change; the other, possibly unsaved, fields stay as typed.
export function ProfileForm({ profile, savedCash = null }: { profile: FinancialProfile | null; savedCash?: { amount: number } | null }) {
  const navigate = useNavigate();
  const [values, setValues] = useState<FormValues>(() => formFromProfile(profile));
  const [appliedCash, setAppliedCash] = useState(savedCash);
  if (savedCash !== appliedCash) {
    setAppliedCash(savedCash);
    if (savedCash) setValues((previous) => ({ ...previous, cashReserve: wholeAmountDigits(savedCash.amount) }));
  }
  const [payments, setPayments] = useState<PaymentRow[]>(() => rowsFromPayments(profile?.monthlyPayments));
  const [incomeDay, setIncomeDay] = useState<string>(() => (profile?.incomeDay ? String(profile.incomeDay) : ""));
  const totals = paymentTotals(payments);
  const [incomeError, setIncomeError] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [errorTitle, setErrorTitle] = useState<string | undefined>(undefined);
  const [submitting, setSubmitting] = useState(false);

  const setAmount = (key: AmountKey) => (digits: string) => {
    setValues((previous) => ({ ...previous, [key]: digits }));
    if (key === "monthlyIncome") setIncomeError(null);
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!(toAmount(values.monthlyIncome) > 0)) {
      setIncomeError(tx("Aylık gelir sıfırdan büyük olmalı."));
      return;
    }

    const input: ProfileInput = {
      monthlyIncome: toAmount(values.monthlyIncome),
      // with payment items the service derives these totals itself; the same numbers are sent so both agree
      monthlyExpenses: totals.hasExpenses ? totals.expenses : toAmount(values.monthlyExpenses),
      monthlyDebtPayment: totals.hasCredit ? totals.credit : toAmount(values.monthlyDebtPayment),
      totalDebt: toAmount(values.totalDebt),
      cashReserve: toAmount(values.cashReserve),
      investmentAmount: toAmount(values.investmentAmount),
      impatienceLevel: values.impatienceLevel,
      billsOnTime: values.billsOnTime || null,
      minimumPaymentMonths: values.minimumPaymentMonths || null,
      latePayments: values.latePayments || null,
      incomeDay: incomeDay ? Number(incomeDay) : null,
      monthlyPayments: paymentsFromRows(payments),
    };

    setSubmitting(true);
    setError(null);
    setErrorTitle(undefined);
    try {
      await saveProfile(input);
    } catch (err) {
      setErrorTitle(tx("Profil kaydedilemedi"));
      setError(err);
      setSubmitting(false);
      return;
    }
    try {
      const calculation = await calculateIq();
      const state: DashboardLocationState = { calculation };
      navigate(ROUTES.dashboard, { state });
    } catch (err) {
      setErrorTitle(tx("Profil kaydedildi, ancak skor hesaplanamadı"));
      setError(err);
      setSubmitting(false);
    }
  };

  // expenses and installments come from the payment items once any item of that group is filled in
  const derived: Partial<Record<AmountKey, number>> = {
    ...(totals.hasExpenses ? { monthlyExpenses: totals.expenses } : {}),
    ...(totals.hasCredit ? { monthlyDebtPayment: totals.credit } : {}),
  };

  const renderAmount = (field: { key: AmountKey; label: string; hint: string }) => (
    <AmountField
      key={field.key}
      name={field.key}
      label={field.label}
      hint={derived[field.key] !== undefined ? tx("Aşağıdaki ödeme kalemlerinden hesaplanıyor.") : field.hint}
      value={derived[field.key] !== undefined ? String(derived[field.key]) : values[field.key]}
      disabled={derived[field.key] !== undefined}
      onChange={setAmount(field.key)}
      error={field.key === "monthlyIncome" ? incomeError : null}
      required={field.key === "monthlyIncome"}
    />
  );

  return (
    <form className="stack-lg" onSubmit={handleSubmit} noValidate aria-label={tx("Finansal profil formu")}>
      {!profile ? (
        <Notice title={tx("Henüz kayıtlı profilin yok")}>
          {tx("Bilgilerini gir ve Finansal IQ skorunu hesapla. Tutarları TL olarak, kuruşsuz yaz; boş bıraktığın alanlar 0 sayılır.")}
        </Notice>
      ) : null}

      <Card title={tx("Aylık durum")} subtitle={tx("Her ay düzenli olarak giren ve çıkan para")}>
        <div className="form-grid">
          {MONTHLY_FIELDS.map(renderAmount)}
          <DaySelect
            name="incomeDay"
            label={tx("Maaş günü")}
            emptyLabel={tx("Belli bir günü yok")}
            hint={tx("Maaşın ayın hangi günü yatıyor? Nakit tahmini ve ödeme uyarıları buna göre yapılır.")}
            value={incomeDay}
            onChange={setIncomeDay}
          />
        </div>
      </Card>

      <Card
        title={tx("Aylık ödemeler")}
        subtitle={tx("Kira, ev, araba, fatura, kredi ve diğer düzenli ödemelerini ayrı ayrı gir. Ödeme gününü seçersen o günden önce seni uyarırız.")}
      >
        <MonthlyPaymentsEditor rows={payments} onChange={setPayments} />
      </Card>

      <Card title={tx("Varlıklar ve borçlar")} subtitle={tx("Bugünkü toplam tutarlar")}>
        <div className="form-grid">{BALANCE_FIELDS.map(renderAmount)}</div>
      </Card>

      <Card title={tx("Yatırım sabrın")}>
        <SegmentedControl<number>
          name="impatienceLevel"
          legend={tx("Yatırımının getirisini görmek için ne kadar bekleyebilirsin? (1 sabırlı – 5 çok sabırsız)")}
          value={values.impatienceLevel}
          onChange={(impatienceLevel) => setValues((previous) => ({ ...previous, impatienceLevel }))}
          options={IMPATIENCE_LEVELS.map((level) => ({
            value: level,
            label: String(level),
            description: IMPATIENCE_HINTS[level],
          }))}
        />
      </Card>

      <Card title={tx("Ödeme alışkanlıkları (isteğe bağlı)")} subtitle={tx("Bu cevaplar şimdilik skoru değiştirmez; ileride skora eklenecek.")}>
        <div className="stack">
          <SegmentedControl<BillsOnTime | typeof UNANSWERED>
            name="billsOnTime"
            className="segmented-wrap"
            legend={BILLS_ON_TIME_QUESTION}
            value={values.billsOnTime}
            onChange={(billsOnTime) => setValues((previous) => ({ ...previous, billsOnTime }))}
            options={[...BILLS_ON_TIME_OPTIONS, { value: UNANSWERED, label: UNANSWERED_LABEL }]}
          />
          <SegmentedControl<MinimumPaymentMonths | typeof UNANSWERED>
            name="minimumPaymentMonths"
            className="segmented-wrap"
            legend={MINIMUM_PAYMENT_QUESTION}
            value={values.minimumPaymentMonths}
            onChange={(minimumPaymentMonths) => setValues((previous) => ({ ...previous, minimumPaymentMonths }))}
            options={[...MINIMUM_PAYMENT_OPTIONS, { value: UNANSWERED, label: UNANSWERED_LABEL }]}
          />
          <SegmentedControl<LatePayments | typeof UNANSWERED>
            name="latePayments"
            className="segmented-wrap"
            legend={LATE_PAYMENTS_QUESTION}
            value={values.latePayments}
            onChange={(latePayments) => setValues((previous) => ({ ...previous, latePayments }))}
            options={[...LATE_PAYMENTS_OPTIONS, { value: UNANSWERED, label: UNANSWERED_LABEL }]}
          />
        </div>
      </Card>

      <ErrorBox error={error} title={errorTitle} onRateLimitDone={() => setError(null)} />

      <div className="form-actions">
        <Button type="submit" variant="primary" loading={submitting} loadingLabel={tx("Hesaplanıyor…")}>
          {tx("Kaydet ve hesapla")}
        </Button>
        <p className="text-sm text-muted">
          {tx("Profilin kaydedilir, ardından Finansal IQ skorun yeniden hesaplanır.")}
        </p>
      </div>
    </form>
  );
}

export default function ProfilePage() {
  const profile = useAsync(useCallback((signal: AbortSignal) => getProfile({ signal }), []));
  const [savedCash, setSavedCash] = useState<{ amount: number } | null>(null);

  return (
    <div className="page page-narrow">
      <PageHeader
        title={tx("Finansal profil")}
        description={tx("Gelir, gider, borç ve birikim bilgilerin Finansal IQ skorunun temelidir. Bilgilerini güncel tut.")}
      />
      {profile.loading && profile.data === undefined ? (
        <Spinner layout="block" label={tx("Profil yükleniyor…")} />
      ) : profile.error ? (
        <ErrorBox title={tx("Profil yüklenemedi")} error={profile.error} onRetry={profile.reload} />
      ) : (
        <div className="stack-lg">
          <ProfileForm profile={profile.data ?? null} savedCash={savedCash} />
          {profile.data ? (
            <Card
              title={tx("Ekstra harcama yaptın mı?")}
              subtitle={tx("Market, alışveriş, yol gibi planın dışındaki harcamalarını gir; nakdini ve yaklaşan ödemelerini hemen kontrol edelim.")}
            >
              <SpendingQuickAdd onCashUpdated={(amount) => setSavedCash({ amount })} />
            </Card>
          ) : null}
        </div>
      )}
    </div>
  );
}
