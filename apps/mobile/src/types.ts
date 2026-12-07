export type Segment = "LOW" | "MEDIUM" | "HIGH";

export interface AuthSession {
  accessToken: string;
  refreshToken: string;
  // JWT "sub" claim from the Identity service, used as the userId in the other services
  userId: string;
  email: string;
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
}

export interface MonthlyPayment {
  category: "RENT" | "HOME" | "CAR" | "BILLS" | "CREDIT" | "OTHER";
  name?: string | null;
  amount: number;
  dueDay?: number | null;
}

// saved profile fields this app does not edit (set on the web). PUT replaces the whole profile, so they are sent back
// unchanged on save; leaving them out would delete the payment items, the salary day and the payment habits
export interface KeptProfileFields {
  incomeDay?: number | null;
  monthlyPayments?: MonthlyPayment[];
  billsOnTime?: string | null;
  minimumPaymentMonths?: string | null;
  latePayments?: string | null;
  riskPreference?: string | null;
}

export interface FinancialProfile extends KeptProfileFields {
  userId: string;
  monthlyIncome: number;
  monthlyExpenses: number;
  monthlyDebtPayment: number;
  totalDebt: number;
  cashReserve: number;
  investmentAmount: number;
  impatienceLevel: number;
}

export type AppliedRule = "VERY_HIGH_INCOME" | "VERY_HIGH_WEALTH" | "EXTREME_DEBT";

// shape of the factorBreakdown object produced by the Financial IQ service (contract v2: 5 factors,
// no self-reported risk any more)
export interface FactorBreakdown {
  version?: string;
  factors: Record<string, number>;
  warnings: string[];
  // set when an extreme amount decided the score instead of the 5 factors; null/absent otherwise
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
