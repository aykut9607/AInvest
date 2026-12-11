import type { Segment } from "./api";

// Identity's read-only admin endpoints (GET /api/admin/**, role ADMIN only). Users are shown by label
// (user01, user02 ... in sign-up order); e-mail addresses are not stored, so there is none to show.

export interface AdminStats {
  totalUsers: number;
  verifiedUsers: number;
  registeredLast7Days: number;
  admins: number;
}

export interface AdminFinance {
  monthlyIncome: number;
  monthlyExpenses: number;
  monthlyDebtPayment: number;
  totalDebt: number;
  cashReserve: number;
  investmentAmount: number;
  riskPreference: string | null;
}

export interface AdminIq {
  score: number;
  segment: Segment;
  calculatedAt: string | null;
  // the calculation before the latest one; null when the user has calculated only once
  previousScore: number | null;
  previousSegment: Segment | null;
  previousCalculatedAt: string | null;
  // the first calculation (null after only one); with 100+ calculations the oldest of the last 100
  firstScore: number | null;
  firstSegment: Segment | null;
  firstCalculatedAt: string | null;
  calculations: number;
}

export interface AdminUser {
  label: string;
  userNo: number;
  role: string;
  emailVerified: boolean;
  createdAt: string;
  finance: AdminFinance | null;
  iq: AdminIq | null;
}

export interface AdminUsersPage {
  page: number;
  size: number;
  totalUsers: number;
  financeAvailable: boolean;
  iqAvailable: boolean;
  users: AdminUser[];
}
