// Display and choice helpers for the Portfolio screen. Nothing here computes an allocation or an amount: those come
// from the Portfolio Service and are only shown (CLAUDE.md 8.4).
import type {
  InstitutionStyle,
  LatestIq,
  PortfolioAllocation,
  PortfolioChoice,
  PortfolioOption,
  PortfolioProposal,
  RiskLevel,
} from "../../api/portfolioApi";
import type { PortfolioStrings } from "../../i18n/portfolio";
import type { Segment } from "../../types";

export const RISK_LEVELS: RiskLevel[] = ["LOW", "MEDIUM", "HIGH"];
export const OPTIONS: PortfolioOption[] = ["INSTITUTION", "CUSTOM", "STANDARD", "AINVEST"];
export const INSTITUTION_STYLES: InstitutionStyle[] = ["YAPIKREDI", "ISBANK", "ZIRAAT"];
// 4.2 focus areas and the 4.3 basket: the Portfolio Service's assets (services/baskets.py ASSETS)
export const FOCUS_ASSETS = ["TRY_DEPOSIT", "GOLD", "EUR", "SPX", "NVDA", "BIST", "BTC"];
export const STANDARD_BASKET = ["TRY_DEPOSIT", "GOLD", "EUR", "SPX", "NVDA", "BIST", "BTC"];

export const riskRank = (level: RiskLevel) => RISK_LEVELS.indexOf(level);

// the highest level the IQ segment allows; an unknown segment allows only LOW
export function maxRiskForSegment(segment: Segment | null | undefined): RiskLevel {
  return segment && RISK_LEVELS.includes(segment) ? segment : "LOW";
}

export function isRiskAllowed(level: RiskLevel, ceiling: RiskLevel): boolean {
  return riskRank(level) !== -1 && riskRank(level) <= riskRank(ceiling);
}

// a saved choice above today's ceiling (the score went down since) is shown as the ceiling
export function clampRisk(level: RiskLevel | null, ceiling: RiskLevel): RiskLevel | null {
  if (level === null || riskRank(level) === -1) return null;
  return isRiskAllowed(level, ceiling) ? level : ceiling;
}

export interface Preferences {
  option: PortfolioOption | null;
  riskLevel: RiskLevel | null;
  institutionStyle: InstitutionStyle | null;
  focusAssets: string[];
  excludedAssets: string[];
}

export const EMPTY_PREFERENCES: Preferences = {
  option: null,
  riskLevel: null,
  institutionStyle: null,
  focusAssets: [],
  excludedAssets: [],
};

function assetList(value: unknown, allowed: string[]): string[] {
  if (!Array.isArray(value)) return [];
  return [...new Set(value.filter((v): v is string => typeof v === "string" && allowed.includes(v)))];
}

// the choice saved at the service; anything unreadable or unknown counts as not chosen
export function parsePreferences(value: unknown): Preferences {
  if (!value || typeof value !== "object") return EMPTY_PREFERENCES;
  const v = value as Record<string, unknown>;
  return {
    option: OPTIONS.includes(v.option as PortfolioOption) ? (v.option as PortfolioOption) : null,
    riskLevel: RISK_LEVELS.includes(v.riskLevel as RiskLevel) ? (v.riskLevel as RiskLevel) : null,
    institutionStyle: INSTITUTION_STYLES.includes(v.institutionStyle as InstitutionStyle)
      ? (v.institutionStyle as InstitutionStyle)
      : null,
    focusAssets: assetList(v.focusAssets, FOCUS_ASSETS),
    excludedAssets: assetList(v.excludedAssets, STANDARD_BASKET),
  };
}

export function toggleAsset(list: string[], asset: string): string[] {
  return list.includes(asset) ? list.filter((a) => a !== asset) : [...list, asset];
}

// what is still missing before the choice is complete; [] when complete
export function missingChoices(preferences: Preferences, p: PortfolioStrings): string[] {
  const missing: string[] = [];
  if (!preferences.option) missing.push(p.missingOption);
  if (preferences.option === "INSTITUTION" && !preferences.institutionStyle) missing.push(p.missingStyle);
  if (preferences.option === "CUSTOM" && preferences.focusAssets.length === 0) missing.push(p.missingFocus);
  if (!preferences.riskLevel) missing.push(p.missingRisk);
  return missing;
}

// a complete choice ready to send, or null
export function toChoice(preferences: Preferences): PortfolioChoice | null {
  const { option, riskLevel } = preferences;
  if (!option || !riskLevel) return null;
  if (option === "INSTITUTION" && !preferences.institutionStyle) return null;
  if (option === "CUSTOM" && preferences.focusAssets.length === 0) return null;
  return { ...preferences, option, riskLevel };
}

function time(value: string | undefined | null): number | null {
  if (!value) return null;
  const ms = new Date(value).getTime();
  return Number.isNaN(ms) ? null : ms;
}

// Same rule as the web and the AI service: the service's own `stale` wins; otherwise the proposal is stale when the
// latest IQ was calculated after the one it is based on, or has a different score.
export function isProposalStale(proposal: PortfolioProposal, latest: LatestIq | null): boolean {
  if (typeof proposal.stale === "boolean") return proposal.stale;
  if (!latest) return false;
  const based = time(proposal.basedOn.iqCalculatedAt);
  const latestAt = time(latest.updatedAt) ?? time(latest.createdAt);
  if (based !== null && latestAt !== null && latestAt > based) return true;
  return latest.score !== proposal.basedOn.iqScore;
}

// the asset's name: in Turkish the service's own label first, in English this app's text first
export function assetName(p: PortfolioStrings, asset: string, serviceLabel?: string): string {
  const own = p.asset(asset);
  if (p.useServiceAssetLabel && serviceLabel) return serviceLabel;
  return own !== asset ? own : (serviceLabel ?? asset);
}

// ---- allocation bar --------------------------------------------------------------------------------------------

// categorical colours in fixed order; past 8 parts the tail folds into "Other"
export const CHART_COLORS = ["#1E3A5F", "#2E86AB", "#E9A23B", "#3BB273", "#C0392B", "#7E57C2", "#16A085", "#8D6E63"];
export const OTHER_COLOR = "#A9B2BF";

export interface AllocationPart {
  key: string;
  label: string;
  percent: number;
  color: string;
}

// parts for the stacked bar in the service's order; 0 % parts draw nothing, the list below keeps every row
export function allocationParts(allocations: PortfolioAllocation[], p: PortfolioStrings): AllocationPart[] {
  const visible = allocations.filter((a) => Number.isFinite(a.percent) && a.percent > 0);
  const max = CHART_COLORS.length;
  const head = visible.length > max ? visible.slice(0, max - 1) : visible;
  const tail = visible.length > max ? visible.slice(max - 1) : [];
  const parts: AllocationPart[] = head.map((a, index) => ({
    key: a.asset,
    label: assetName(p, a.asset, a.label),
    percent: a.percent,
    color: CHART_COLORS[index],
  }));
  if (tail.length > 0) {
    parts.push({ key: "__other", label: p.other, percent: tail.reduce((sum, a) => sum + a.percent, 0), color: OTHER_COLOR });
  }
  return parts;
}

export function swatchFor(parts: AllocationPart[], asset: string): string {
  return parts.find((part) => part.key === asset)?.color ?? OTHER_COLOR;
}

// only http(s) links from the service are opened
export function safeUrl(url: string | null | undefined): string | null {
  return url && /^https?:\/\//i.test(url) ? url : null;
}
