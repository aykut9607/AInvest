import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { AI_REQUEST_TIMEOUT_MS } from "../config";
import { empty, json, makeJwt, MemoryStorage, mockFetch } from "../test/helpers";
import { explainAlerts } from "./aiApi";
import { ApiError, RateLimitError, timeoutFor } from "./http";
import { getLatestIq } from "./iqApi";
import { clearSession, setSession } from "./session";

const USER_ID = "4f9b2a51-6d0e-4c3b-9f3c-1a2b3c4d5e6f";
const ACCESS = makeJwt({ sub: USER_ID, email: "demo.medium@ainvest.local" });

const ALERTS_ANSWER = {
  explanation: "Kira ödemen 3 gün sonra; nakdin yetiyor.",
  disclaimer: "",
  persona: "coach",
  model: "gemma3:4b",
  numbersVerified: true,
  fallbackUsed: false,
  fallbackReason: null,
  alertCount: 2,
};

beforeEach(() => {
  vi.stubGlobal("sessionStorage", new MemoryStorage());
  setSession({ accessToken: ACCESS, refreshToken: "refresh-1", userId: USER_ID, email: "demo.medium@ainvest.local" });
});

afterEach(() => {
  clearSession();
  vi.unstubAllGlobals();
});

describe("explainAlerts", () => {
  it("asks GET /ai/explain-alerts with the user's token and sends nothing else", async () => {
    const { calls } = mockFetch(() => json(200, ALERTS_ANSWER));

    const answer = await explainAlerts();

    expect(calls).toHaveLength(1);
    expect(calls[0].method).toBe("GET");
    expect(calls[0].url).toMatch(/\/ai\/explain-alerts$/);
    expect(calls[0].headers.Authorization).toBe(`Bearer ${ACCESS}`);
    expect(calls[0].headers["X-User-Id"]).toBeUndefined();
    expect(calls[0].body).toBeUndefined();
    expect(answer.alertCount).toBe(2);
    expect(answer.numbersVerified).toBe(true);
  });

  it("gets the AI timeout (70 s), not the default 10 s", () => {
    expect(timeoutFor("/ai/explain-alerts")).toBe(AI_REQUEST_TIMEOUT_MS);
  });

  it("passes the 429 countdown on", async () => {
    mockFetch(() => empty(429, { "Retry-After": "17" }));

    const error = await explainAlerts().catch((e: unknown) => e);

    expect(error).toBeInstanceOf(RateLimitError);
    expect((error as RateLimitError).retryAfterSeconds).toBe(17);
  });

  it("turns any other failure into an ApiError", async () => {
    mockFetch(() => json(502, { detail: "Notification Service unavailable" }));

    await expect(explainAlerts()).rejects.toBeInstanceOf(ApiError);
  });
});

describe("getLatestIq and the optional saga fields", () => {
  const latest = {
    id: "r-1",
    userId: USER_ID,
    score: 62,
    segment: "MEDIUM",
    factorBreakdown: { version: "v3", factors: { SavingsRate: 30 }, warnings: [], appliedRule: null },
    createdAt: "2026-12-08T10:00:00Z",
    updatedAt: "2026-12-08T10:00:00Z",
    resultVersion: 9001,
  };

  it("passes aiStatus and aiExplanation through when the IQ service sends them", async () => {
    mockFetch(() => json(200, { data: { ...latest, aiStatus: "COMPLETE", aiExplanation: "Hazır." }, success: true, message: "" }));

    const result = await getLatestIq();

    expect(result?.aiStatus).toBe("COMPLETE");
    expect(result?.aiExplanation).toBe("Hazır.");
  });

  it("works unchanged without them", async () => {
    mockFetch(() => json(200, { data: latest, success: true, message: "" }));

    const result = await getLatestIq();

    expect(result?.score).toBe(62);
    expect(result?.aiStatus).toBeUndefined();
  });
});
