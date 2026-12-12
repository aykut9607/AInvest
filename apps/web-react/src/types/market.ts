// 4.4 (AInvest önerisi): what the Portfolio Service's market module sends through the gateway
// (GET /api/portfolio/market/** and /api/portfolio/{userId}/market-plan; services/portfolio-service/api/routers/market.py).
// The service also sends a "disclaimer" string; the web UI does not show it (product decision, 25 Nov).

export type MarketKind = "SCALP" | "SCALP_SWING" | "SWING";
export type MarketDirection = "LONG" | "SHORT";

// one scoring category of a trigger (Fibonacci, Elliott, SFP, ...): its points and the rule that gave them
export interface MarketCategory {
  points: number;
  frame: string;
  // "Category|rule|variant"
  rule: string;
  // other time frames that support the same category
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

// how the engine sized a trade when it opened it (the live account's IQ caps the risk: 1 % at IQ 0 ... 3 % at IQ 100)
export interface MarketSizing {
  iq?: number;
  maxRiskPercent?: number;
  maxRiskUsd?: number;
  riskPercent?: number;
  // 1R: what the trade loses at its stop, USD
  riskUsd?: number;
}

// one setup of the algorithm with its risk at an IQ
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
  // the algorithm's setup (v1, H, HL, M2 golden, M1 Pazartesi); missing on older trades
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
  trigger?: string[];
  categories: Record<string, MarketCategory>;
}

export interface MarketTradeDetail extends MarketTrade {
  // time frame -> "Category|rule|variant" tags (the backtest detail may leave it out)
  confirmations?: Record<string, string[]>;
  analysis?: { trader?: string; standard?: string };
}

// a trade the engine would have opened while it was off; never touches the account
export interface MarketMissed {
  id: string;
  setup?: string | null;
  asset: string;
  direction: MarketDirection;
  kind: MarketKind;
  atTsi: string;
  notedAtTsi: string;
  entry: number;
  stop: number;
  stopPercent: number;
  leverage: number;
  score: number;
  triggerFrame: string;
  categories: Record<string, MarketCategory>;
  wouldBe: {
    status: "OPEN" | "CLOSED";
    exitReason: string | null;
    resultR: number | null;
    roiPercent: number;
    maxProfitRoi: number;
    closedAtTsi: string | null;
  };
}

// the virtual account (USD); every trade is opened from the current balance
export interface MarketAccount {
  iqScore: number;
  // the most one trade may lose at this IQ (1R ceiling)
  maxRiskPercent?: number;
  maxRiskUsd?: number;
  // equity - start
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
  time: number;
  setup?: string;
  direction: MarketDirection;
  triggerFrame: string;
  price: number;
  score: number;
  // null: the score did not reach any kind's limit
  kind: MarketKind | null;
  categories: Record<string, MarketCategory>;
  noPlan?: string;
}

// the engine's current view of one asset (BTC, GOLD, SPX)
export interface MarketViewItem {
  asset: string;
  status: "NO_VIEW" | "CONFIRMED";
  scannedAt: string | null;
  scan: {
    problem: string | null;
    dataUntil: number;
    triggers: MarketTrigger[];
    last?: { close: number; rsi: number };
  } | null;
  // the older score table (before the 5 Dec 2026 algorithm); not sent any more
  weights?: Record<string, number>;
  limits?: Record<MarketKind, number>;
}

export interface MarketStats {
  n: number;
  won?: number;
  lost?: number;
  winRate?: number;
  averageR?: number;
  profitFactor?: number | null;
  longestLosingStreak?: number;
  medianHours?: number;
}

export interface MarketBacktestAccount {
  start: number;
  end: number;
  percent: number;
  maxDrawdownPercent?: number;
}

// the last year played again with the same rules: each asset alone, all three from one account ("ALL"),
// and the same run with shuffled entries as the control
export interface MarketBacktest {
  // epoch seconds
  from: number;
  // the IQ the replay was sized with (the live account's)
  iq?: number;
  to: Record<string, number>;
  // per asset; the live algorithm's file also has "setup v1", "setup H", ... next to "all"
  real: Record<string, { all: MarketStats; account: MarketBacktestAccount } & Record<string, MarketStats | MarketBacktestAccount>>;
  control: Record<string, { all: MarketStats; account: MarketBacktestAccount }>;
  // the common account after every closed trade
  curve: { time: number; balance: number }[];
  // the same trades replayed at other IQs (the stake per trade grows with the IQ); the first row is the live account's IQ
  byIq?: MarketBacktestByIq[];
  // newest first
  trades: MarketTrade[];
}

// the open virtual trades sized for this user's IQ
export interface MarketPlanItem extends MarketTrade {
  size: { marginPercent: number; leverage: number; notionalPercent: number; riskPercent: number };
}

export interface MarketPlan {
  iqScore: number;
  maxRiskPercent?: number;
  // the setups' risk at this user's IQ on a 1,000 USD account
  setups?: MarketSetup[];
  items: MarketPlanItem[];
}

export interface MarketOverview {
  account: MarketAccount | null;
  view: MarketViewItem[];
  // the setups with their risk at the live account's IQ
  setups: MarketSetup[];
  trades: MarketTrade[];
  missed: MarketMissed[];
  performance: MarketPerformance | null;
}

// Aykut's news and fear research (GET /api/portfolio/market/research/news); every number comes from the service's reports.
export type ResearchZone = "DIP" | "TOP" | "ALL";

export interface ResearchZoneRow {
  zone: ResearchZone;
  n: number;
  // (positive − negative) / (positive + negative), −1 … +1; p = share of random days at least as extreme (null for ALL)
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
  newsCorrelationExPrice: number | null;
  contrarianP: number | null;
  worstNewsReturnPercent: number | null;
  bestNewsReturnPercent: number | null;
  fearCorrelation: number | null;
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
  // Fear & Greed: low = fear; VIX: high = fear
  fearIsLow: boolean;
  zigzagPercent: number;
  from: string;
  to: string;
  coveredDays: number;
  zones: ResearchZoneRow[];
  pivots: ResearchPivot[];
  forward: ResearchForward[];
  text: string[];
}

export interface NewsResearch {
  title: string;
  asOf: string;
  from: string;
  to: string;
  months: number;
  summary: string;
  method: string[];
  assets: ResearchAsset[];
  signal: { worked: boolean; title: string; verdict: string; text: string[] };
  longTerm: {
    generated: string | null;
    newsPeriod: string | null;
    intro: string;
    statements: { id: string; strength: "STRONG" | "MEDIUM" | "WEAK" | "NONE" | "DESCRIPTIVE"; text: string }[];
  } | null;
  limits: string[];
}

export interface MarketBacktestByIq {
  iq: number;
  // the most one trade may lose at its stop, % of the account
  riskPercent: number;
  trades: number;
  winRate?: number;
  end: number;
  percent: number;
  maxDrawdownPercent?: number;
}

// GET /api/portfolio/market/tr-assets: what 1 TL became in each asset, before and after inflation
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
  // prices rose this many times over the period
  inflation: number;
  // ranked by the real result, best first
  lumpSum: TrAssetRow[];
  monthly: TrAssetRow[];
  // assets whose history is shorter than the period
  missing: { key: string; name: string; since: string }[];
  sources: { name: string; url?: string; items?: string[] }[];
  // the equal-weight basket of the chosen assets
  basket: { assets: string[]; lumpSum: { nominal: number; real: number }; monthly: { nominal: number; real: number } } | null;
}
