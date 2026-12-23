import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { json, makeJwt, MemoryStorage, mockFetch } from "../test/helpers";
import { updateCashReserve } from "./financeApi";
import { clearSession, setSession } from "./session";

const USER_ID = "4f9b2a51-6d0e-4c3b-9f3c-1a2b3c4d5e6f";
const ACCESS = makeJwt({ sub: USER_ID, email: "demo.medium@ainvest.local" });

const PROFILE = {
  id: "p1",
  userId: USER_ID,
  monthlyIncome: 60000.5,
  monthlyExpenses: 25000,
  monthlyDebtPayment: 8000,
  totalDebt: 90000,
  cashReserve: 100000,
  investmentAmount: 40000,
  riskPreference: "MEDIUM",
  impatienceLevel: 2,
  billsOnTime: "ALWAYS",
  minimumPaymentMonths: null,
  latePayments: null,
  incomeDay: 15,
  monthlyPayments: [{ category: "RENT", name: "Ev", amount: 15000, dueDay: 1 }],
  createdAt: "2026-12-01T09:00:00Z",
  updatedAt: "2026-12-01T09:00:00Z",
};

beforeEach(() => {
  vi.stubGlobal("sessionStorage", new MemoryStorage());
  setSession({ accessToken: ACCESS, refreshToken: "refresh-1", userId: USER_ID, email: "demo.medium@ainvest.local" });
});

afterEach(() => {
  clearSession();
  vi.unstubAllGlobals();
});

describe("updateCashReserve", () => {
  it("changes only the cash and sends every other saved field back (PUT replaces the whole profile)", async () => {
    const { calls } = mockFetch((call) => (call.method === "GET" ? json(200, { success: true, data: PROFILE }) : json(200, { success: true, data: null })));

    await updateCashReserve(65000);

    expect(calls.map((call) => call.method)).toEqual(["GET", "PUT"]);
    expect(calls[1].url).toMatch(new RegExp(`/api/Profiles/${USER_ID}$`));
    expect(calls[1].body).toEqual({
      monthlyIncome: 60000.5,
      monthlyExpenses: 25000,
      monthlyDebtPayment: 8000,
      totalDebt: 90000,
      cashReserve: 65000,
      investmentAmount: 40000,
      riskPreference: "MEDIUM",
      impatienceLevel: 2,
      billsOnTime: "ALWAYS",
      incomeDay: 15,
      monthlyPayments: PROFILE.monthlyPayments,
    });
  });

  it("writes nothing when the profile cannot be read", async () => {
    const missing = mockFetch(() => json(404, { success: false, message: "Profile not found." }));
    await expect(updateCashReserve(1)).rejects.toThrow("Önce finansal profilini doldur.");
    expect(missing.calls.map((call) => call.method)).toEqual(["GET"]);

    const failing = mockFetch(() => json(500, { message: "boom" }));
    await expect(updateCashReserve(1)).rejects.toThrow();
    expect(failing.calls.some((call) => call.method === "PUT")).toBe(false);
  });
});
