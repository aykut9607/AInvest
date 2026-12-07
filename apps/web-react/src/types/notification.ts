// Notification Service (Spring Boot :8083, through the gateway /api/notifications/{userId}/**).
// Every number and sentence in an alert is computed by the service; the UI only shows them.

export type NotificationSeverity = "CRITICAL" | "WARNING" | "INFO";

export type AlertType =
  | "PAYMENT_DUE"
  | "SHORTFALL_RISK"
  | "MONTHLY_DEFICIT"
  | "BUDGET_EXCEEDED"
  | "BUDGET_NEAR"
  | "LARGE_SPENDING"
  | "SETUP";

export type SpendingCategory = "FOOD" | "SHOPPING" | "TRANSPORT" | "ENTERTAINMENT" | "HEALTH" | "EDUCATION" | "TRAVEL" | "OTHER";

export interface NotificationAlert {
  type: AlertType;
  severity: NotificationSeverity;
  title: string;
  message: string;
  eventDate: string | null;
  dedupeKey: string;
  facts: Record<string, unknown>;
}

// GET .../alerts
export interface AlertsSummary {
  today: string;
  cashAsOf: string;
  cashNow: number;
  monthlyIncome: number;
  incomeDay: number | null;
  fixedMonthly: number;
  plannedMonthlySpending: number;
  spendingLast30Days: number;
  monthSpent: number;
  // null = no limit (no own limit and no spread-out spending in the profile)
  monthlyLimit: number | null;
  limitSource: "SETTINGS" | "PROFILE" | null;
  newCount: number;
  alerts: NotificationAlert[];
}

export interface SpendingEntry {
  id: number;
  amount: number;
  category: SpendingCategory;
  note: string | null;
  spentOn: string;
  createdAt: string;
}

export interface SpendingInput {
  amount: number;
  category: SpendingCategory;
  note?: string;
  // ISO date; default today
  spentOn?: string;
}

// POST .../spending: the saved entry and the warnings it caused right away
export interface SpendingRecorded {
  spending: SpendingEntry;
  // false = the profile is missing or Finance is down: saved, but not checked yet
  alertsAvailable: boolean;
  newAlerts: NotificationAlert[];
}

export interface NotificationSettings {
  monthlyLimit: number | null;
  reminderDays: number;
}

export interface InboxItem {
  id: number;
  type: AlertType;
  severity: NotificationSeverity;
  title: string;
  message: string;
  eventDate: string | null;
  facts: Record<string, unknown>;
  createdAt: string;
  readAt: string | null;
}

export interface Inbox {
  unreadCount: number;
  items: InboxItem[];
}
