import type { ApiResult, FactorBreakdown, FinancialProfile, IqResult, KeptProfileFields, ProfileForm, Segment } from "../types";
import { paymentTotals, paymentsFromRows } from "../lib/monthlyPayments";
import { authorizedRequest } from "./authorizedRequest";
import { ApiError, errorFrom } from "./http";

interface CalculateIqResponse {
  score: number;
  segment: Segment;
  // contract v2 sends an object; a v1 server sent the same JSON as a string
  factorBreakdown: FactorBreakdown | string | null;
}

// every call goes through the gateway, which only lets a user reach their own /api/Profiles/{userId} (403 otherwise)

// returns null when the user has no profile yet (404), so the form simply starts empty
export async function getProfile(userId: string): Promise<FinancialProfile | null> {
  const { status, body } = await authorizedRequest<ApiResult<FinancialProfile>>(
    `/api/Profiles/${encodeURIComponent(userId)}`
  );

  if (status === 404) return null;
  if (status !== 200 || !body?.data) {
    throw errorFrom(body, "loadProfileFailed", status);
  }
  return body.data;
}

const KEPT_KEYS: (keyof KeptProfileFields)[] = [
  "billsOnTime",
  "minimumPaymentMonths",
  "latePayments",
  "riskPreference",
];

// the saved fields to send back on save (see KeptProfileFields); null and missing ones are left out
export function keptFields(profile: FinancialProfile | null): KeptProfileFields {
  const kept: Record<string, unknown> = {};
  if (!profile) return kept;
  for (const key of KEPT_KEYS) {
    if (profile[key] !== undefined && profile[key] !== null) kept[key] = profile[key];
  }
  return kept as KeptProfileFields;
}

// PUT replaces the whole profile: the edited fields plus the kept ones (see keptFields) make up the full body.
// With payment items the service derives expenses / installment from them; the same totals are sent so both agree.
export async function saveProfile(userId: string, form: ProfileForm, kept: KeptProfileFields = {}): Promise<void> {
  const totals = paymentTotals(form.payments);
  const { status, body } = await authorizedRequest<ApiResult<null>>(
    `/api/Profiles/${encodeURIComponent(userId)}`,
    {
      method: "PUT",
      body: {
        ...kept,
        monthlyIncome: toNumber(form.monthlyIncome),
        monthlyExpenses: totals.hasExpenses ? totals.expenses : toNumber(form.monthlyExpenses),
        monthlyDebtPayment: totals.hasCredit ? totals.credit : toNumber(form.monthlyDebtPayment),
        totalDebt: toNumber(form.totalDebt),
        cashReserve: toNumber(form.cashReserve),
        investmentAmount: toNumber(form.investmentAmount),
        impatienceLevel: form.impatienceLevel,
        incomeDay: form.incomeDay ? Number(form.incomeDay) : null,
        monthlyPayments: paymentsFromRows(form.payments),
      },
    }
  );

  if (status !== 200 || !body?.success) {
    throw errorFrom(body, "saveProfileFailed", status);
  }
}

// Only the cash changes (after a spending the user says came out of the savings). PUT replaces the whole profile, so it is
// read again right before and every other field goes back exactly as saved.
export async function updateCashReserve(userId: string, cashReserve: number): Promise<void> {
  const profile = await getProfile(userId);
  if (!profile) throw new ApiError("loadProfileFailed", 404);
  const { status, body } = await authorizedRequest<ApiResult<null>>(`/api/Profiles/${encodeURIComponent(userId)}`, {
    method: "PUT",
    body: {
      ...keptFields(profile),
      monthlyIncome: profile.monthlyIncome,
      monthlyExpenses: profile.monthlyExpenses,
      monthlyDebtPayment: profile.monthlyDebtPayment,
      totalDebt: profile.totalDebt,
      cashReserve,
      investmentAmount: profile.investmentAmount,
      impatienceLevel: profile.impatienceLevel,
      incomeDay: profile.incomeDay ?? null,
      monthlyPayments: profile.monthlyPayments ?? [],
    },
  });
  if (status !== 200 || !body?.success) {
    throw errorFrom(body, "saveProfileFailed", status);
  }
}

// Finance Profile forwards the profile to the Financial IQ service and returns its result
export async function calculateIq(userId: string): Promise<IqResult> {
  const { status, body } = await authorizedRequest<ApiResult<CalculateIqResponse>>(
    `/api/Profiles/${encodeURIComponent(userId)}/calculate-iq`,
    { method: "POST" }
  );

  if (status !== 200 || !body?.data) {
    throw errorFrom(body, "calculateFailed", status);
  }

  return {
    score: body.data.score,
    segment: body.data.segment,
    breakdown: parseBreakdown(body.data.factorBreakdown),
  };
}

// v2: factorBreakdown is already an object; a string (v1 server) is still parsed so both work
function parseBreakdown(raw: FactorBreakdown | string | null | undefined): FactorBreakdown | null {
  if (!raw) return null;
  if (typeof raw !== "string") return raw;
  try {
    return JSON.parse(raw) as FactorBreakdown;
  } catch {
    return null;
  }
}

// the form keeps digits only (see ProfileScreen), so grouping like "30.000" can't shrink to 30; empty fields count as 0
function toNumber(value: string): number {
  const parsed = Number(value.replace(/\D/g, ""));
  return Number.isFinite(parsed) ? parsed : 0;
}

// latest score for the top bar (advisor, 12 Dec: the IQ stays on screen); null = nothing calculated yet (404)
export async function getLatestIq(userId: string): Promise<{ score: number; segment: IqResult["segment"] } | null> {
  const { status, body } = await authorizedRequest<ApiResult<{ score: number; segment: IqResult["segment"] }>>(
    `/api/financial-iq/${encodeURIComponent(userId)}/latest`
  );
  if (status === 404) return null;
  if (status !== 200 || !body?.data) {
    throw errorFrom(body, "loadIqFailed", status);
  }
  return { score: body.data.score, segment: body.data.segment };
}
