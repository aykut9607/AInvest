import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import {
  deleteSpending,
  getAlerts,
  getInbox,
  getSettings,
  listSpending,
  markAllRead,
  markRead,
  onInboxChanged,
  saveSettings,
} from "../api/notificationApi";
import AmountField from "../components/AmountField";
import Button from "../components/Button";
import Card from "../components/Card";
import ErrorBox from "../components/ErrorBox";
import Notice from "../components/Notice";
import SeverityBadge from "../components/SeverityBadge";
import PageHeader from "../components/PageHeader";
import Spinner from "../components/Spinner";
import AlertsCoach from "../components/notifications/AlertsCoach";
import NotificationAlertList from "../components/notifications/NotificationAlertList";
import SpendingQuickAdd from "../components/notifications/SpendingQuickAdd";
import "../components/notifications/notifications.css";
import { formatDateTime, formatMoney, formatShortDate, wholeAmountDigits } from "../lib/format";
import { SPENDING_CATEGORY_LABELS } from "../lib/labels";
import { ROUTES } from "../lib/routes";
import { useAsync } from "../lib/useAsync";
import type { AlertsSummary, NotificationSettings } from "../types/notification";
import { tx } from "../lib/i18n";

const REMINDER_DAYS = [0, 1, 2, 3, 4, 5, 6, 7];

function Stat({ label, value, note }: { label: string; value: string; note?: string }) {
  return (
    <div className="notif-stat">
      <p className="notif-stat-label">{label}</p>
      <p className="notif-stat-value">{value}</p>
      {note ? <p className="notif-meta">{note}</p> : null}
    </div>
  );
}

// the forecast numbers behind the warnings (all computed by the Notification Service)
function Summary({ summary }: { summary: AlertsSummary }) {
  return (
    <div className="notif-stats" data-testid="notification-summary">
      <Stat label={tx("Tahmini nakdin (bugün)")} value={formatMoney(summary.cashNow)} note={tx("Profildeki nakit, {0} tarihinden bugüne", formatShortDate(summary.cashAsOf))} />
      <Stat
        label={tx("Bu ay harcanan")}
        value={formatMoney(summary.monthSpent)}
        note={summary.monthlyLimit !== null ? `Limit ${formatMoney(summary.monthlyLimit)}` : tx("Aylık limit yok")}
      />
      <Stat label={tx("Aylık gelir")} value={formatMoney(summary.monthlyIncome)} note={summary.incomeDay ? tx("Ayın {0}. günü", summary.incomeDay) : tx("Maaş günü girilmedi")} />
      <Stat label={tx("Sabit aylık ödemeler")} value={formatMoney(summary.fixedMonthly)} />
    </div>
  );
}

function InboxCard({ version }: { version: number }) {
  const inbox = useAsync(
    // a new version (new spending, new warnings, read elsewhere) loads the inbox again
    useCallback((signal: AbortSignal) => {
      void version;
      return getInbox(false, 50, { signal });
    }, [version])
  );
  const [error, setError] = useState<unknown>(null);

  const run = async (action: () => Promise<unknown>) => {
    setError(null);
    try {
      // the actions announce the change; the inbox reloads through onInboxChanged
      await action();
    } catch (err) {
      setError(err);
    }
  };

  const data = inbox.data;
  return (
    <Card
      title={tx("Gelen kutusu")}
      subtitle={tx("Sana gönderilen bütün uyarılar. Her uyarı bir kez gelir; her sabah 08.00'de yeniden kontrol edilir.")}
      actions={
        data && data.unreadCount > 0 ? (
          <Button variant="ghost" size="sm" onClick={() => run(markAllRead)}>
            {tx("Hepsini okundu say")}
          </Button>
        ) : null
      }
    >
      {inbox.loading && !data ? (
        <Spinner label={tx("Bildirimler yükleniyor…")} />
      ) : inbox.error ? (
        <ErrorBox title={tx("Bildirimler yüklenemedi")} error={inbox.error} onRetry={inbox.reload} />
      ) : data && data.items.length > 0 ? (
        <div className="stack" data-testid="inbox">
          <p className="text-sm text-muted">{data.unreadCount > 0 ? tx("{0} okunmamış bildirim", data.unreadCount) : tx("Hepsi okundu.")}</p>
          <ul className="notif-list" aria-label={tx("Gelen kutusu")}>
            {data.items.map((item) => (
              <li key={item.id} className="notif-item" data-severity={item.severity} data-unread={item.readAt ? undefined : "true"}>
                <SeverityBadge severity={item.severity} />
                <div className="notif-body">
                  <p className="notif-title">{item.title}</p>
                  <p>{item.message}</p>
                  <p className="notif-meta">{formatDateTime(item.createdAt)}</p>
                </div>
                {!item.readAt ? (
                  <Button variant="ghost" size="sm" onClick={() => run(() => markRead(item.id))} aria-label={tx("{0}: okundu say", item.title)}>
                    {tx("Okundu")}
                  </Button>
                ) : null}
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <p className="text-sm text-muted">{tx("Henüz bildirimin yok.")}</p>
      )}
      <ErrorBox error={error} />
    </Card>
  );
}

function SpendingCard({ version, onChanged }: { version: number; onChanged: () => void }) {
  const spending = useAsync(
    useCallback((signal: AbortSignal) => {
      void version;
      return listSpending({ signal });
    }, [version])
  );
  const [error, setError] = useState<unknown>(null);

  const remove = async (id: number) => {
    setError(null);
    try {
      await deleteSpending(id);
      onChanged();
    } catch (err) {
      setError(err);
    }
  };

  const items = spending.data ?? [];
  return (
    <Card title={tx("Bu ayki harcamaların")} subtitle={tx("Planın dışında girdiğin harcamalar. Yanlış girdiysen sil; uyarılar yeniden hesaplanır.")}>
      {spending.loading && !spending.data ? (
        <Spinner label={tx("Harcamalar yükleniyor…")} />
      ) : spending.error ? (
        <ErrorBox title={tx("Harcamalar yüklenemedi")} error={spending.error} onRetry={spending.reload} />
      ) : items.length === 0 ? (
        <p className="text-sm text-muted">{tx("Bu ay harcama girmedin.")}</p>
      ) : (
        <div style={{ overflowX: "auto" }}>
          <table className="notif-table" data-testid="spending-table">
            <thead>
              <tr>
                <th scope="col">{tx("Tarih")}</th>
                <th scope="col">{tx("Ne için")}</th>
                <th scope="col">{tx("Not")}</th>
                <th scope="col" className="num">
                  {tx("Tutar")}
                </th>
                <th scope="col">
                  <span className="visually-hidden">{tx("İşlem")}</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td>{formatShortDate(item.spentOn)}</td>
                  <td>{SPENDING_CATEGORY_LABELS[item.category] ?? item.category}</td>
                  <td>{item.note ?? ""}</td>
                  <td className="num">{formatMoney(item.amount)}</td>
                  <td>
                    <Button variant="ghost" size="sm" onClick={() => remove(item.id)} aria-label={tx("{0} harcamayı sil", formatMoney(item.amount))}>
                      {tx("Sil")}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <ErrorBox error={error} />
    </Card>
  );
}

function SettingsForm({ settings, onSaved }: { settings: NotificationSettings; onSaved: () => void }) {
  const [limit, setLimit] = useState(settings.monthlyLimit ? wholeAmountDigits(settings.monthlyLimit) : "");
  const [reminderDays, setReminderDays] = useState(String(settings.reminderDays));
  const [error, setError] = useState<unknown>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    setSaved(false);
    try {
      await saveSettings({ monthlyLimit: Number(limit) > 0 ? Number(limit) : null, reminderDays: Number(reminderDays) });
      setSaved(true);
      onSaved();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="stack" onSubmit={handleSubmit} noValidate aria-label={tx("Bildirim ayarları")}>
      <div className="form-grid">
        <AmountField
          name="monthlyLimit"
          label={tx("Aylık harcama limitin")}
          hint={tx("Planın dışındaki harcamalar için. Boş bırakırsan profilindeki günü belli olmayan giderler limit sayılır.")}
          value={limit}
          onChange={setLimit}
        />
        <div className="field">
          <label className="field-label" htmlFor="reminderDays">
            {tx("Ödemeden kaç gün önce hatırlatalım?")}
          </label>
          <select id="reminderDays" className="select" value={reminderDays} onChange={(event) => setReminderDays(event.target.value)}>
            {REMINDER_DAYS.map((day) => (
              <option key={day} value={day}>
                {day === 0 ? tx("Yalnız ödeme günü") : tx("{0} gün önce", day)}
              </option>
            ))}
          </select>
        </div>
      </div>
      <ErrorBox error={error} />
      {saved ? <Notice tone="good">{tx("Ayarların kaydedildi.")}</Notice> : null}
      <div className="form-actions">
        <Button type="submit" variant="secondary" loading={busy} loadingLabel={tx("Kaydediliyor…")}>
          {tx("Ayarları kaydet")}
        </Button>
      </div>
    </form>
  );
}

function SettingsCard({ onSaved }: { onSaved: () => void }) {
  const settings = useAsync(useCallback((signal: AbortSignal) => getSettings({ signal }), []));
  return (
    <Card title={tx("Ayarlar")} subtitle={tx("Limit aşımı ve ödeme hatırlatmaları bu ayarlara göre yapılır.")}>
      {settings.loading && !settings.data ? (
        <Spinner label={tx("Ayarlar yükleniyor…")} />
      ) : settings.error ? (
        <ErrorBox title={tx("Ayarlar yüklenemedi")} error={settings.error} onRetry={settings.reload} />
      ) : settings.data ? (
        <SettingsForm settings={settings.data} onSaved={onSaved} />
      ) : null}
    </Card>
  );
}

// Bildirimler: the forecast numbers, the warnings right now, a new spending, the inbox, this month's spending and
// the settings. Every number and sentence comes from the Notification Service; on request the Coach retells the
// current warnings (GET /ai/explain-alerts, numbers only from the warnings' facts).
export default function NotificationsPage() {
  // bumped after anything that can change the warnings (a spending, a deletion, new settings)
  const [version, setVersion] = useState(0);
  const bump = useCallback(() => setVersion((value) => value + 1), []);
  const alerts = useAsync(
    useCallback((signal: AbortSignal) => {
      void version;
      return getAlerts({ signal });
    }, [version])
  );

  // marking read elsewhere (menu, another card) refreshes the inbox too
  const [inboxVersion, setInboxVersion] = useState(0);
  useEffect(() => onInboxChanged(() => setInboxVersion((value) => value + 1)), []);

  const summary = alerts.data;
  return (
    <div className="page page-narrow">
      <PageHeader
        title={tx("Bildirimler")}
        description={tx("Yaklaşan ödemelerin, harcama limitin ve önümüzdeki 3 ayın nakit tahmini. Bir sorun görürsek seni önceden uyarırız.")}
      />
      <div className="stack-lg">
        {alerts.loading && alerts.data === undefined ? (
          <Spinner layout="block" label={tx("Uyarılar hesaplanıyor…")} />
        ) : alerts.error ? (
          <ErrorBox title={tx("Uyarılar hesaplanamadı")} error={alerts.error} onRetry={alerts.reload} />
        ) : summary === null ? (
          <Notice title={tx("Önce finansal profilini doldur")}>
            {tx("Uyarılar gelirine, nakdine ve aylık ödemelerine göre hesaplanıyor.")} <Link to={ROUTES.profile}>{tx("Profil")}</Link> {tx("sayfasından bilgilerini gir.")}
          </Notice>
        ) : summary ? (
          <>
            <Summary summary={summary} />
            <Card title={tx("Şu anki uyarılar")} subtitle={tx("Bugünkü duruma göre. Rakamlar profilinden ve girdiğin harcamalardan hesaplanıyor.")}>
              {summary.alerts.length > 0 ? (
                <div className="stack" data-testid="current-alerts">
                  <NotificationAlertList
                    label={tx("Şu anki uyarılar")}
                    alerts={summary.alerts.map((alert) => ({
                      key: alert.dedupeKey,
                      severity: alert.severity,
                      title: alert.title,
                      message: alert.message,
                      meta: alert.eventDate ? formatShortDate(alert.eventDate) : undefined,
                    }))}
                  />
                  {/* new warnings (a spending, new settings) start without the old answer */}
                  <AlertsCoach key={version} />
                </div>
              ) : (
                <Notice tone="good">{tx("Şu an bir sorun görünmüyor. Ödemelerin nakdinle karşılanıyor.")}</Notice>
              )}
            </Card>
            <Card title={tx("Ekstra harcama yaptın mı?")} subtitle={tx("Girdiğin anda nakdini, limitini ve yaklaşan ödemelerini yeniden kontrol ederiz.")}>
              <SpendingQuickAdd onRecorded={bump} onCashUpdated={bump} />
            </Card>
          </>
        ) : null}

        <InboxCard version={version + inboxVersion} />
        {summary ? <SpendingCard version={version} onChanged={bump} /> : null}
        <SettingsCard onSaved={bump} />
      </div>
    </div>
  );
}
