import { useState, type FormEvent } from "react";
import { calculateIq, updateCashReserve } from "../../api/financeApi";
import { getLatestIq, notifyIqChanged } from "../../api/iqApi";
import { formatMoney, formatShortDate } from "../../lib/format";
import AmountField from "../AmountField";
import Button from "../Button";
import ErrorBox from "../ErrorBox";
import Notice from "../Notice";
import { tx } from "../../lib/i18n";

export interface SpendingCashPromptProps {
  // the Notification Service's cash estimate for today, this spending already taken off
  cashNow: number;
  // the day the profile was saved; the estimate starts from it
  cashAsOf: string;
  // the profile now holds this cash
  onUpdated?: (cash: number) => void;
}

interface Updated {
  cash: number;
  before: number | null;
  after: number;
}

// After a spending: should the profile's cash, and with it the Financial IQ, follow? Asked, never done silently: the
// money may have come from a credit card. The proposal is the service's estimate and not "saved cash - spending":
// saving the profile restarts the forecast from the new amount, so the payments made since the last save would
// otherwise come back as cash.
export default function SpendingCashPrompt({ cashNow, cashAsOf, onUpdated }: SpendingCashPromptProps) {
  const [cash, setCash] = useState(() => String(Math.max(0, Math.round(cashNow))));
  const [skipped, setSkipped] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  // the cash was saved but the score failed: say which half is missing
  const [cashSaved, setCashSaved] = useState(false);
  const [updated, setUpdated] = useState<Updated | null>(null);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const amount = Number(cash || "0");
    setBusy(true);
    setError(null);
    setCashSaved(false);
    try {
      // only for "62 -> 58"; the update does not depend on it
      const before = await getLatestIq().then((iq) => iq?.score ?? null, () => null);
      await updateCashReserve(amount);
      setCashSaved(true);
      onUpdated?.(amount);
      const { score } = await calculateIq();
      setUpdated({ cash: amount, before, after: score });
      notifyIqChanged();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  if (updated) return <SpendingCashUpdated {...updated} />;
  if (skipped) return <p className="text-sm text-muted">{tx("Nakit birikimin ve skorun değişmedi.")}</p>;

  return (
    <form className="notif-cash" onSubmit={handleSubmit} noValidate aria-label={tx("Nakit birikimini güncelle")} data-testid="spending-cash-prompt">
      <p className="notif-title">{tx("Finansal IQ skorun da güncellensin mi?")}</p>
      <p className="text-sm">
        {tx("Bu harcamayı birikiminden yaptıysan nakit birikimini güncelleyelim, skorun yeniden hesaplansın. Kredi kartıyla ödediysen değiştirmene gerek yok.")}
      </p>
      <AmountField
        name="cashAfterSpending"
        label={tx("Şu anki nakit birikimin")}
        hint={tx("{0} tarihli profilinden bugüne tahmin ettik, bu harcama düşüldü. Farklıysa düzelt.", formatShortDate(cashAsOf))}
        value={cash}
        onChange={setCash}
      />
      <ErrorBox error={error} title={cashSaved ? tx("Nakit birikimin güncellendi, ancak skor hesaplanamadı") : tx("Nakit birikimin güncellenemedi")} />
      <div className="form-actions">
        <Button type="submit" variant="primary" loading={busy} loadingLabel={tx("Hesaplanıyor…")}>
          {tx("Güncelle ve skoru hesapla")}
        </Button>
        {!cashSaved ? (
          <Button type="button" variant="ghost" disabled={busy} onClick={() => setSkipped(true)}>
            {tx("Hayır, aynı kalsın")}
          </Button>
        ) : null}
      </div>
    </form>
  );
}

export function SpendingCashUpdated({ cash, before, after }: Updated) {
  return (
    <Notice tone="good" title={tx("Nakit birikimin {0} olarak güncellendi.", formatMoney(cash))}>
      <p data-testid="spending-iq-change">
        {before === null || before === after ? (
          <>
            {tx("Finansal IQ skorun")} <strong>{after}</strong>
            {before === after ? tx(", değişmedi.") : "."}
          </>
        ) : (
          <>
            {tx("Finansal IQ skorun")} <strong>{before}</strong> → <strong>{after}</strong>.
          </>
        )}
      </p>
    </Notice>
  );
}
