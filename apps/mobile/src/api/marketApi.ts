import { authorizedRequest } from "./authorizedRequest";
import { errorFrom, type ErrorCode } from "./http";

// 4.4 (AInvest önerisi) from the Portfolio Service's market module, through the gateway; the same calls as the web
// (apps/web-react/src/api/marketApi.ts). GET /api/portfolio/market/** needs a valid token only (the same view for
// every user); /api/portfolio/{userId}/market-plan sizes the open trades for the user's own IQ.
// Answers come in the { data, success, message } envelope. The service's "disclaimer" field is ignored on purpose.

export type MarketKind = "SCALP" | "SCALP_SWING" | "SWING";
export type MarketDirection = "LONG" | "SHORT";

// one scoring category of a trigger; rule is "Category|rule|variant"
export interface MarketCategory {
  points: number;
  frame: string;
  rule: string;
  also?: string[];
}

// a take profit or the stop that was filled
export interface MarketFill {
  zone: string;
  price: number;
  units: number;
  atTsi: string;
  pnlUsd: number;
}

// how the engine sized a trade (the live account's IQ caps the risk: 1 % at IQ 0 ... 3 % at IQ 100)
export interface MarketSizing {
  iq?: number;
  maxRiskPercent?: number;
  maxRiskUsd?: number;
  riskPercent?: number;
  // 1R: what the trade loses at its stop, USD
  riskUsd?: number;
}

// the risk of one internal setup at an IQ; the setup's name is never shown
export interface MarketSetup {
  setup: string;
  text: string;
  riskPercent: number;
  riskUsd: number;
  mostRiskPercent: number;
  mostRiskUsd: number;
}

export interface MarketTrade {
  id: string;
  // internal setup name: kept in the type, never shown
  setup?: string | null;
  sizing?: MarketSizing | null;
  asset: string;
  direction: MarketDirection;
  kind: MarketKind;
  status: "OPEN" | "PARTIAL" | "CLOSED";
  // "dd.MM.yyyy HH:mm" in Turkish time, already formatted by the service
  openedAtTsi: string;
  closedAtTsi: string | null;
  durationHours: number;
  entry: number;
  leverage: number;
  stop: number;
  stopPercent: number;
  stopNow: number;
  steps: { zone: string; price: number; units: number }[];
  unitsLeft: number;
  marginUsd: number;
  notionalUsd: number;
  balanceBefore: number;
  balanceAfter: number | null;
  takeProfits: MarketFill[];
  stopped: MarketFill | null;
  exitReason: string | null;
  pnlUsd: number;
  roiPercent: number | null;
  resultR: number | null;
  openPnlUsd: number;
  lastPrice?: number;
  maxProfit: { price?: number; percent: number; roiPercent: number };
  maxLoss: { percent: number };
  score: number;
  triggerFrame: string;
  categories: Record<string, MarketCategory>;
}

export interface MarketTradeDetail extends MarketTrade {
  confirmations?: Record<string, string[]>;
  analysis?: { trader?: string; standard?: string };
}

// a trade the engine would have opened while it was off; never touches the account
export interface MarketMissed {
  id: string;
  asset: string;
  direction: MarketDirection;
  kind: MarketKind;
  atTsi: string;
  entry: number;
  stop: number;
  leverage: number;
  wouldBe: {
    status: "OPEN" | "CLOSED";
    exitReason: string | null;
    resultR: number | null;
    roiPercent: number;
    closedAtTsi: string | null;
  };
}

// the virtual account (USD)
export interface MarketAccount {
  iqScore: number;
  maxRiskPercent?: number;
  maxRiskUsd?: number;
  pnlUsd?: number;
  startBalance: number;
  balance: number;
  openPnlUsd: number;
  equity: number;
  percent: number;
  openTrades: number;
  won: number;
  lost: number;
  closedTrades: number;
  missed: number;
}

export interface MarketGroup {
  n: number;
  won: number;
  lost: number;
  averageR: number;
}

export interface MarketPerformance {
  n: number;
  won: number;
  lost: number;
  winRate: number | null;
  averageR: number | null;
  profitFactor: number | null;
  longestLosingStreak: number | null;
  byKind: Record<string, MarketGroup>;
  byExit: Record<string, MarketGroup>;
  byRule: Record<string, MarketGroup>;
}

export interface MarketTrigger {
  direction: MarketDirection;
  price: number;
}

// the engine's newest pass over one asset
export interface MarketViewItem {
  asset: string;
  status: "NO_VIEW" | "CONFIRMED";
  scannedAt: string | null;
  scan: {
    problem: string | null;
    triggers: MarketTrigger[];
    last?: { close: number; rsi: number };
  } | null;
}

export interface MarketStats {
  n: number;
  won?: number;
  lost?: number;
  winRate?: number;
  averageR?: number;
  profitFactor?: number | null;
}

export interface MarketBacktestAccount {
  start: number;
  end: number;
  percent: number;
  maxDrawdownPercent?: number;
}

// the last year replayed with the same rules; per asset and "ALL" (one common account)
export interface MarketBacktest {
  // epoch seconds
  from: number;
  iq?: number;
  to: Record<string, number>;
  real: Record<string, { all: MarketStats; account: MarketBacktestAccount }>;
  control: Record<string, { all: MarketStats; account: MarketBacktestAccount }>;
  curve: { time: number; balance: number }[];
  // the same trades replayed at other IQs; the first row is the live account's IQ
  byIq?: { iq: number; riskPercent: number; trades: number; winRate?: number; end: number; percent: number; maxDrawdownPercent?: number }[];
  // newest first
  trades: MarketTrade[];
}

export interface MarketPlanItem extends MarketTrade {
  size: { marginPercent: number; leverage: number; notionalPercent: number; riskPercent: number };
}

export interface MarketPlan {
  iqScore: number;
  maxRiskPercent?: number;
  setups: MarketSetup[];
  items: MarketPlanItem[];
}

export interface MarketOverview {
  account: MarketAccount | null;
  view: MarketViewItem[];
  setups: MarketSetup[];
  trades: MarketTrade[];
  missed: MarketMissed[];
  performance: MarketPerformance | null;
}

export type ResearchZone = "DIP" | "TOP" | "ALL";

export interface ResearchZoneRow {
  zone: ResearchZone;
  n: number;
  newsScore: number | null;
  newsScoreP: number | null;
  newsScoreExPrice: number | null;
  newsScoreExPriceP: number | null;
  fear: number | null;
  fearP: number | null;
}

export interface ResearchPivot {
  date: string;
  zone: "DIP" | "TOP";
  price: number;
  newsScore: number | null;
  newsScoreExPrice: number | null;
  fear: number | null;
  nextMovePercent: number | null;
}

export interface ResearchForward {
  horizonDays: number;
  n: number;
  newsCorrelation: number | null;
  worstNewsReturnPercent: number | null;
  bestNewsReturnPercent: number | null;
  mostFearfulReturnPercent: number | null;
  calmestReturnPercent: number | null;
  allDaysReturnPercent: number | null;
}

export interface ResearchAsset {
  asset: string;
  name: string;
  news: string;
  gauge: string;
  gaugeNote: string;
  zigzagPercent: number;
  from: string;
  to: string;
  coveredDays: number;
  zones: ResearchZoneRow[];
  pivots: ResearchPivot[];
  forward: ResearchForward[];
  text: string[];
}

// Aykut's news and fear study; its texts are Turkish and shown as sent
export interface NewsResearch {
  title: string;
  from: string;
  to: string;
  summary: string;
  method: string[];
  assets: ResearchAsset[];
  signal: { worked: boolean; title: string; verdict: string; text: string[] };
  longTerm: {
    intro: string;
    statements: { id: string; strength: "STRONG" | "MEDIUM" | "WEAK" | "NONE" | "DESCRIPTIVE"; text: string }[];
  } | null;
  limits: string[];
}

// which load failed; the screen turns it into text (src/i18n/market.ts)
export type MarketErrorKey = "overview" | "trade" | "backtest" | "plan" | "research" | "trAssets";

// a failed market call without the service's own message (ErrorCode has no market codes)
export class MarketError extends Error {
  constructor(public what: MarketErrorKey, public status?: number) {
    super(what);
  }
}

interface Envelope<T> {
  data: T | null;
  success: boolean;
  message?: string | null;
}

const MARKET = "/api/portfolio/market";
// errorFrom needs a code; it is only used when the service sent its own message (shown as sent)
const FALLBACK_CODE: ErrorCode = "serviceDown";

// the envelope's data, or null on 404 ("nothing stored yet")
async function getData<T>(path: string, what: MarketErrorKey): Promise<T | null> {
  const { status, body } = await authorizedRequest<Envelope<T>>(path);
  if (status === 404) return null;
  if (status !== 200 || !body?.success || body.data === null || body.data === undefined) {
    const error = errorFrom(body, FALLBACK_CODE, status);
    throw error.serverMessage ? error : new MarketError(what, status);
  }
  return body.data;
}

const itemsOf = <T>(data: { items?: T[] } | null): T[] => (Array.isArray(data?.items) ? data.items : []);

// everything the 4.4 screen shows at once; empty lists (and a null account/performance) when nothing exists yet
export async function getMarketOverview(): Promise<MarketOverview> {
  const [account, view, trades, missed, performance] = await Promise.all([
    getData<MarketAccount>(`${MARKET}/account`, "overview"),
    getData<{ items: MarketViewItem[]; setups?: MarketSetup[] }>(`${MARKET}/view`, "overview"),
    getData<{ items: MarketTrade[] }>(`${MARKET}/trades?limit=200`, "overview"),
    getData<{ items: MarketMissed[] }>(`${MARKET}/missed`, "overview"),
    getData<MarketPerformance>(`${MARKET}/performance`, "overview"),
  ]);
  const setups = Array.isArray(view?.setups) ? view.setups : [];
  return { account, view: itemsOf(view), setups, trades: itemsOf(trades), missed: itemsOf(missed), performance };
}

export type TradeSource = "live" | "backtest";

// one trade with its confirmations and the two written analyses; backtest ids look like "year-12"
export function getMarketTrade(id: string, source: TradeSource): Promise<MarketTradeDetail | null> {
  const base = source === "backtest" ? `${MARKET}/backtest` : `${MARKET}/trades`;
  return getData<MarketTradeDetail>(`${base}/${encodeURIComponent(id)}`, "trade");
}

// the last year (or the last three years); null when the service has no stored backtest (404)
export async function getMarketBacktest(years: 1 | 3 = 1): Promise<MarketBacktest | null> {
  const data = await getData<MarketBacktest>(`${MARKET}/backtest?years=${years}`, "backtest");
  return data
    ? { ...data, real: data.real ?? {}, control: data.control ?? {}, to: data.to ?? {}, curve: data.curve ?? [], trades: data.trades ?? [] }
    : null;
}

// the open virtual trades sized for the user's IQ; null when the IQ (or the plan) is not there yet
export async function getMarketPlan(userId: string): Promise<MarketPlan | null> {
  const data = await getData<MarketPlan>(`/api/portfolio/${encodeURIComponent(userId)}/market-plan`, "plan");
  return data
    ? { iqScore: data.iqScore, maxRiskPercent: data.maxRiskPercent, setups: data.setups ?? [], items: data.items ?? [] }
    : null;
}

// fetched only when the user opens the study; null when the service has no stored report (404)
export async function getNewsResearch(): Promise<NewsResearch | null> {
  const data = await getData<NewsResearch>(`${MARKET}/research/news`, "research");
  return data
    ? { ...data, method: data.method ?? [], assets: data.assets ?? [], limits: data.limits ?? [], longTerm: data.longTerm ?? null }
    : null;
}

// ---- informational: returns of the assets in Turkey, before and after inflation (Portfolio screen) ----

export interface TrAssetRow {
  key: string;
  name: string;
  note: string;
  // multiples: 2 = the money doubled
  nominal: number;
  real: number;
  // lump sum only: the real result per year (0.05 = +5 % a year above inflation)
  realYearly?: number;
}

export interface TrAssetReturns {
  // "2026-11": the last month with both prices and TÜİK CPI
  asOf: string;
  years: number;
  periods: number[];
  inflation: number;
  // ranked by the real result, best first
  lumpSum: TrAssetRow[];
  monthly: TrAssetRow[];
  missing: { key: string; name: string; since: string }[];
  sources: { name: string; url?: string; items?: string[] }[];
  basket: { assets: string[]; lumpSum: { nominal: number; real: number }; monthly: { nominal: number; real: number } } | null;
}

// what 1 TL became in each asset over the last `years`; with `assets` the service adds their equal-weight basket
export async function getTrAssetReturns(years: number, assets: string[]): Promise<TrAssetReturns | null> {
  const query = `years=${years}${assets.length ? `&assets=${encodeURIComponent(assets.join(","))}` : ""}`;
  return getData<TrAssetReturns>(`${MARKET}/tr-assets?${query}`, "trAssets");
}
