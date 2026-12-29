import { useId, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { getAlerts, recordSpending } from "../../api/notificationApi";
import { formatMoney, todayInTurkey } from "../../lib/format";
import { SPENDING_CATEGORY_LABELS } from "../../lib/labels";
import { ROUTES } from "../../lib/routes";
import type { AlertsSummary, SpendingCategory, SpendingRecorded } from "../../types/notification";
import AmountField from "../AmountField";
import Button from "../Button";
import ErrorBox from "../ErrorBox";
import Field from "../Field";
import Notice from "../Notice";
import NotificationAlertList from "./NotificationAlertList";
import SpendingCashPrompt from "./SpendingCashPrompt";
import "./notifications.css";
import { tx } from "../../lib/i18n";

const CATEGORIES = Object.keys(SPENDING_CATEGORY_LABELS) as SpendingCategory[];

interface Result {
  recorded: SpendingRecorded;
  // the state right after the spending (cash, this month); null when it could not be read
  summary: AlertsSummary | null;
}

// "Ekstra harcama yaptın mı?": a spending the user made after saving the profile (shopping, a trip...). The moment
// it is saved the Notification Service checks everything again (payments ahead, the month's limit, the cash
// forecast) and the warnings it caused are shown right here. Then the user is asked whether the money came out of the
// savings; only then the profile's cash and the Financial IQ change.
export default function SpendingQuickAdd({ onRecorded, onCashUpdated }: { onRecorded?: () => void; onCashUpdated?: (cash: number) => void }) {
  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState<SpendingCategory>("SHOPPING");
  const [note, setNote] = useState("");
  const [spentOn, setSpentOn] = useState(todayInTurkey);
  const [amountError, setAmountError] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Result | null>(null);
  const categoryId = useId();
  const dateId = useId();

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!(Number(amount) > 0)) {
      setAmountError(tx("Harcama tutarı sıfırdan büyük olmalı."));
      return;
    }
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const recorded = await recordSpending({ amount: Number(amount), category, note, spentOn });
      let summary: AlertsSummary | null = null;
      try {
        summary = recorded.alertsAvailable ? await getAlerts() : null;
      } catch {
        summary = null;
      }
      setResult({ recorded, summary });
      setAmount("");
      setNote("");
      onRecorded?.();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="stack">
      <form className="stack" onSubmit={handleSubmit} noValidate aria-label={tx("Harcama ekle")}>
        <div className="form-grid">
          <AmountField
            name="spendingAmount"
            label={tx("Harcama tutarı")}
            value={amount}
            onChange={(digits) => {
              setAmount(digits);
              setAmountError(null);
            }}
            error={amountError}
            required
          />
          <div className="field">
            <label className="field-label" htmlFor={categoryId}>
              {tx("Ne için?")}
            </label>
            <select id={categoryId} name="spendingCategory" className="select" value={category} onChange={(event) => setCategory(event.target.value as SpendingCategory)}>
              {CATEGORIES.map((value) => (
                <option key={value} value={value}>
                  {SPENDING_CATEGORY_LABELS[value]}
                </option>
              ))}
            </select>
          </div>
          <Field name="spendingNote" label={tx("Not (isteğe bağlı)")} placeholder={tx("Telefon, tatil…")} maxLength={120} value={note} onChange={(event) => setNote(event.target.value)} />
          <div className="field">
            <label className="field-label" htmlFor={dateId}>
              {tx("Tarih")}
            </label>
            <input id={dateId} name="spendingDate" type="date" className="input" value={spentOn} max={todayInTurkey()} onChange={(event) => setSpentOn(event.target.value)} />
          </div>
        </div>
        <div className="form-actions">
          <Button type="submit" variant="primary" loading={busy} loadingLabel={tx("Kontrol ediliyor…")}>
            {tx("Harcamayı ekle ve kontrol et")}
          </Button>
        </div>
      </form>

      <ErrorBox error={error} title={tx("Harcama kaydedilemedi")} />

      {result ? <SpendingResult result={result} /> : null}
      {result?.summary ? (
        <SpendingCashPrompt
          key={result.recorded.spending.id}
          cashNow={result.summary.cashNow}
          cashAsOf={result.summary.cashAsOf}
          onUpdated={onCashUpdated}
        />
      ) : null}
    </div>
  );
}

function SpendingResult({ result }: { result: Result }) {
  const { recorded, summary } = result;
  const saved = tx("{0} harcama kaydedildi.", formatMoney(recorded.spending.amount));

  if (!recorded.alertsAvailable) {
    return (
      <Notice tone="warning" title={saved}>
        {tx("Şu an kontrol edilemedi (profil kayıtlı değil ya da profil servisine ulaşılamıyor). Uyarılar daha sonra")}{" "}
        <Link to={ROUTES.notifications}>{tx("Bildirimler")}</Link> {tx("sayfasına düşer.")}
      </Notice>
    );
  }

  const status = summary ? (
    <p className="text-sm" data-testid="spending-status">
      {tx("Tahmini nakdin şimdi")} <strong>{formatMoney(summary.cashNow)}</strong>{tx(". Bu ay kaydettiğin harcama")}{" "}
      <strong>{formatMoney(summary.monthSpent)}</strong>
      {summary.monthlyLimit !== null ? (
        <>
          {" "}
          {tx("(aylık limit")} {formatMoney(summary.monthlyLimit)})
        </>
      ) : null}
      .
    </p>
  ) : null;

  if (recorded.newAlerts.length === 0) {
    return (
      <Notice tone="good" title={saved}>
        <div className="stack-sm">
          <p>{tx("Bu harcamadan sonra yeni bir uyarı yok.")}</p>
          {status}
        </div>
      </Notice>
    );
  }

  return (
    <div className="stack-sm" role="status" aria-live="polite" data-testid="spending-alerts">
      <Notice tone="warning" title={tx("{0} Bu harcamadan sonra {1} yeni bildirimin var:", saved, recorded.newAlerts.length)}>
        {status}
      </Notice>
      <NotificationAlertList
        label={tx("Bu harcamadan sonraki bildirimler")}
        alerts={recorded.newAlerts.map((alert) => ({ key: alert.dedupeKey, severity: alert.severity, title: alert.title, message: alert.message }))}
      />
      <p className="text-sm">
        {tx("Hepsi")} <Link to={ROUTES.notifications}>{tx("Bildirimler")}</Link> {tx("sayfasında da duruyor.")}
      </p>
    </div>
  );
}
