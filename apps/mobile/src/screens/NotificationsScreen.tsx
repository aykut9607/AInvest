import { useCallback, useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import Card from "../components/Card";
import ChipGroup from "../components/ChipGroup";
import CollapsibleText from "../components/CollapsibleText";
import Field from "../components/Field";
import PrimaryButton from "../components/PrimaryButton";
import SpendingCashPrompt from "../components/SpendingCashPrompt";
import TextButton from "../components/TextButton";
import { explainAlerts } from "../api/aiApi";
import {
  deleteSpending,
  getAlerts,
  getInbox,
  getSettings,
  listSpending,
  markAllRead,
  markRead,
  recordSpending,
  saveSettings,
} from "../api/notificationApi";
import { errorText, useLanguage } from "../i18n";
import { formatDate } from "../lib/format";
import { colors, spacing } from "../theme";
import type {
  AlertsSummary,
  AuthSession,
  Inbox,
  IqResult,
  NotificationAlert,
  NotificationSeverity,
  SpendingCategory,
  SpendingEntry,
} from "../types";

interface Props {
  session: AuthSession;
  onBack: () => void;
  // the cash / the score changed after a spending (SpendingCashPrompt)
  onCashUpdated: (cash: number) => void;
  onCalculated: (result: IqResult) => void;
}

const SEVERITY_COLORS: Record<NotificationSeverity, { color: string; soft: string }> = {
  CRITICAL: { color: colors.danger, soft: colors.dangerSoft },
  WARNING: { color: colors.warning, soft: colors.warningSoft },
  INFO: { color: colors.success, soft: colors.successSoft },
};

// advisor, 12 Dec: items are red (problems) or green (information); the critical ones darker and bold
function severityItemStyle(severity: NotificationSeverity) {
  const info = SEVERITY_COLORS[severity] ?? SEVERITY_COLORS.INFO;
  return { backgroundColor: info.soft, borderLeftWidth: 4, borderLeftColor: info.color, paddingHorizontal: spacing.sm, borderRadius: 8, marginTop: spacing.sm };
}

function severityTitleStyle(severity: NotificationSeverity) {
  const info = SEVERITY_COLORS[severity] ?? SEVERITY_COLORS.INFO;
  return { color: info.color, fontWeight: severity === "CRITICAL" ? ("800" as const) : ("600" as const) };
}

// display order of the spending categories (labels: src/i18n)
const SPENDING_CATEGORIES: SpendingCategory[] = [
  "FOOD",
  "SHOPPING",
  "TRANSPORT",
  "ENTERTAINMENT",
  "HEALTH",
  "EDUCATION",
  "TRAVEL",
  "OTHER",
];

const REMINDER_OPTIONS = [0, 1, 2, 3, 4, 5, 6, 7].map((value) => ({ value, label: String(value) }));

// same technical limit as the other amounts (15 digits)
const AMOUNT_MAX_DIGITS = 15;

function SeverityBadge({ severity }: { severity: NotificationSeverity }) {
  const { t } = useLanguage();
  const info = SEVERITY_COLORS[severity] ?? SEVERITY_COLORS.INFO;
  return (
    <View style={[styles.badge, { backgroundColor: info.soft }]}>
      <Text style={[styles.badgeText, { color: info.color }]}>{t.severities[severity] ?? severity}</Text>
    </View>
  );
}

function AlertRow({ alert }: { alert: NotificationAlert }) {
  const { t } = useLanguage();
  return (
    <View style={[styles.item, severityItemStyle(alert.severity)]}>
      <View style={styles.itemHeader}>
        <SeverityBadge severity={alert.severity} />
        <Text style={styles.meta}>{t.alertTypes[alert.type] ?? alert.type}</Text>
      </View>
      <Text style={[styles.itemTitle, severityTitleStyle(alert.severity)]}>{alert.title}</Text>
      <Text style={styles.body}>{alert.message}</Text>
      {alert.eventDate ? <Text style={styles.meta}>{formatDate(alert.eventDate)}</Text> : null}
    </View>
  );
}

// Notification Service screen: current warnings, inbox, spending entry and the reminder settings.
// Every number and sentence in a warning comes from the service; nothing is computed here.
export default function NotificationsScreen({ session, onBack, onCashUpdated, onCalculated }: Props) {
  const { t } = useLanguage();
  const userId = session.userId;
  const spendingOptions = SPENDING_CATEGORIES.map((value) => ({ value, label: t.spendingCategories[value] }));

  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  // null = no Finance profile yet (the service has nothing to forecast)
  const [summary, setSummary] = useState<AlertsSummary | null>(null);
  const [inbox, setInbox] = useState<Inbox | null>(null);
  const [spending, setSpending] = useState<SpendingEntry[]>([]);

  const [explanation, setExplanation] = useState("");
  const [explaining, setExplaining] = useState(false);
  const [explainError, setExplainError] = useState("");

  const [inboxError, setInboxError] = useState("");

  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState<SpendingCategory>("FOOD");
  const [note, setNote] = useState("");
  const [adding, setAdding] = useState(false);
  const [spendingError, setSpendingError] = useState("");
  const [spendingNotice, setSpendingNotice] = useState("");
  // the last spending with the cash estimate right after it: asks whether the savings and the score should follow
  const [cashPrompt, setCashPrompt] = useState<{ spendingId: number; cashNow: number; cashAsOf: string } | null>(null);

  const [limit, setLimit] = useState("");
  const [reminderDays, setReminderDays] = useState(3);
  const [savingSettings, setSavingSettings] = useState(false);
  const [settingsMessage, setSettingsMessage] = useState("");
  const [settingsError, setSettingsError] = useState("");

  // the alerts call writes new warnings to the inbox, so it runs first and the inbox is read afterwards
  const reloadAlertsAndInbox = useCallback(async () => {
    const alerts = await getAlerts(userId);
    const [newInbox, newSpending] = await Promise.all([getInbox(userId), listSpending(userId)]);
    setSummary(alerts);
    setInbox(newInbox);
    setSpending(newSpending);
    return alerts;
  }, [userId]);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setLoadError("");
    try {
      const [, settings] = await Promise.all([reloadAlertsAndInbox(), getSettings(userId)]);
      setLimit(settings.monthlyLimit !== null ? String(Math.round(settings.monthlyLimit)) : "");
      setReminderDays(settings.reminderDays);
    } catch (err) {
      setLoadError(errorText(t, err));
    } finally {
      setLoading(false);
    }
  }, [reloadAlertsAndInbox, userId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const refreshInbox = async () => setInbox(await getInbox(userId));

  const handleMarkRead = async (id: number) => {
    setInboxError("");
    try {
      await markRead(userId, id);
      await refreshInbox();
    } catch (err) {
      setInboxError(errorText(t, err));
    }
  };

  const handleMarkAllRead = async () => {
    setInboxError("");
    try {
      await markAllRead(userId);
      await refreshInbox();
    } catch (err) {
      setInboxError(errorText(t, err));
    }
  };

  const handleExplain = async () => {
    setExplaining(true);
    setExplainError("");
    try {
      setExplanation((await explainAlerts()).explanation);
    } catch (err) {
      setExplainError(errorText(t, err));
    } finally {
      setExplaining(false);
    }
  };

  const handleAddSpending = async () => {
    if (!(Number(amount) > 0)) {
      setSpendingError(t.amountRequired);
      return;
    }
    setAdding(true);
    setSpendingError("");
    setSpendingNotice("");
    setCashPrompt(null);
    try {
      const recorded = await recordSpending(userId, { amount: Number(amount), category, note });
      setAmount("");
      setNote("");
      setSpendingNotice(
        !recorded.alertsAvailable
          ? t.spendingSavedUnchecked
          : recorded.newAlerts.length > 0
            ? t.spendingSavedNewAlerts(recorded.newAlerts.length)
            : t.saved
      );
      const alerts = await reloadAlertsAndInbox();
      if (recorded.alertsAvailable && alerts) {
        setCashPrompt({ spendingId: recorded.spending.id, cashNow: alerts.cashNow, cashAsOf: alerts.cashAsOf });
      }
    } catch (err) {
      setSpendingError(errorText(t, err));
    } finally {
      setAdding(false);
    }
  };

  // the warnings are computed from the cash; a failed refresh must not hide that the cash itself was saved
  const handleCashUpdated = (cash: number) => {
    onCashUpdated(cash);
    reloadAlertsAndInbox().catch((err) => setSpendingError(errorText(t, err)));
  };

  const confirmDelete = (entry: SpendingEntry) => {
    Alert.alert(t.deleteSpending, `${t.formatMoney(entry.amount)} · ${t.spendingCategories[entry.category] ?? entry.category}`, [
      { text: t.cancel, style: "cancel" },
      {
        text: t.delete,
        style: "destructive",
        onPress: async () => {
          setSpendingError("");
          setSpendingNotice("");
          setCashPrompt(null);
          try {
            await deleteSpending(userId, entry.id);
            await reloadAlertsAndInbox();
          } catch (err) {
            setSpendingError(errorText(t, err));
          }
        },
      },
    ]);
  };

  const handleSaveSettings = async () => {
    setSavingSettings(true);
    setSettingsError("");
    setSettingsMessage("");
    try {
      const saved = await saveSettings(userId, { monthlyLimit: limit ? Number(limit) : null, reminderDays });
      setLimit(saved.monthlyLimit !== null ? String(Math.round(saved.monthlyLimit)) : "");
      setReminderDays(saved.reminderDays);
      setSettingsMessage(t.settingsSaved);
      // the limit and the reminder window change the warnings
      await reloadAlertsAndInbox();
    } catch (err) {
      setSettingsError(errorText(t, err));
    } finally {
      setSavingSettings(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={colors.primary} />
      </View>
    );
  }

  if (loadError) {
    return (
      <ScrollView contentContainerStyle={styles.container}>
        <Text style={styles.heading}>{t.notifications}</Text>
        <Text style={styles.error}>{loadError}</Text>
        <PrimaryButton title={t.tryAgain} onPress={() => void loadAll()} />
        <PrimaryButton title={t.backToProfile} variant="outline" onPress={onBack} />
      </ScrollView>
    );
  }

  const unread = inbox?.unreadCount ?? 0;

  return (
    <View style={styles.flex}>
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
        <Text style={styles.heading}>{t.notifications}</Text>

        {summary ? (
          <Card title={t.cardThisMonth}>
            <Text style={styles.body}>{t.estimatedCash(t.formatMoney(summary.cashNow))}</Text>
            <Text style={styles.body}>
              {t.spentThisMonth(
                t.formatMoney(summary.monthSpent),
                summary.monthlyLimit !== null ? t.formatMoney(summary.monthlyLimit) : null
              )}
            </Text>
            <Text style={styles.body}>{t.fixedPayments(t.formatMoney(summary.fixedMonthly))}</Text>
          </Card>
        ) : null}

        <Card title={t.cardAlerts}>
          {!summary ? (
            <Text style={styles.muted}>{t.noProfileForAlerts}</Text>
          ) : summary.alerts.length === 0 ? (
            <Text style={styles.muted}>{t.noAlerts}</Text>
          ) : (
            summary.alerts.map((alert) => <AlertRow key={alert.dedupeKey} alert={alert} />)
          )}
          {summary && summary.alerts.length > 0 ? (
            <>
              {explanation ? (
                <View style={styles.explanation}>
                  <CollapsibleText text={explanation} style={styles.body} />
                </View>
              ) : null}
              {explainError ? <Text style={styles.error}>{explainError}</Text> : null}
              <PrimaryButton
                title={explanation ? t.explainAgain : t.coachExplainAlerts}
                variant="outline"
                onPress={handleExplain}
                loading={explaining}
              />
            </>
          ) : null}
        </Card>

        <Card title={unread > 0 ? t.inboxUnread(unread) : t.inbox}>
          {inbox && inbox.items.length > 0 ? (
            <>
              {unread > 0 ? <TextButton title={t.markAllRead} onPress={handleMarkAllRead} /> : null}
              {inbox.items.map((item) => {
                const isUnread = item.readAt === null;
                return (
                  <View key={item.id} style={[styles.item, isUnread && styles.unreadItem, severityItemStyle(item.severity), !isUnread && styles.readItem]}>
                    <View style={styles.itemHeader}>
                      {isUnread ? <View style={styles.unreadDot} /> : null}
                      <SeverityBadge severity={item.severity} />
                      <Text style={styles.meta}>{formatDate(item.createdAt)}</Text>
                    </View>
                    <Text style={[styles.itemTitle, severityTitleStyle(item.severity)]}>{item.title}</Text>
                    <Text style={styles.body}>{item.message}</Text>
                    {isUnread ? <TextButton title={t.markRead} onPress={() => handleMarkRead(item.id)} /> : null}
                  </View>
                );
              })}
            </>
          ) : (
            <Text style={styles.muted}>{t.inboxEmpty}</Text>
          )}
          {inboxError ? <Text style={styles.error}>{inboxError}</Text> : null}
        </Card>

        <Card title={t.addSpending}>
          <Field
            label={t.amount}
            value={amount}
            onChangeText={(value) => setAmount(value.replace(/\D/g, ""))}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder={t.example("450")}
          />
          <ChipGroup label={t.category} options={spendingOptions} value={category} onChange={setCategory} />
          <Field label={t.noteOptional} value={note} onChangeText={setNote} autoCapitalize="sentences" maxLength={200} />
          {spendingError ? <Text style={styles.error}>{spendingError}</Text> : null}
          {spendingNotice ? <Text style={styles.success}>{spendingNotice}</Text> : null}
          <PrimaryButton title={t.addSpending} onPress={handleAddSpending} loading={adding} />
          {cashPrompt ? (
            <SpendingCashPrompt
              key={cashPrompt.spendingId}
              userId={userId}
              cashNow={cashPrompt.cashNow}
              cashAsOf={cashPrompt.cashAsOf}
              onCashUpdated={handleCashUpdated}
              onCalculated={onCalculated}
            />
          ) : null}
        </Card>

        <Card title={t.spendingThisMonth}>
          {spending.length === 0 ? (
            <Text style={styles.muted}>{t.noSpending}</Text>
          ) : (
            spending.map((entry) => (
              <View key={entry.id} style={styles.spendingRow}>
                <View style={styles.flex}>
                  <Text style={styles.itemTitle}>
                    {t.formatMoney(entry.amount)} · {t.spendingCategories[entry.category] ?? entry.category}
                  </Text>
                  <Text style={styles.meta}>
                    {formatDate(entry.spentOn)}
                    {entry.note ? ` · ${entry.note}` : ""}
                  </Text>
                </View>
                <TextButton title={t.delete} tone="danger" onPress={() => confirmDelete(entry)} />
              </View>
            ))
          )}
        </Card>

        <Card title={t.settings}>
          <Field
            label={t.monthlyLimit}
            value={limit}
            onChangeText={(value) => setLimit(value.replace(/\D/g, ""))}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder={t.noOwnLimit}
            hint={t.monthlyLimitHint}
          />
          <ChipGroup
            label={t.reminderDays}
            options={REMINDER_OPTIONS}
            value={reminderDays}
            onChange={setReminderDays}
          />
          {settingsError ? <Text style={styles.error}>{settingsError}</Text> : null}
          {settingsMessage ? <Text style={styles.success}>{settingsMessage}</Text> : null}
          <PrimaryButton title={t.saveSettings} onPress={handleSaveSettings} loading={savingSettings} />
        </Card>

        <PrimaryButton title={t.backToProfile} variant="outline" onPress={onBack} />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  center: { flex: 1, alignItems: "center", justifyContent: "center" },
  container: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  heading: { fontSize: 24, fontWeight: "700", color: colors.text, marginBottom: spacing.lg },
  body: { color: colors.text, lineHeight: 20 },
  muted: { color: colors.muted },
  meta: { color: colors.muted, fontSize: 12 },
  explanation: { marginTop: spacing.md },
  error: { color: colors.danger, marginTop: spacing.sm },
  success: { color: colors.success, marginTop: spacing.sm },
  item: { borderTopWidth: 1, borderTopColor: colors.border, paddingVertical: spacing.md },
  // the severity colour replaces the unread background, so read items are dimmed instead
  readItem: { opacity: 0.7 },
  unreadItem: { backgroundColor: colors.background, marginHorizontal: -spacing.sm, paddingHorizontal: spacing.sm, borderRadius: 8 },
  itemHeader: { flexDirection: "row", alignItems: "center", gap: spacing.sm, marginBottom: spacing.xs },
  itemTitle: { color: colors.text, fontWeight: "600", marginBottom: 2 },
  unreadDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: colors.primary },
  badge: { paddingHorizontal: spacing.sm, paddingVertical: 2, borderRadius: 10 },
  badgeText: { fontSize: 11, fontWeight: "700", letterSpacing: 0.5 },
  spendingRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    borderTopWidth: 1,
    borderTopColor: colors.border,
    paddingVertical: spacing.sm,
  },
});
