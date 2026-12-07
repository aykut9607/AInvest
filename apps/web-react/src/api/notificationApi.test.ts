import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { empty, json, makeJwt, MemoryStorage, mockFetch } from "../test/helpers";
import { ApiError } from "./http";
import { deleteSpending, getAlerts, getInbox, markAllRead, onInboxChanged, recordSpending } from "./notificationApi";
import { clearSession, setSession } from "./session";

const USER_ID = "4f9b2a51-6d0e-4c3b-9f3c-1a2b3c4d5e6f";
const ACCESS = makeJwt({ sub: USER_ID, email: "demo.medium@ainvest.local" });

const SUMMARY = {
  today: "2026-12-07",
  cashAsOf: "2026-12-01",
  cashNow: 10000,
  monthlyIncome: 30000,
  incomeDay: 1,
  fixedMonthly: 20000,
  plannedMonthlySpending: 5000,
  spendingLast30Days: 0,
  monthSpent: 0,
  monthlyLimit: 5000,
  limitSource: "PROFILE",
  newCount: 1,
  alerts: [],
};

let changes = 0;
let unsubscribe: (() => void) | null = null;

beforeEach(() => {
  vi.stubGlobal("sessionStorage", new MemoryStorage());
  setSession({ accessToken: ACCESS, refreshToken: "refresh-1", userId: USER_ID, email: "demo.medium@ainvest.local" });
  changes = 0;
  unsubscribe = onInboxChanged(() => {
    changes += 1;
  });
});

afterEach(() => {
  unsubscribe?.();
  clearSession();
  vi.unstubAllGlobals();
});

describe("notificationApi", () => {
  it("reads the warnings of the signed-in user through the gateway and announces new ones", async () => {
    const { calls } = mockFetch(() => json(200, SUMMARY));

    const summary = await getAlerts();

    expect(calls[0].url).toMatch(new RegExp(`/api/notifications/${USER_ID}/alerts$`));
    expect(calls[0].headers.Authorization).toBe(`Bearer ${ACCESS}`);
    expect(summary?.cashNow).toBe(10000);
    expect(changes).toBe(1);
  });

  it("treats a missing profile (404) as nothing to forecast", async () => {
    mockFetch(() => json(404, { message: "Profile not found." }));

    expect(await getAlerts()).toBeNull();
    expect(changes).toBe(0);
  });

  it("posts a spending without an empty note and expects 201", async () => {
    const { calls } = mockFetch(() =>
      json(201, {
        spending: { id: 7, amount: 2500, category: "SHOPPING", note: null, spentOn: "2026-12-07", createdAt: "2026-12-07T10:00:00Z" },
        alertsAvailable: true,
        newAlerts: [],
      })
    );

    const recorded = await recordSpending({ amount: 2500, category: "SHOPPING", note: "   ", spentOn: "2026-12-07" });

    expect(calls[0].method).toBe("POST");
    expect(calls[0].url).toMatch(/\/spending$/);
    expect(calls[0].body).toEqual({ amount: 2500, category: "SHOPPING", spentOn: "2026-12-07" });
    expect(recorded.spending.id).toBe(7);
    expect(changes).toBe(1);
  });

  it("turns a refused spending into an ApiError with the service's message", async () => {
    mockFetch(() => json(400, { message: "Amount must be greater than 0." }));

    await expect(recordSpending({ amount: 0, category: "OTHER" })).rejects.toBeInstanceOf(ApiError);
    expect(changes).toBe(0);
  });

  it("asks for unread items only and marks everything read", async () => {
    const { calls } = mockFetch((call) =>
      call.url.endsWith("/read-all") ? json(200, { updated: 3 }) : json(200, { unreadCount: 3, items: [] })
    );

    expect((await getInbox(true, 1)).unreadCount).toBe(3);
    expect(calls[0].url).toMatch(/\/inbox\?unreadOnly=true&limit=1$/);
    expect(await markAllRead()).toBe(3);
    expect(calls[1].method).toBe("POST");
    expect(changes).toBe(1);
  });

  it("deletes a spending (204)", async () => {
    const { calls } = mockFetch(() => empty(204));

    await deleteSpending(7);

    expect(calls[0].method).toBe("DELETE");
    expect(calls[0].url).toMatch(/\/spending\/7$/);
  });
});
