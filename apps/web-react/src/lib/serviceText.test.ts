import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { MarketTradeDetail } from "../types/market";
import type { NotificationAlert } from "../types/notification";
import { EN } from "./en";
import { EN_SERVICES } from "./enServices";
import { alertInEnglish, inEnglish, tradeStory, warningInEnglish } from "./serviceText";

const TODAY = "2026-12-29";

function alert(type: NotificationAlert["type"], facts: Record<string, unknown>): NotificationAlert {
  return { type, severity: "INFO", title: "Türkçe başlık", message: "Türkçe metin", eventDate: null, dedupeKey: "k", facts };
}

const RENT = alert("PAYMENT_DUE", {
  label: "Kira",
  category: "RENT",
  dueDate: "2027-01-01",
  daysLeft: 3,
  amount: 20000,
  estimatedBalanceBefore: 15000,
  covered: false,
  missing: 5000,
});

const TRADE = {
  id: "t1",
  asset: "BTC",
  direction: "SHORT",
  kind: "SCALP_SWING",
  status: "CLOSED",
  openedAtTsi: "12.12.2026 07:00",
  entry: 92234.3,
  leverage: 43,
  stop: 94338.8,
  stopPercent: 2.282,
  stopNow: 94338.8,
  unitsLeft: 0,
  marginUsd: 16.22,
  takeProfits: [{ zone: "TP_1.5R", price: 89077.55, units: 30, atTsi: "", pnlUsd: 7.05 }],
  stopped: { zone: "ENTRY_STOP", price: 92234.3, units: 70, atTsi: "", pnlUsd: -0.27 },
  exitReason: "ENTRY_STOP",
  pnlUsd: 6.21,
  roiPercent: 39.5,
  resultR: 0.4,
  openPnlUsd: 0,
  maxProfit: { percent: 3.32, roiPercent: 162.5 },
  maxLoss: { percent: -0.13 },
  score: 100,
  triggerFrame: "1h",
  trigger: ["Uyumsuzluk|RSI ve CVD uyumsuzluğu|"],
  categories: { Uyumsuzluk: { points: 100, frame: "1h", rule: "Uyumsuzluk|RSI ve CVD uyumsuzluğu|" } },
  confirmations: { "1h": ["RSI 58.3"] },
  analysis: { trader: "Türkçe trader metni", standard: "Türkçe standart metin" },
} as unknown as MarketTradeDetail;

const TURKISH_LETTER = /[çğışöüÇĞİŞÖÜ]/;

describe("service texts in Turkish (default)", () => {
  it("are left exactly as the service wrote them", () => {
    expect(alertInEnglish(RENT, TODAY)).toBe(RENT);
    expect(warningInEnglish("Gelirinin %45 kadarı taksite gidiyor; %36 üstü yüksek kabul edilir.")).toContain("%45");
    expect(tradeStory(TRADE, "standard")).toBe("Türkçe standart metin");
    const data = { name: "Gram altın" };
    expect(inEnglish(data)).toBe(data);
  });
});

describe("service texts in English", () => {
  let service: typeof import("./serviceText");

  // the language is read when the module loads
  beforeEach(async () => {
    vi.stubGlobal("window", { localStorage: { getItem: () => "en" } });
    vi.resetModules();
    service = await import("./serviceText");
  });
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.resetModules();
  });

  it("writes a payment reminder from its facts", () => {
    expect(service.alertInEnglish(RENT, TODAY)).toMatchObject({
      title: "Upcoming payment: Rent",
      message: "In 3 days (1 January 2027) you have a payment: Rent, 20,000 TL. At this pace your estimated cash that day will be 15,000 TL; you will be 5,000 TL short.",
      severity: "INFO",
    });
  });

  it("keeps the name the user gave to a payment", () => {
    const own = alert("PAYMENT_DUE", { ...RENT.facts, label: "Ev kirası", daysLeft: 0, covered: true });
    expect(service.alertInEnglish(own, TODAY)).toMatchObject({ title: "Payment day today: Ev kirası", message: "Today you have a payment: Ev kirası, 20,000 TL." });
  });

  it("writes the shortfall with and without overspending", () => {
    const facts = {
      kind: "PAYMENT",
      label: "Kira",
      category: "RENT",
      date: "2027-01-15",
      daysLeft: 17,
      amount: 20000,
      missing: 5000,
      cashNow: 15000,
      monthlyIncome: 30000,
      spendingLast30Days: 12000,
      plannedMonthlySpending: 9000,
      overspending: false,
      planAlsoShort: true,
      planShortfallDate: "2027-01-15",
    };
    expect(service.alertInEnglish(alert("SHORTFALL_RISK", facts), TODAY).message).toBe(
      "With your planned payments and spending, you may not be able to cover this payment in 17 days (15 January 2027): Rent, 20,000 TL. You would be 5,000 TL short. Your estimated cash is 15,000 TL now and your monthly income is 30,000 TL.",
    );
    const pace = service.alertInEnglish(alert("SHORTFALL_RISK", { ...facts, overspending: true, planAlsoShort: false, planShortfallDate: null }), TODAY);
    expect(pace.title).toBe("Payment at risk at this pace: Rent");
    expect(pace.message).toContain("You spent 12,000 TL in the last 30 days; your plan is 9,000 TL a month.");
    expect(pace.message).toContain("this gap does not appear");
    const cash = service.alertInEnglish(alert("SHORTFALL_RISK", { ...facts, kind: "CASH_OUT", label: null, category: null, amount: null, missing: null, daysLeft: 61 }), TODAY);
    expect(cash).toMatchObject({ title: "Your cash runs out with your plan" });
    expect(cash.message).toContain("your cash may run out in about 2 months (15 January 2027)");
  });

  it("writes the other notifications", () => {
    const write = (type: NotificationAlert["type"], facts: Record<string, unknown>) => service.alertInEnglish(alert(type, facts), TODAY).message;
    expect(write("MONTHLY_DEFICIT", { monthlyOutflow: 32000, monthlyIncome: 30000, monthlyGap: 2000 })).toContain("about 2,000 TL short every month");
    const budget = { monthSpent: 11000, monthlyLimit: 10000, limitSource: "SETTINGS", daysLeftInMonth: 1 };
    expect(write("BUDGET_EXCEEDED", budget)).toContain("You are 1,000 TL over the limit and there is 1 day left in the month.");
    expect(write("BUDGET_NEAR", { ...budget, monthSpent: 9000, daysLeftInMonth: 0 })).toContain("You have 1,000 TL left before the limit and today is the last day");
    const large = { date: TODAY, amount: 6000, comparedWith: "MONTHLY_LIMIT", base: 10000, cashNow: 4000, paymentAtRisk: true };
    expect(write("LARGE_SPENDING", large)).toBe(
      "Today you recorded an expense of 6,000 TL. This single expense is at least half of your monthly spending limit (10,000 TL). Your estimated cash is now 4,000 TL. At this pace one of your payments is at risk.",
    );
    expect(write("SETUP", { missingDueDays: false, missingIncomeDay: true })).toContain("If you add your payday to your profile");
  });

  it("shows the service's own text when a fact is missing or the type is unknown", () => {
    const incomplete = alert("MONTHLY_DEFICIT", { monthlyOutflow: 1 });
    expect(service.alertInEnglish(incomplete, TODAY)).toBe(incomplete);
    const unknown = alert("SOMETHING_NEW" as NotificationAlert["type"], {});
    expect(service.alertInEnglish(unknown, TODAY)).toBe(unknown);
  });

  it("translates the AI service's warnings with their numbers", () => {
    expect(service.warningInEnglish("Net borcun 3.500.000 TL, yani 4,3 yıllık gelirine eşit; 3 yılın üstü yüksek kabul edilir.")).toBe(
      "Your net debt is 3,500,000 TL, 4.3x your yearly income; more than 3x is considered high.",
    );
    expect(service.warningInEnglish("Gelirinin %45 kadarı taksite gidiyor; %36 üstü yüksek kabul edilir.")).toBe(
      "45% of your income goes to installments; more than 36% is considered high.",
    );
    expect(service.warningInEnglish("Bilinmeyen bir uyarı.")).toBe("Bilinmeyen bir uyarı.");
  });

  it("tells a trade in both voices without Turkish words", () => {
    const standard = service.tradeStory(TRADE, "standard")!;
    const trader = service.tradeStory(TRADE, "trader")!;
    expect(standard).toContain("expecting the BTC price to fall");
    expect(standard).toContain("Profit taken: 1.5R at 89,077.55 (30%). The remaining 70% was closed at 92,234.30 by the stop at the entry price (−0.27 $).");
    expect(standard).toContain("The trade closed with a gain of +6.21 $.");
    expect(trader).toContain("Trigger 1h: RSI and CVD divergence. Score 100.0");
    expect(trader).toContain("Result +6.21 $ (+0.40R, +39.5% on margin).");
    expect(standard + trader).not.toMatch(TURKISH_LETTER);
  });

  it("translates fixed texts anywhere in a response and nothing else", () => {
    expect(service.inEnglish({ rows: [{ key: "GOLD", name: "Gram altın", real: 1.1 }], note: "bilinmeyen", none: null })).toEqual({
      rows: [{ key: "GOLD", name: "Gold (gram)", real: 1.1 }],
      note: "bilinmeyen",
      none: null,
    });
  });
});

describe("the fixed service texts", () => {
  it("have the same numbers in both languages", () => {
    const numbers = (text: string) => (text.match(/\d+(?:[.,]\d+)*/g) ?? []).map((n) => n.replace(/[.,]/g, "")).sort().join();
    expect(Object.entries(EN_SERVICES).filter(([turkish, english]) => numbers(turkish) !== numbers(english))).toEqual([]);
  });

  it("are not repeated in the interface dictionary", () => {
    expect(Object.keys(EN_SERVICES).filter((text) => text in EN)).toEqual([]);
  });
});
