export type Segment = "LOW" | "MEDIUM" | "HIGH";

export interface AuthSession {
  accessToken: string;
  refreshToken: string;
  // JWT "sub" claim from the Identity service, used as the userId in the other services
  userId: string;
  email: string;
  // JWT "role" claim: "ADMIN" opens the admin screen instead of the user screens
  role?: string;
  // from Identity's AuthResponse; false right after registration until the e-mailed code is entered
  emailVerified?: boolean;
}

// form values are kept as strings while typing, converted to numbers on submit
export interface ProfileForm {
  monthlyIncome: string;
  monthlyExpenses: string;
  monthlyDebtPayment: string;
  totalDebt: string;
  cashReserve: string;
  investmentAmount: string;
  impatienceLevel: number;
  // "" = no fixed salary day, otherwise "1".."31"
  incomeDay: string;
  payments: PaymentRow[];
}

// one regular monthly payment of the profile: CREDIT items add up to monthlyDebtPayment, the others to
// monthlyExpenses (the Finance service derives both totals from them); dueDay 1-31, null = no fixed day
export type MonthlyPaymentCategory = "RENT" | "HOME" | "CAR" | "BILLS" | "CREDIT" | "OTHER";

export interface MonthlyPayment {
  category: MonthlyPaymentCategory;
  name?: string | null;
  amount: number;
  dueDay?: number | null;
}

// a payment item row while typing: amount and day are digit strings, day "" = no fixed day
export interface PaymentRow {
  key: string;
  category: MonthlyPaymentCategory;
  name: string;
  amount: string;
  dueDay: string;
}

// saved profile fields this app does not edit (set on the web). PUT replaces the whole profile, so they are sent back
// unchanged on save; leaving them out would delete the payment habits
export interface KeptProfileFields {
  billsOnTime?: string | null;
  minimumPaymentMonths?: string | null;
  latePayments?: string | null;
  riskPreference?: string | null;
}

export interface FinancialProfile extends KeptProfileFields {
  userId: string;
  // salary day and the payment items; absent on servers that do not have them yet
  incomeDay?: number | null;
  monthlyPayments?: MonthlyPayment[];
  monthlyIncome: number;
  monthlyExpenses: number;
  monthlyDebtPayment: number;
  totalDebt: number;
  cashReserve: number;
  investmentAmount: number;
  impatienceLevel: number;
}

// v2 rules replace the score; v3 rules (SOLVENCY_CAP, WEALTH_RUNWAY) only label how the factor points were shaped
export type AppliedRule = "VERY_HIGH_INCOME" | "VERY_HIGH_WEALTH" | "EXTREME_DEBT" | "SOLVENCY_CAP" | "WEALTH_RUNWAY";

// shape of the factorBreakdown object produced by the Financial IQ service (contracts/schemas, v2 and v3)
export interface FactorBreakdown {
  version?: string;
  factors: Record<string, number>;
  // v3 and later: the maximum points of each factor (absent in v2, where the fixed 25/25/25/15/10 table applies)
  factorMaximums?: Record<string, number>;
  warnings: string[];
  appliedRule?: AppliedRule | null;
}

export interface IqResult {
  score: number;
  segment: Segment;
  breakdown: FactorBreakdown | null;
}

export interface Explanation {
  explanation: string;
  disclaimer: string;
}

// standard envelope returned by the .NET services (Result pattern)
export interface ApiResult<T> {
  data: T | null;
  success: boolean;
  message: string;
}

// ---- Notification Service (through the gateway /api/notifications/{userId}/**; plain JSON, no envelope) ----------
// every number and sentence in an alert is computed by the service; the app only shows them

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

// GET .../alerts (also writes new warnings to the inbox)
export interface AlertsSummary {
  today: string;
  // the day the profile (and its cash) was saved
  cashAsOf: string;
  cashNow: number;
  monthlyIncome: number;
  incomeDay: number | null;
  fixedMonthly: number;
  monthSpent: number;
  // null = no limit
  monthlyLimit: number | null;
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
}

// POST .../spending: the saved entry and the warnings it caused right away
export interface SpendingRecorded {
  spending: SpendingEntry;
  // false = the profile is missing or Finance is down: saved, but not checked yet
  alertsAvailable: boolean;
  newAlerts: NotificationAlert[];
}

export interface NotificationSettings {
  // null = no own limit (the service falls back to the profile's planned spending)
  monthlyLimit: number | null;
  // 0-7 days before a payment's due day
  reminderDays: number;
}

export interface InboxItem {
  id: number;
  type: AlertType;
  severity: NotificationSeverity;
  title: string;
  message: string;
  eventDate: string | null;
  createdAt: string;
  readAt: string | null;
}

export interface Inbox {
  unreadCount: number;
  items: InboxItem[];
}

// GET /ai/explain-alerts: the coach explains the current alerts (numbers only from the alerts' facts)
export interface AlertsExplanation {
  explanation: string;
  alertCount: number;
  fallbackUsed?: boolean;
}

// --- admin (Identity GET /api/admin/**, role ADMIN only; read-only) ---

export interface AdminStats {
  totalUsers: number;
  verifiedUsers: number;
  registeredLast7Days: number;
  admins: number;
}

export interface AdminUser {
  // user01, user02 ... in sign-up order; e-mail addresses are not stored
  label: string;
  userNo: number;
  role: string;
  emailVerified: boolean;
  createdAt: string;
  finance: {
    monthlyIncome: number;
    monthlyExpenses: number;
    monthlyDebtPayment: number;
    totalDebt: number;
    cashReserve: number;
    investmentAmount: number;
  } | null;
  iq: {
    score: number;
    segment: Segment;
    previousScore: number | null;
    previousSegment: Segment | null;
    firstScore: number | null;
    firstSegment: Segment | null;
    calculations: number;
  } | null;
}

export interface AdminUsersPage {
  page: number;
  size: number;
  totalUsers: number;
  financeAvailable: boolean;
  iqAvailable: boolean;
  users: AdminUser[];
}
