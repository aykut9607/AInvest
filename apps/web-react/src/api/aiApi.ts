import type {
  AlertsExplanationResponse,
  AskResponse,
  AssistantMode,
  ExplainRequest,
  ExplainResponse,
  PortfolioExplanationResponse,
  TrendResponse,
  WarningsResponse,
} from "../types/api";
import { authorizedRequest } from "./authorizedRequest";
import { errorFrom, type ApiResponse, type CallOptions } from "./http";
import { tx } from "../lib/i18n";
import { warningInEnglish } from "../lib/serviceText";

// AI / RAG through the gateway (/ai/**, any valid token). 10 requests a minute per user -> RateLimitError.
// Timeout 70 s (the local model may take up to 60 s). The AI service reads the user's data from the gateway itself,
// with the same token; the web app never sends amounts it was not asked for.

function expectOk<T>(response: ApiResponse<T>, fallback: string): T {
  if (response.status !== 200 || !response.body) throw errorFrom(response, fallback);
  return response.body;
}

// Coach: explains score + factor breakdown. Send the breakdown exactly as the IQ service returned it: the AI service
// checks that the factor points add up to the score (422 otherwise). Without a breakdown the template is used.
export async function explainScore(input: ExplainRequest, options: CallOptions = {}): Promise<ExplainResponse> {
  const body: ExplainRequest = input.factorBreakdown
    ? { score: input.score, segment: input.segment, factorBreakdown: input.factorBreakdown }
    : { score: input.score, segment: input.segment };
  const response = await authorizedRequest<ExplainResponse>("/ai/explain-financial-iq", { ...options, method: "POST", body });
  return expectOk(response, tx("Skor açıklaması alınamadı."));
}

export const ASSISTANT_QUESTION_MAX_LENGTH = 500;

// Assistant: answers from the user's live data. mode overrides the server default (router | tools)
export async function askAssistant(question: string, mode?: AssistantMode, options: CallOptions = {}): Promise<AskResponse> {
  const body = mode ? { question, mode } : { question };
  const response = await authorizedRequest<AskResponse>("/ai/assistant/ask", { ...options, method: "POST", body });
  return expectOk(response, tx("Asistan cevap veremedi."));
}

// rule-based alerts (no model): monthly deficit, emergency fund, installments, total debt, impatience, score drop
export async function getWarnings(options: CallOptions = {}): Promise<WarningsResponse> {
  const response = await authorizedRequest<WarningsResponse>("/ai/insights/warnings", options);
  const body = expectOk(response, tx("Uyarılar yüklenemedi."));
  return { ...body, alerts: body.alerts.map((alert) => ({ ...alert, message: warningInEnglish(alert.message) })) };
}

// explanation of the score history (/history + latest result)
export async function explainTrend(options: CallOptions = {}): Promise<TrendResponse> {
  const response = await authorizedRequest<TrendResponse>("/ai/explain-iq-trend", options);
  return expectOk(response, tx("Skor geçmişi açıklaması alınamadı."));
}

// the Coach explains the Notification Service's current warnings (the AI reads /api/notifications/{userId}/alerts
// itself with the same token); alertCount 0 = nothing to warn about, a short fixed sentence
export async function explainAlerts(options: CallOptions = {}): Promise<AlertsExplanationResponse> {
  const response = await authorizedRequest<AlertsExplanationResponse>("/ai/explain-alerts", options);
  return expectOk(response, tx("Uyarıların açıklaması alınamadı."));
}

// explanation of the portfolio proposal; source "sample" when the AI service runs with PORTFOLIO_SOURCE=sample,
// stale = the proposal is based on an older IQ than the latest one
export async function explainPortfolio(options: CallOptions = {}): Promise<PortfolioExplanationResponse> {
  const response = await authorizedRequest<PortfolioExplanationResponse>("/ai/explain-portfolio", options);
  return expectOk(response, tx("Portföy açıklaması alınamadı."));
}
