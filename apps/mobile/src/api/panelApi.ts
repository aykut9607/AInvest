import type { ApiResult, FactorBreakdown, IqResult, Segment } from "../types";
import { authorizedRequest } from "./authorizedRequest";

// The panel tab's reads through the gateway (own user only): the latest IQ result, its history and the debt payoff plan.
// Same endpoints as the web (web-react api/iqApi.ts, financeApi.ts).

// PENDING_AI = calculated, the AI explanation is on the way; COMPLETE = explained; INVALIDATED = the AI could not explain it
export type AiStatus = "PENDING_AI" | "COMPLETE" | "INVALIDATED";

// the result the panel shows: the shape calculateIq returns plus what only /latest knows
export interface LatestIq extends IqResult {
  // ISO time of the calculation (UTC)
  calculatedAt: string | null;
  aiStatus: AiStatus | null;
  aiExplanation: string | null;
}

interface LatestIqResponse {
  score: number;
  segment: Segment;
  factorBreakdown: FactorBreakdown | string | null;
  createdAt?: string;
  updatedAt?: string;
  aiStatus?: string | null;
  aiExplanation?: string | null;
}

// GET /api/financial-iq/{userId}/history, oldest first
export interface IqTrendPoint {
  calculatedAt: string;
  score: number;
  segment: Segment;
  // difference to the previous calculation; null for the first one
  scoreChange: number | null;
  // average of this score and the two before it
  movingAverage3: number;
}

export interface DebtPayoffMonth {
  month: number;
  openingBalance: number;
  interest: number;
  payment: number;
  principal: number;
  closingBalance: number;
}

// GET /api/Profiles/{userId}/debt-payoff (amortisation of the saved totalDebt with the saved monthlyDebtPayment)
export interface DebtPayoff {
  totalDebt: number;
  monthlyPayment: number;
  // the rate actually used, 0.035 = 3.5 % a month
  monthlyInterestRate: number;
  // false: the installment does not cover the interest, or the debt is not paid within 600 months
  paidOff: boolean;
  months: number | null;
  totalInterest: number;
  totalPaid: number;
  schedule: DebtPayoffMonth[];
}

// a non-200 answer of these reads: the screen shows the service's own message, else its own "could not load" text
// (the shared ApiError codes have no wording for these reads; transport errors still come as ApiError)
export class PanelLoadError extends Error {
  constructor(
    public status: number,
    public serverMessage: string | null
  ) {
    super(serverMessage ?? `HTTP ${status}`);
  }
}

function failure(status: number, body: { message?: unknown } | null): PanelLoadError {
  const message = body && typeof body.message === "string" && body.message.length > 0 ? body.message : null;
  return new PanelLoadError(status, message);
}

const AI_STATUSES: AiStatus[] = ["PENDING_AI", "COMPLETE", "INVALIDATED"];

// null when nothing has been calculated yet (404)
export async function getLatestIq(userId: string): Promise<LatestIq | null> {
  const { status, body } = await authorizedRequest<ApiResult<LatestIqResponse>>(
    `/api/financial-iq/${encodeURIComponent(userId)}/latest`
  );
  if (status === 404) return null;
  if (status !== 200 || !body?.data) throw failure(status, body);

  const data = body.data;
  return {
    score: data.score,
    segment: data.segment,
    breakdown: parseBreakdown(data.factorBreakdown),
    calculatedAt: data.updatedAt || data.createdAt || null,
    // a value this version does not know counts as no status
    aiStatus: AI_STATUSES.includes(data.aiStatus as AiStatus) ? (data.aiStatus as AiStatus) : null,
    aiExplanation: data.aiExplanation?.trim() ? data.aiExplanation : null,
  };
}

// oldest first; [] when there is no history yet (404). take: 1-100
export async function getIqHistory(userId: string, take = 12): Promise<IqTrendPoint[]> {
  const count = Math.min(100, Math.max(1, Math.round(take)));
  const { status, body } = await authorizedRequest<ApiResult<IqTrendPoint[]>>(
    `/api/financial-iq/${encodeURIComponent(userId)}/history?take=${count}`
  );
  if (status === 404) return [];
  if (status !== 200 || !Array.isArray(body?.data)) throw failure(status, body);
  return body.data;
}

// null when there is no profile (404); monthlyInterestRate 0.035 = 3.5 % a month
export async function getDebtPayoff(userId: string, monthlyInterestRate: number): Promise<DebtPayoff | null> {
  const query = `?monthlyInterestRate=${encodeURIComponent(String(monthlyInterestRate))}`;
  const { status, body } = await authorizedRequest<ApiResult<DebtPayoff>>(
    `/api/Profiles/${encodeURIComponent(userId)}/debt-payoff${query}`
  );
  if (status === 404) return null;
  if (status !== 200 || !body?.data) throw failure(status, body);
  return body.data;
}

// v2+: already an object; a string (v1 server) is still parsed. Anything without factors = no breakdown.
// The object is kept as received so it can go to /ai/explain-financial-iq unchanged.
function parseBreakdown(raw: unknown): FactorBreakdown | null {
  let value: unknown = raw;
  if (typeof raw === "string") {
    try {
      value = JSON.parse(raw);
    } catch {
      return null;
    }
  }
  if (!value || typeof value !== "object") return null;
  const candidate = value as Partial<FactorBreakdown>;
  if (!candidate.factors || typeof candidate.factors !== "object") return null;
  return Array.isArray(candidate.warnings) ? (candidate as FactorBreakdown) : ({ ...candidate, warnings: [] } as FactorBreakdown);
}
