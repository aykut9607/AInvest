import { authorizedRequest } from "./authorizedRequest";
import { errorFrom } from "./http";

// the AI service caps a question at this length (same limit as the web app)
export const ASSISTANT_QUESTION_MAX_LENGTH = 500;

// why the deterministic template was shown instead of the model's text (ai-rag-service schemas/common.py)
export type FallbackReason =
  | "NO_BREAKDOWN"
  | "NO_DATA"
  | "DATA_UNAVAILABLE"
  | "LLM_UNAVAILABLE"
  | "EMPTY_OUTPUT"
  | "WRONG_LANGUAGE"
  | "UNVERIFIED_NUMBERS"
  | "BLOCKED_INPUT"
  | "UNSUPPORTED"
  | "UNSAFE_ADVICE";

export interface AskResponse {
  // Turkish text, shown as sent whatever the UI language
  answer: string;
  // what the answer is about: the intents the router picked or the tools the model called
  intents: string[];
  mode: "router" | "tools";
  model: string | null;
  numbersVerified: boolean;
  fallbackUsed: boolean;
  fallbackReason: FallbackReason | null;
}

// POST /ai/assistant/ask: answers from the user's live data, read by the AI service through the gateway.
// The mode is left to the server default (router); a 429 arrives as ApiError("tooManyRequests") from authorizedRequest.
export async function askAssistant(question: string): Promise<AskResponse> {
  const { status, body } = await authorizedRequest<AskResponse>("/ai/assistant/ask", {
    method: "POST",
    body: { question },
  });

  if (status !== 200 || !body?.answer) {
    throw errorFrom(body, "explainFailed", status);
  }
  return { ...body, intents: Array.isArray(body.intents) ? body.intents : [] };
}
