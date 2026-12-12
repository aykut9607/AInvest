import type { ApiResult, AppliedRule, Segment } from "../types";
import { authorizedRequest } from "./authorizedRequest";
import { errorFrom } from "./http";

// Portfolio (gateway /api/portfolio/{userId}/**, same { data, success, message } envelope as .NET) and the Coach's
// explanation of it (/ai/explain-portfolio). The allocation and every amount are computed by the Portfolio Service;
// the app only sends the user's choice and shows the result.

export type RiskLevel = Segment;
export type PortfolioOption = "INSTITUTION" | "CUSTOM" | "STANDARD" | "AINVEST";
export type InstitutionStyle = "ZIRAAT" | "ISBANK" | "YAPIKREDI";

// GET /api/financial-iq/{userId}/latest (only the fields this screen uses)
export interface LatestIq {
  score: number;
  segment: Segment;
  createdAt: string;
  updatedAt: string;
  resultVersion?: number;
}

export interface PortfolioPreferencesBody {
  option: PortfolioOption;
  riskLevel: RiskLevel;
  institutionStyle?: InstitutionStyle;
  focusAssets?: string[];
  excludedAssets?: string[];
}

export interface PortfolioAllocation {
  asset: string;
  percent: number;
  amount: number;
  // the service's Turkish name of the asset (optional)
  label?: string;
  oneTimeAmount?: number;
}

export interface PortfolioProposal {
  proposalId: string;
  userId: string;
  createdAt: string;
  basedOn: {
    iqScore: number;
    segment: Segment;
    appliedRule: AppliedRule | null;
    iqCalculatedAt: string;
    scoringVersion: string;
    resultVersion?: number | null;
  };
  preferences: PortfolioPreferencesBody;
  risk: { chosen: RiskLevel; maxAllowed: RiskLevel };
  investable: { sharePercent: number; monthlyAmount: number; oneTimeAmount: number };
  allocations: PortfolioAllocation[];
  // e.g. EXCLUDED_ASSET_REPLACED:BTC->GOLD, RESERVE_FIRST, FOCUS:BTC, PUBLISHED_ALLOCATION:ISBANK:2026-11
  reasons: string[];
  // only INSTITUTION: where the published percentages come from
  source?: { name?: string; period?: string; url?: string } | null;
  // the service's own check that IQ's resultVersion changed after this proposal
  stale?: boolean;
}

// where the investable amounts come from (all computed by the service)
export interface InvestableBasis {
  monthlyIncome: number;
  monthlyExpenses: number;
  monthlyDebtPayment: number;
  monthlySurplus: number;
  cashReserve: number;
  investmentAmount: number;
  reserve: number;
  emergencyFund: number;
  freeCash: number;
  reserveMonths: number;
}

export interface ServiceInvestable {
  sharePercent: number;
  monthlyAmount: number;
  oneTimeAmount: number;
  basis?: InvestableBasis | null;
  // RESERVE_FIRST, NO_MONTHLY_SURPLUS, DEBT_FIRST
  reasons?: string[];
}

export interface InstitutionStyleInfo {
  code: InstitutionStyle;
  label: string;
  description: string;
  source: { name: string; period: string; url: string };
}

// GET /api/portfolio/{userId}/options
export interface PortfolioOptions {
  iqScore: number;
  segment: Segment;
  // can be below the segment (CEILING_* reasons); PUT /preferences rejects a level above it
  maxRisk: RiskLevel;
  investable: ServiceInvestable;
  options: PortfolioOption[];
  // shown but not selectable yet
  unavailableOptions: PortfolioOption[];
  institutionStyles: InstitutionStyle[];
  institutionStyleInfo: InstitutionStyleInfo[];
  assets: string[];
  assetInfo: { code: string; label: string }[];
  reasons: string[];
}

// GET /ai/explain-portfolio
export interface PortfolioExplanation {
  explanation: string;
  disclaimer?: string;
  model?: string | null;
  fallbackUsed?: boolean;
  // the proposal was computed from an older IQ than the latest one: flagged, not explained
  stale: boolean;
  source: "sample" | "service";
}

export type PortfolioErrorCode =
  | "loadIqFailed"
  | "loadOptionsFailed"
  | "loadPreferencesFailed"
  | "loadProposalFailed"
  | "saveChoiceFailed"
  | "computeFailed";

// a Portfolio call that failed with an answer; network, 429 and session errors stay ApiError (errorText)
export class PortfolioError extends Error {
  constructor(
    public code: PortfolioErrorCode,
    public status?: number,
    public serverMessage: string | null = null
  ) {
    super(serverMessage ?? code);
  }
}

function portfolioError(body: unknown, code: PortfolioErrorCode, status: number): PortfolioError {
  const message = body && typeof body === "object" ? (body as { message?: unknown }).message : undefined;
  return new PortfolioError(code, status, typeof message === "string" && message.length > 0 ? message : null);
}

const base = (userId: string) => `/api/portfolio/${encodeURIComponent(userId)}`;

// null when the user has no IQ result yet (404)
export async function getLatestIq(userId: string): Promise<LatestIq | null> {
  const { status, body } = await authorizedRequest<ApiResult<LatestIq>>(
    `/api/financial-iq/${encodeURIComponent(userId)}/latest`
  );
  if (status === 404) return null;
  if (status !== 200 || !body?.data) throw portfolioError(body, "loadIqFailed", status);
  return body.data;
}

export async function getPortfolioOptions(userId: string): Promise<PortfolioOptions> {
  const { status, body } = await authorizedRequest<ApiResult<PortfolioOptions>>(`${base(userId)}/options`);
  if (status !== 200 || !body?.data) throw portfolioError(body, "loadOptionsFailed", status);
  return body.data;
}

// the choice saved at the service, raw (parsed like any stored value); null when nothing is saved yet (404)
export async function getSavedPreferences(userId: string): Promise<unknown> {
  const { status, body } = await authorizedRequest<ApiResult<unknown>>(`${base(userId)}/preferences`);
  if (status === 404) return null;
  if (status !== 200) throw portfolioError(body, "loadPreferencesFailed", status);
  return body?.data ?? null;
}

// null when the user has no proposal yet (404)
export async function getPortfolioProposal(userId: string): Promise<PortfolioProposal | null> {
  const { status, body } = await authorizedRequest<ApiResult<PortfolioProposal> | PortfolioProposal>(
    `${base(userId)}/latest`
  );
  if (status === 404) return null;
  const proposal = body && "proposalId" in body ? body : (body as ApiResult<PortfolioProposal> | null)?.data;
  if (status !== 200 || !proposal) throw portfolioError(body, "loadProposalFailed", status);
  return proposal;
}

export interface PortfolioChoice {
  option: PortfolioOption;
  riskLevel: RiskLevel;
  institutionStyle: InstitutionStyle | null;
  focusAssets: string[];
  excludedAssets: string[];
}

// the service refuses fields that do not belong to the chosen option, so only the option's own fields are sent
export function choiceBody(choice: PortfolioChoice): PortfolioPreferencesBody {
  const body: PortfolioPreferencesBody = { option: choice.option, riskLevel: choice.riskLevel };
  if (choice.option === "INSTITUTION" && choice.institutionStyle) body.institutionStyle = choice.institutionStyle;
  if (choice.option === "CUSTOM") body.focusAssets = choice.focusAssets;
  if (choice.option === "CUSTOM" || choice.option === "STANDARD") body.excludedAssets = choice.excludedAssets;
  return body;
}

// stores the choice (PUT preferences), then lets the service compute a new proposal (POST proposal)
export async function computePortfolioProposal(userId: string, choice: PortfolioChoice): Promise<PortfolioProposal> {
  const saved = await authorizedRequest<ApiResult<unknown>>(`${base(userId)}/preferences`, {
    method: "PUT",
    body: choiceBody(choice),
  });
  if (saved.status !== 200) throw portfolioError(saved.body, "saveChoiceFailed", saved.status);

  const created = await authorizedRequest<ApiResult<PortfolioProposal>>(`${base(userId)}/proposal`, {
    method: "POST",
    body: {},
  });
  if (created.status !== 200 || !created.body?.data) throw portfolioError(created.body, "computeFailed", created.status);
  return created.body.data;
}

// The Coach explains the latest proposal; the AI service reads it from the Portfolio Service itself.
// authorizedRequest gives /ai/** the long AI timeout.
export async function explainPortfolio(): Promise<PortfolioExplanation> {
  const { status, body } = await authorizedRequest<PortfolioExplanation>("/ai/explain-portfolio");
  if (status !== 200 || !body?.explanation) throw errorFrom(body, "explainFailed", status);
  return body;
}
