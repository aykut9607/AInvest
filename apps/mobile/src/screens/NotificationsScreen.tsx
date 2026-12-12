import { useCallback, useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import Card from "../components/Card";
import ChipGroup from "../components/ChipGroup";
import Field from "../components/Field";
import PrimaryButton from "../components/PrimaryButton";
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
import { formatDate, formatMoney } from "../lib/format";
import { colors, spacing } from "../theme";
import type {
  AlertType,
  AlertsSummary,
  AuthSession,
  Inbox,
  NotificationAlert,
  NotificationSeverity,
  SpendingCategory,
  SpendingEntry,
} from "../types";

interface Props {
  session: AuthSession;
  onBack: () => void;
}

const SEVERITY: Record<NotificationSeverity, { label: string; color: string; soft: string }> = {
  CRITICAL: { label: "CRITICAL", color: colors.danger, soft: colors.dangerSoft },
  WARNING: { label: "WARNING", color: colors.warning, soft: colors.warningSoft },
  INFO: { label: "INFO", color: colors.success, soft: colors.successSoft },
};

// advisor, 12 Dec: items are red (problems) or green (information); the critical ones darker and bold
function severityItemStyle(severity: NotificationSeverity) {
  const info = SEVERITY[severity] ?? SEVERITY.INFO;
  return { backgroundColor: info.soft, borderLeftWidth: 4, borderLeftColor: info.color, paddingHorizontal: spacing.sm, borderRadius: 8, marginTop: spacing.sm };
}

function severityTitleStyle(severity: NotificationSeverity) {
  const info = SEVERITY[severity] ?? SEVERITY.INFO;
  return { color: severity === "INFO" ? colors.success : info.color, fontWeight: severity === "CRITICAL" ? ("800" as const) : ("600" as const) };
}

const ALERT_TYPE_LABELS: Record<AlertType, string> = {
  PAYMENT_DUE: "Payment due",
  SHORTFALL_RISK: "Cash shortfall risk",
  MONTHLY_DEFICIT: "Monthly deficit",
  BUDGET_EXCEEDED: "Budget exceeded",
  BUDGET_NEAR: "Budget nearly used",
  LARGE_SPENDING: "Large spending",
  SETUP: "Setup",
};

const SPENDING_CATEGORY_LABELS: Record<SpendingCategory, string> = {
  FOOD: "Food",
  SHOPPING: "Shopping",
  TRANSPORT: "Transport",
  ENTERTAINMENT: "Fun",
  HEALTH: "Health",
  EDUCATION: "Education",
  TRAVEL: "Travel",
  OTHER: "Other",
};

const SPENDING_OPTIONS = (Object.keys(SPENDING_CATEGORY_LABELS) as SpendingCategory[]).map((value) => ({
  value,
  label: SPENDING_CATEGORY_LABELS[value],
}));

const REMINDER_OPTIONS = [0, 1, 2, 3, 4, 5, 6, 7].map((value) => ({ value, label: String(value) }));

// same technical limit as the other amounts (15 digits)
const AMOUNT_MAX_DIGITS = 15;

const errorText = (err: unknown, fallback: string) => (err instanceof Error ? err.message : fallback);

function SeverityBadge({ severity }: { severity: NotificationSeverity }) {
  const info = SEVERITY[severity] ?? SEVERITY.INFO;
  return (
    <View style={[styles.badge, { backgroundColor: info.soft }]}>
      <Text style={[styles.badgeText, { color: info.color }]}>{info.label}</Text>
    </View>
  );
}

function AlertRow({ alert }: { alert: NotificationAlert }) {
  return (
    <View style={[styles.item, severityItemStyle(alert.severity)]}>
      <View style={styles.itemHeader}>
        <SeverityBadge severity={alert.severity} />
        <Text style={styles.meta}>{ALERT_TYPE_LABELS[alert.type] ?? alert.type}</Text>
      </View>
      <Text style={[styles.itemTitle, severityTitleStyle(alert.severity)]}>{alert.title}</Text>
      <Text style={styles.body}>{alert.message}</Text>
      {alert.eventDate ? <Text style={styles.meta}>{formatDate(alert.eventDate)}</Text> : null}
    </View>
  );
}

// Notification Service screen: current warnings, inbox, spending entry and the reminder settings.
// Every number and sentence in a warning comes from the service; nothing is computed here.
export default function NotificationsScreen({ session, onBack }: Props) {
  const userId = session.userId;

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
  }, [userId]);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setLoadError("");
    try {
      const [, settings] = await Promise.all([reloadAlertsAndInbox(), getSettings(userId)]);
      setLimit(settings.monthlyLimit !== null ? String(Math.round(settings.monthlyLimit)) : "");
      setReminderDays(settings.reminderDays);
    } catch (err) {
      setLoadError(errorText(err, "Could not load the notifications."));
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
      setInboxError(errorText(err, "Could not update the notification."));
    }
  };

  const handleMarkAllRead = async () => {
    setInboxError("");
    try {
      await markAllRead(userId);
      await refreshInbox();
    } catch (err) {
      setInboxError(errorText(err, "Could not update the notifications."));
    }
  };

  const handleExplain = async () => {
    setExplaining(true);
    setExplainError("");
    try {
      setExplanation((await explainAlerts()).explanation);
    } catch (err) {
      setExplainError(errorText(err, "Could not get an explanation."));
    } finally {
      setExplaining(false);
    }
  };

  const handleAddSpending = async () => {
    if (!(Number(amount) > 0)) {
      setSpendingError("Amount must be greater than zero.");
      return;
    }
    setAdding(true);
    setSpendingError("");
    setSpendingNotice("");
    try {
      const recorded = await recordSpending(userId, { amount: Number(amount), category, note });
      setAmount("");
      setNote("");
      setSpendingNotice(
        !recorded.alertsAvailable
          ? "Saved. It will be checked against your budget once your profile is available."
          : recorded.newAlerts.length > 0
            ? `Saved. ${recorded.newAlerts.length} new warning(s) below.`
            : "Saved."
      );
      await reloadAlertsAndInbox();
    } catch (err) {
      setSpendingError(errorText(err, "Could not save the spending."));
    } finally {
      setAdding(false);
    }
  };

  const confirmDelete = (entry: SpendingEntry) => {
    Alert.alert("Delete spending", `${formatMoney(entry.amount)} · ${SPENDING_CATEGORY_LABELS[entry.category] ?? entry.category}`, [
      { text: "Cancel", style: "cancel" },
      {
        text: "Delete",
        style: "destructive",
        onPress: async () => {
          setSpendingError("");
          setSpendingNotice("");
          try {
            await deleteSpending(userId, entry.id);
            await reloadAlertsAndInbox();
          } catch (err) {
            setSpendingError(errorText(err, "Could not delete the spending."));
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
      setSettingsMessage("Settings saved.");
      // the limit and the reminder window change the warnings
      await reloadAlertsAndInbox();
    } catch (err) {
      setSettingsError(errorText(err, "Could not save the settings."));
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
        <Text style={styles.heading}>Notifications</Text>
        <Text style={styles.error}>{loadError}</Text>
        <PrimaryButton title="Try again" onPress={() => void loadAll()} />
        <PrimaryButton title="Back to profile" variant="outline" onPress={onBack} />
      </ScrollView>
    );
  }

  const unread = inbox?.unreadCount ?? 0;

  return (
    <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
        <Text style={styles.heading}>Notifications</Text>

        {summary ? (
          <Card title="This month">
            <Text style={styles.body}>Estimated cash today: {formatMoney(summary.cashNow)}</Text>
            <Text style={styles.body}>
              Spent this month: {formatMoney(summary.monthSpent)}
              {summary.monthlyLimit !== null ? ` of ${formatMoney(summary.monthlyLimit)}` : " (no monthly limit)"}
            </Text>
            <Text style={styles.body}>Fixed monthly payments: {formatMoney(summary.fixedMonthly)}</Text>
          </Card>
        ) : null}

        <Card title="Alerts">
          {!summary ? (
            <Text style={styles.muted}>Fill in your financial profile first; the alerts are calculated from it.</Text>
          ) : summary.alerts.length === 0 ? (
            <Text style={styles.muted}>No warnings right now.</Text>
          ) : (
            summary.alerts.map((alert) => <AlertRow key={alert.dedupeKey} alert={alert} />)
          )}
          {summary && summary.alerts.length > 0 ? (
            <>
              {explanation ? <Text style={[styles.body, styles.explanation]}>{explanation}</Text> : null}
              {explainError ? <Text style={styles.error}>{explainError}</Text> : null}
              <PrimaryButton
                title={explanation ? "Explain again" : "Coach, explain these alerts"}
                variant="outline"
                onPress={handleExplain}
                loading={explaining}
              />
            </>
          ) : null}
        </Card>

        <Card title={unread > 0 ? `Inbox (${unread} unread)` : "Inbox"}>
          {inbox && inbox.items.length > 0 ? (
            <>
              {unread > 0 ? <TextButton title="Mark all as read" onPress={handleMarkAllRead} /> : null}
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
                    {isUnread ? <TextButton title="Mark as read" onPress={() => handleMarkRead(item.id)} /> : null}
                  </View>
                );
              })}
            </>
          ) : (
            <Text style={styles.muted}>Your inbox is empty.</Text>
          )}
          {inboxError ? <Text style={styles.error}>{inboxError}</Text> : null}
        </Card>

        <Card title="Add spending">
          <Field
            label="Amount"
            value={amount}
            onChangeText={(value) => setAmount(value.replace(/\D/g, ""))}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder="e.g. 450"
          />
          <ChipGroup label="Category" options={SPENDING_OPTIONS} value={category} onChange={setCategory} />
          <Field label="Note (optional)" value={note} onChangeText={setNote} autoCapitalize="sentences" maxLength={200} />
          {spendingError ? <Text style={styles.error}>{spendingError}</Text> : null}
          {spendingNotice ? <Text style={styles.success}>{spendingNotice}</Text> : null}
          <PrimaryButton title="Add spending" onPress={handleAddSpending} loading={adding} />
        </Card>

        <Card title="Spending this month">
          {spending.length === 0 ? (
            <Text style={styles.muted}>No spending recorded this month.</Text>
          ) : (
            spending.map((entry) => (
              <View key={entry.id} style={styles.spendingRow}>
                <View style={styles.flex}>
                  <Text style={styles.itemTitle}>
                    {formatMoney(entry.amount)} · {SPENDING_CATEGORY_LABELS[entry.category] ?? entry.category}
                  </Text>
                  <Text style={styles.meta}>
                    {formatDate(entry.spentOn)}
                    {entry.note ? ` · ${entry.note}` : ""}
                  </Text>
                </View>
                <TextButton title="Delete" tone="danger" onPress={() => confirmDelete(entry)} />
              </View>
            ))
          )}
        </Card>

        <Card title="Settings">
          <Field
            label="Monthly spending limit"
            value={limit}
            onChangeText={(value) => setLimit(value.replace(/\D/g, ""))}
            keyboardType="number-pad"
            maxLength={AMOUNT_MAX_DIGITS}
            placeholder="No own limit"
            hint="Empty = the planned spending of your profile is used."
          />
          <ChipGroup
            label="Remind me this many days before a payment"
            options={REMINDER_OPTIONS}
            value={reminderDays}
            onChange={setReminderDays}
          />
          {settingsError ? <Text style={styles.error}>{settingsError}</Text> : null}
          {settingsMessage ? <Text style={styles.success}>{settingsMessage}</Text> : null}
          <PrimaryButton title="Save settings" onPress={handleSaveSettings} loading={savingSettings} />
        </Card>

        <PrimaryButton title="Back to profile" variant="outline" onPress={onBack} />
      </ScrollView>
    </KeyboardAvoidingView>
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
