// English for texts the services write in Turkish. The services stay as they are: fixed texts come from enServices.ts,
// notifications and trade stories are written again from the numbers that came with them, and the AI service's rule-based
// warnings are matched to their Turkish template. Anything unknown is shown as the service sent it, never guessed.
import type { MarketTradeDetail } from "../types/market";
import type { AlertType } from "../types/notification";
import { price, percent, plain, rule, signed, signedUsd, targetName, usd } from "../components/market/text";
import { formatMoney, todayInTurkey } from "./format";
import { lang, tx } from "./i18n";

// every text inside a response that has an English entry; ids, numbers and unknown texts stay as they are
export function inEnglish<T>(data: T): T {
  if (lang !== "en") return data;
  const walk = (value: unknown): unknown => {
    if (typeof value === "string") return tx(value);
    if (Array.isArray(value)) return value.map(walk);
    if (value && typeof value === "object") return Object.fromEntries(Object.entries(value).map(([key, inner]) => [key, walk(inner)]));
    return value;
  };
  return walk(data) as T;
}

// ---- Notification Service: written from the alert's facts (AlertEngine.java) ----------------------------------------

type Facts = Record<string, unknown>;

// thrown when a fact is missing: the Turkish text is shown instead of half a sentence
class MissingFact extends Error {}

function amount(facts: Facts, key: string): number {
  const value = facts[key];
  if (typeof value !== "number" || !Number.isFinite(value)) throw new MissingFact(key);
  return value;
}

function text(facts: Facts, key: string): string {
  const value = facts[key];
  if (typeof value !== "string" || value === "") throw new MissingFact(key);
  return value;
}

function flag(facts: Facts, key: string): boolean {
  const value = facts[key];
  if (typeof value !== "boolean") throw new MissingFact(key);
  return value;
}

const money = (facts: Facts, key: string) => formatMoney(amount(facts, key));

// "15 January", with the year only when it is not this year
function dateText(iso: string, today: string): string {
  const date = new Date(`${iso}T12:00:00Z`);
  if (Number.isNaN(date.getTime())) throw new MissingFact("date");
  const year = iso.slice(0, 4) === today.slice(0, 4) ? undefined : "numeric";
  return date.toLocaleDateString("en-GB", { day: "numeric", month: "long", year, timeZone: "UTC" });
}

function inDays(days: number): string {
  if (days <= 0) return "today";
  if (days === 1) return "tomorrow";
  if (days <= 31) return `in ${days} days`;
  const months = Math.max(1, Math.round(days / 30.44));
  return months === 1 ? "in about a month" : `in about ${months} months`;
}

const DEFAULT_LABELS: Record<string, string> = {
  RENT: "Kira",
  HOME: "Ev gideri",
  CAR: "Araba gideri",
  BILLS: "Fatura",
  CREDIT: "Kredi taksiti",
  OTHER: "Diğer gider",
};

// the user's own name for a payment stays as typed; the service's default names are translated
function paymentLabel(facts: Facts): string {
  const label = text(facts, "label");
  return label === DEFAULT_LABELS[String(facts.category)] ? tx(label) : label;
}

const WRITERS: Record<AlertType, (facts: Facts, today: string) => { title: string; message: string }> = {
  PAYMENT_DUE: (f, today) => {
    const days = amount(f, "daysLeft");
    const label = paymentLabel(f);
    const when = days === 0 ? "Today" : days === 1 ? "Tomorrow" : `In ${days} days (${dateText(text(f, "dueDate"), today)})`;
    const short = flag(f, "covered")
      ? ""
      : ` At this pace your estimated cash that day will be ${money(f, "estimatedBalanceBefore")}; you will be ${money(f, "missing")} short.`;
    return {
      title: `${days === 0 ? "Payment day today" : "Upcoming payment"}: ${label}`,
      message: `${when} you have a payment: ${label}, ${money(f, "amount")}.${short}`,
    };
  },

  SHORTFALL_RISK: (f, today) => {
    const overspending = flag(f, "overspending");
    const date = text(f, "date");
    const when = `${inDays(amount(f, "daysLeft"))} (${dateText(date, today)})`;
    const payment = f.kind === "PAYMENT";
    const start = overspending
      ? `You spent ${money(f, "spendingLast30Days")} in the last 30 days; your plan is ${money(f, "plannedMonthlySpending")} a month. If you go on like this, `
      : "With your planned payments and spending, ";
    const risk = payment
      ? `you may not be able to cover this payment ${when}: ${paymentLabel(f)}, ${money(f, "amount")}. You would be ${money(f, "missing")} short.`
      : `your cash may run out ${when}.`;
    let advice = "";
    if (overspending) {
      if (!flag(f, "planAlsoShort")) {
        advice = ` If you bring your spending down to the planned level (${money(f, "plannedMonthlySpending")} a month), this gap does not appear.`;
      } else if (text(f, "planShortfallDate") > date) {
        advice = ` At the planned level the gap moves to ${dateText(text(f, "planShortfallDate"), today)}.`;
      }
    }
    const pace = overspending ? "at this pace" : "with your plan";
    return {
      title: payment ? `Payment at risk ${pace}: ${paymentLabel(f)}` : `Your cash runs out ${pace}`,
      message: `${start}${risk} Your estimated cash is ${money(f, "cashNow")} now and your monthly income is ${money(f, "monthlyIncome")}.${advice}`,
    };
  },

  MONTHLY_DEFICIT: (f) => ({
    title: "Your monthly payments exceed your income",
    message: `Your planned payments and spending are ${money(f, "monthlyOutflow")} a month and your income is ${money(f, "monthlyIncome")}. You fall about ${money(f, "monthlyGap")} short every month; the gap is paid from your cash.`,
  }),

  BUDGET_EXCEEDED: (f) => ({
    title: "You went over your monthly spending limit",
    message: `You spent ${money(f, "monthSpent")} this month; your monthly spending limit is ${money(f, "monthlyLimit")}. You are ${formatMoney(amount(f, "monthSpent") - amount(f, "monthlyLimit"))} over the limit and ${monthEnd(f)}`,
  }),

  BUDGET_NEAR: (f) => ({
    title: "You are close to your spending limit",
    message: `You spent ${money(f, "monthSpent")} this month; your monthly spending limit is ${money(f, "monthlyLimit")}. You have ${formatMoney(amount(f, "monthlyLimit") - amount(f, "monthSpent"))} left before the limit and ${monthEnd(f)}`,
  }),

  LARGE_SPENDING: (f, today) => {
    const spent = amount(f, "amount");
    const base = amount(f, "base");
    const limit = "your monthly spending limit";
    const relation =
      f.comparedWith === "MONTHLY_INCOME"
        ? "more than a tenth of your monthly income"
        : spent >= base
          ? `as much as or more than ${limit}`
          : spent * 2 >= base
            ? `at least half of ${limit}`
            : `at least a quarter of ${limit}`;
    const date = text(f, "date");
    return {
      title: "You made a large expense",
      message:
        `${date === today ? "Today" : `On ${dateText(date, today)}`} you recorded an expense of ${formatMoney(spent)}. This single expense is ${relation} (${formatMoney(base)}). ` +
        `Your estimated cash is now ${money(f, "cashNow")}.${flag(f, "paymentAtRisk") ? " At this pace one of your payments is at risk." : ""}`,
    };
  },

  SETUP: (f) => {
    const dueDays = flag(f, "missingDueDays");
    const incomeDay = flag(f, "missingIncomeDay");
    const missing = dueDays && incomeDay ? "the days of your payments and your payday" : dueDays ? "the due days of your rent, bills and installments" : "your payday";
    return {
      title: "Make your warnings more precise",
      message: `If you add ${missing} to your profile, we remind you before your payments and tell you more accurately whether your cash is enough.`,
    };
  },
};

function monthEnd(facts: Facts): string {
  const days = amount(facts, "daysLeftInMonth");
  if (days === 0) return "today is the last day of the month.";
  return days === 1 ? "there is 1 day left in the month." : `there are ${days} days left in the month.`;
}

interface AlertText {
  type: AlertType;
  title: string;
  message: string;
  facts: Facts;
}

// today: the day the alert was written ("Today", "in 3 days" are counted from it)
export function alertInEnglish<T extends AlertText>(alert: T, today: string = todayInTurkey()): T {
  if (lang !== "en") return alert;
  try {
    return { ...alert, ...WRITERS[alert.type](alert.facts ?? {}, today) };
  } catch {
    return alert; // an unknown type or a missing fact: the service's own text
  }
}

// ---- AI service: rule-based warnings (alerts.py), which send only the sentence --------------------------------------

const NET_DEBT = "Your net debt is {0}, {1}x your yearly income";

const WARNINGS: [turkish: string, english: string][] = [
  [
    "Acil durum fonun yalnızca {0} aylık giderini karşılıyor; en az {1} ay önerilir.",
    "Your emergency fund covers only {0} months of your expenses; at least {1} months are recommended.",
  ],
  [
    "Acil durum fonun (nakit + yatırımın yarısı) yalnızca {0} aylık gider ve taksitini karşılıyor; en az {1} ay önerilir.",
    "Your emergency fund (cash + half of your investments) covers only {0} months of your expenses and installments; at least {1} months are recommended.",
  ],
  ["Gelirinin {0} kadarı taksite gidiyor; {1} üstü yüksek kabul edilir.", "{0} of your income goes to installments; more than {1} is considered high."],
  [
    "Gelirinin {0} kadarı taksite gidiyor; taksitlerin gelirinin en fazla {1} kadarı olması önerilir.",
    "{0} of your income goes to installments; they should be at most {1} of your income.",
  ],
  ["Net borcun {0}, yani {1} yıllık gelirine eşit; {2} yılın üstü yüksek kabul edilir.", `${NET_DEBT}; more than {2}x is considered high.`],
  ["Net borcun {0}, yani {1} yıllık gelirine eşit; en fazla {2} yıllık gelir kadar net borç önerilir.", `${NET_DEBT}; at most {2}x is recommended.`],
  [
    "Net borcun {0}, yani {1} yıllık gelirine eşit. {2} yıllık gelirin üstündeki borç Finansal IQ'nun bütün faktörlerini aşağı çeker; {3} yıllık gelirde skor 0 olur.",
    `${NET_DEBT}. Debt above {2}x your yearly income pulls down every factor of the Financial IQ; at {3}x the score becomes 0.`,
  ],
  ["Giderlerin gelirinin {0} kadarı; {1} üstü birikim yapmayı zorlaştırır.", "Your expenses are {0} of your income; more than {1} makes saving difficult."],
  [
    "Gelirinin yalnızca {0} kadarı her ay artıyor; en az {1}, ideal olarak {2} biriktirmen önerilir.",
    "Only {0} of your income is left over each month; saving at least {1}, ideally {2}, is recommended.",
  ],
  [
    "Sabırsızlık düzeyin yüksek; acele kararlar uzun vadeli birikimi zorlaştırabilir.",
    "Your impatience level is high; hasty decisions can make long-term saving difficult.",
  ],
  [
    "Aylık taksitin ({0}), borcunun tahmini aylık faizini ({1}, aylık {2} varsayımıyla) karşılamıyor; bu gidişle borcun büyür. Finansal IQ hesabında taksit yerine bu faiz tutarı sayılır.",
    "Your monthly installment ({0}) does not cover the estimated monthly interest on your debt ({1}, assuming {2} a month); at this rate your debt grows. The Financial IQ counts this interest instead of the installment.",
  ],
  [
    "Bildirdiğin aylık gider ({0}) gelirinin {1} kadarından az; gerçekçi görünmüyor. Finansal IQ hesabında gider {2} sayıldı.",
    "The monthly expenses you entered ({0}) are less than {1} of your income, which does not look realistic. The Financial IQ counted {2} as your expenses.",
  ],
  [
    "Aylık {0} taksit bildirmişsin ama toplam borcun 0 görünüyor; profilindeki borç bilgisini kontrol et.",
    "You entered a monthly installment of {0}, but your total debt is 0; check the debt in your profile.",
  ],
  [
    "Aylık taksitin ({0}) toplam borcundan ({1}) büyük; profilindeki borç bilgisini kontrol et.",
    "Your monthly installment ({0}) is larger than your total debt ({1}); check the debt in your profile.",
  ],
  ["Finansal IQ skorun son hesaplamada {0} puan düştü ({1} -> {2}).", "Your Financial IQ score fell by {0} points in the last calculation ({1} -> {2})."],
  [
    "Finansal IQ skorun son hesaplamada {0} puan düştü ({1} -> {2}). Bu hesaplamada skor kuralları güncellendi; düşüşün bir kısmı kural değişikliğinden kaynaklanıyor olabilir.",
    "Your Financial IQ score fell by {0} points in the last calculation ({1} -> {2}). The scoring rules were updated in this calculation; part of the drop may come from the rule change.",
  ],
];

// "%18" -> "18%", "1.234.567 TL" -> "1,234,567 TL", "4,3" -> "4.3"
const NUMBER = "(-?%?\\d[\\d.]*(?:,\\d+)?(?: TL)?)";
const numberInEnglish = (found: string) =>
  found
    .replace(/[.,]/g, (sign) => (sign === "." ? "," : "."))
    .replace(/^(-?)%(.*)$/, "$1$2%");

const PATTERNS = WARNINGS.map(([turkish, english]) => ({
  pattern: new RegExp(`^${turkish.replace(/[.*+?^$()|[\]\\]/g, "\\$&").replace(/\{\d\}/g, NUMBER)}$`),
  english,
}));

export function warningInEnglish(message: string): string {
  if (lang !== "en") return message;
  for (const { pattern, english } of PATTERNS) {
    const found = pattern.exec(message);
    if (found) return english.replace(/\{(\d)\}/g, (_, index: string) => numberInEnglish(found[Number(index) + 1]));
  }
  return message;
}

// ---- Portfolio Service: what a virtual trade did (trade_story.py) ----------------------------------------------------

const REASONS: Record<string, string> = {
  Elliott: "the wave count showed that a move may have ended",
  Harmonik: "the price completed a known reversal shape",
  Fibonacci: "the price reached a ratio target of the previous move",
  Uyumsuzluk: "the price made a new extreme while the strength of the move faded",
  SFP: "the price briefly passed the previous extreme and came back",
  "Smart money": "the price came to an area where strong buying or selling was seen before",
  "EXT bandı": "the price came to the area outside the weekly range",
  "Hacim profili": "the price touched a level that was traded a lot in the past",
  "Önceki dönem": "the price touched an important level of the previous period",
  "Key level": "the price touched an important level that had not been tested yet",
  "Price action": "candles and chart shapes supported the reversal",
  Funding: "one side became extremely crowded in leveraged trades",
};
const KINDS: Record<string, string> = { SCALP: "scalp", SCALP_SWING: "scalp (may turn into a swing)", SWING: "swing" };
const STOPS: Record<string, string> = {
  STOP: "the stop",
  ENTRY_STOP: "the stop at the entry price",
  PROFIT_STOP: "the stop in profit",
  MARKET_SELL: "a market sell",
  TIME_EXIT: "the time limit",
};

function exitStory(t: MarketTradeDetail): string {
  const taken = t.takeProfits.map((fill) => `${targetName(fill.zone)} at ${price(fill.price)} (${percent(fill.units)})`).join(", ");
  const parts = [taken ? `Profit taken: ${taken}.` : "It did not reach a profit level."];
  if (t.stopped) {
    const part = taken ? `The remaining ${percent(t.stopped.units)}` : "The whole position";
    parts.push(`${part} was closed at ${price(t.stopped.price)} by ${STOPS[t.stopped.zone] ?? targetName(t.stopped.zone)} (${signedUsd(t.stopped.pnlUsd)}).`);
  } else if (t.status !== "CLOSED") {
    parts.push(`${percent(t.unitsLeft)} of the position is open; stop ${price(t.stopNow)}, open result ${signedUsd(t.openPnlUsd)}.`);
  }
  return parts.join(" ");
}

function traderStory(t: MarketTradeDetail): string {
  const counted = Object.values(t.categories).map((c) => `${c.frame} ${rule(c.rule)} ${plain(c.points)}`).join("; ");
  const trigger = (t.trigger ?? []).map(rule).join(", ") || "divergence";
  const onMargin = (value: string) => `${value} on margin`;
  const result =
    t.resultR === null
      ? ` Result ${signedUsd(t.pnlUsd)} (the closed part).`
      : ` Result ${signedUsd(t.pnlUsd)} (${signed(t.resultR)}R${t.roiPercent === null ? "" : `, ${onMargin(`${signed(t.roiPercent, 1)}%`)}`}).`;
  const found = Object.values(t.confirmations ?? {}).reduce((sum, tags) => sum + tags.length, 0);
  return (
    `${t.asset} ${t.direction} ${KINDS[t.kind] ?? t.kind}, ${t.leverage}x. Trigger ${t.triggerFrame}: ${trigger}. Score ${plain(t.score)}: ${counted}. ` +
    `Entry ${price(t.entry)}, stop ${price(t.stop)} (${percent(t.stopPercent, 2)}). ${exitStory(t)}${result} ` +
    `Best ${signed(t.maxProfit.percent)}% (${onMargin(percent(t.maxProfit.roiPercent, 1))}), worst ${signed(t.maxLoss.percent)}%. Confirmations found in total: ${found}.`
  );
}

function standardStory(t: MarketTradeDetail): string {
  const why = Object.keys(t.categories).map((name) => REASONS[name] ?? "a technical rule supported the reversal");
  const end =
    t.status !== "CLOSED"
      ? `The trade is still open. Its effect on the account so far is ${signedUsd(t.pnlUsd)}.`
      : t.pnlUsd > 0
        ? `The trade closed with a gain of ${signedUsd(t.pnlUsd)}.`
        : t.exitReason === "STOP"
          ? `The trade closed with a loss of ${signedUsd(t.pnlUsd)}; the stop set at the start kept the loss limited.`
          : `The trade closed with ${signedUsd(t.pnlUsd)}.`;
  return (
    `On ${t.openedAtTsi} (Turkish time) the system opened a virtual trade, expecting the ${t.asset} price to ${t.direction === "LONG" ? "rise" : "fall"}. ` +
    `Reasons: ${[...new Set(why)].join(", ")}. ${usd(t.marginUsd)} of the account was used. ${exitStory(t)} ${end} ` +
    `This is a virtual trade, not investment advice; there is not enough evidence that the method makes money.`
  );
}

// the two written analyses of a trade; undefined when the service sent none
export function tradeStory(t: MarketTradeDetail, voice: "trader" | "standard"): string | undefined {
  const written = t.analysis?.[voice];
  if (lang !== "en" || !written) return written;
  try {
    return voice === "trader" ? traderStory(t) : standardStory(t);
  } catch {
    return written;
  }
}
