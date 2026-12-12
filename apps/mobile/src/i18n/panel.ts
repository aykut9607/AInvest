import type { Lang } from "./strings";
import type { Segment } from "../types";

// Texts of the panel tab's own parts (score loading, history, debt payoff plan, payment discipline), Turkish first.
// `en` has the type of `tr`, so a key missing from either language is a type error. Use as panelStrings[lang].

// 3.5 -> "3,5" / "3.5": at most `digits` decimals, trailing zeros dropped
function decimal(value: number, separator: string, digits = 2): string {
  const text = String(Number(value.toFixed(digits)));
  return separator === "." ? text : text.replace(".", separator);
}

// axis label of an amount: in full under 10 000, then compact ("30 B" / "30K", "1,5 Mn" / "1.5M")
function compact(value: number, separator: string, thousands: string, million: string, groups: string): string {
  if (value >= 1_000_000) return `${decimal(value / 1_000_000, separator, 1)}${million}`;
  if (value >= 10_000) return `${decimal(value / 1_000, separator, 1)}${thousands}`;
  return String(Math.round(value)).replace(/\B(?=(\d{3})+(?!\d))/g, groups);
}

const tr = {
  decimalSeparator: ",",
  formatDecimal: (value: number, digits?: number) => decimal(value, ",", digits),
  // 0.035 -> "%3,5"
  formatRate: (rate: number) => `%${decimal(rate * 100, ",")}`,
  formatChange: (change: number | null) => (change === null || change === undefined ? "–" : change > 0 ? `+${change}` : change < 0 ? `−${Math.abs(change)}` : "0"),
  compactAmount: (value: number) => compact(value, ",", " B", " Mn", "."),

  // ---- score loading ----
  loadingResult: "Son sonucun yükleniyor…",
  resultFailed: "Son Finansal IQ sonucu yüklenemedi.",
  noScoreTitle: "Henüz bir skorun yok",
  noScoreText: "Profilini doldurup kaydettiğinde Finansal IQ skorun burada görünür.",
  goToProfile: "Profilini gir",
  retry: "Tekrar dene",
  calculatedAt: (date: string) => `Son hesaplama: ${date}`,
  aiStatus: {
    PENDING_AI: { label: "Açıklama hazırlanıyor", text: "Koç bu sonucu kendiliğinden açıklıyor; birazdan hazır olur." },
    COMPLETE: { label: "Açıklama hazır", text: "Koç bu sonucu kendiliğinden açıkladı." },
    INVALIDATED: { label: "Açıklama geçersiz, yeniden hesapla", text: "Bu sonuç için açıklama yazılamadı." },
  },

  // ---- score history ----
  historyTitle: "Skor geçmişi",
  historySubtitle: (take: number) => `Son ${take} hesaplamaya kadar, eskiden yeniye.`,
  historyLoading: "Skor geçmişi yükleniyor…",
  historyFailed: "Skor geçmişi yüklenemedi.",
  historyNeedsTwo: "Trend için en az iki hesaplama gerekiyor.",
  historyOne: (score: number) => `Şu an bir hesaplaman var (skor ${score}). `,
  historyNone: "Henüz kayıtlı bir hesaplaman yok. ",
  historyHint: "Profilini güncelleyip skorunu yeniden hesapladığında gelişimin burada çizilir.",
  updateProfile: "Profili güncelle",
  historyCaption: "Her nokta bir hesaplama; noktalar hesaplama sırasına göre eşit aralıklı.",
  historyLast: "Son skor",
  historyChange: "Değişim",
  historyAverage: "3'lü ort.",
  historyChartLabel: (count: number, first: number, last: number) =>
    `Skor geçmişi grafiği, ${count} hesaplama: ilk skor ${first}, son skor ${last}.`,
  segmentRanges: { LOW: "0–40", MEDIUM: "41–70", HIGH: "71–100" } as Record<Segment, string>,

  // ---- debt payoff plan ----
  debtTitle: "Borç ödeme planı",
  debtSubtitle: "Kayıtlı toplam borcun ve aylık taksitinle borcun ne zaman biter?",
  debtLoading: "Borç ödeme planı hesaplanıyor…",
  debtFailed: "Borç ödeme planı hesaplanamadı.",
  debtNoProfile: "Kayıtlı finansal profilin bulunamadı.",
  noDebtTitle: "Borcun yok",
  noDebtText: "Kayıtlı profilinde ödenecek bir borç görünmüyor.",
  rateLabel: "Aylık faiz oranı (%)",
  rateHint: "Varsayılan %3,5; faizsiz taksit için 0 yaz.",
  rateInvalid: "Aylık faiz oranını 0 ile 100 arasında bir sayı olarak yaz (ör. 3,5).",
  rateOutOfRange: "Aylık faiz oranı 0 ile 100 arasında olmalı.",
  recalculate: "Yeniden hesapla",
  payoffMonths: "Borcun kapanma süresi",
  totalInterest: "Toplam faiz",
  totalPaid: "Toplam ödeme",
  totalDebt: "Toplam borç",
  monthlyPayment: "Aylık taksit",
  monthlyRate: "Aylık faiz oranı",
  notPaidOffTitle: "Bu taksitle borç kapanmıyor",
  notPaidOffText: "Taksidi artırmak ya da faiz oranını değiştirip yeniden hesaplamak sonucu değiştirir.",
  // 13 -> "13 ay (1 yıl 1 ay)", 24 -> "24 ay (2 yıl)", 7 -> "7 ay"
  months: (months: number) => {
    if (months < 12) return `${months} ay`;
    const rest = months % 12;
    return `${months} ay (${Math.floor(months / 12)} yıl${rest > 0 ? ` ${rest} ay` : ""})`;
  },
  monthAxis: (month: number) => (month === 0 ? "Bugün" : `${month}. ay`),
  balanceCaption: "Yatay eksen ay, dikey eksen kalan borç (TL).",
  balanceChartLabel: (months: number) => `Kalan borç grafiği, ${months} ay.`,

  // ---- payment discipline ----
  habitsTitle: "Ödeme disiplini",
  habitsSubtitle: "Cevapların skoru henüz etkilemiyor.",
  habitsLoading: "Ödeme alışkanlıkların yükleniyor…",
  habitsFailed: "Ödeme alışkanlıkların yüklenemedi.",
  habitsEmpty: "Ödeme alışkanlıklarınla ilgili soruları henüz cevaplamadın. Bu soruları web panelindeki profil sayfasında cevaplayabilirsin.",
  notAnswered: "Cevaplanmadı",
  habitQuestions: {
    billsOnTime: "Faturalarını ve borç ödemelerini ne sıklıkla zamanında ödersin?",
    minimumPaymentMonths: "Son 12 ayda kaç ay kredi kartında yalnızca asgari ödemeyi yaptın?",
    latePayments: "Son 12 ayda 30 günden fazla geciken bir ödemen oldu mu?",
  },
  habitAnswers: {
    billsOnTime: { ALL: "Hepsini", ALMOST_ALL: "Neredeyse hepsini", MOST: "Çoğunu", SOME: "Bir kısmını", VERY_FEW: "Çok azını" },
    minimumPaymentMonths: { NONE: "Hiç", ONE_TWO: "1–2 ay", THREE_FIVE: "3–5 ay", SIX_PLUS: "6 ay ve üstü", NO_CARD: "Kredi kartım yok" },
    latePayments: { NONE: "Hayır", ONCE: "Bir kez", TWICE_OR_MORE: "İki ve daha fazla" },
  } as Record<"billsOnTime" | "minimumPaymentMonths" | "latePayments", Record<string, string>>,
};

export type PanelStrings = typeof tr;

const en: PanelStrings = {
  decimalSeparator: ".",
  formatDecimal: (value: number, digits?: number) => decimal(value, ".", digits),
  formatRate: (rate: number) => `${decimal(rate * 100, ".")}%`,
  formatChange: tr.formatChange,
  compactAmount: (value: number) => compact(value, ".", "K", "M", ","),

  loadingResult: "Loading your latest result…",
  resultFailed: "Could not load the latest Financial IQ result.",
  noScoreTitle: "No score yet",
  noScoreText: "Fill in and save your profile and your Financial IQ score shows up here.",
  goToProfile: "Enter your profile",
  retry: "Try again",
  calculatedAt: (date: string) => `Last calculated: ${date}`,
  aiStatus: {
    PENDING_AI: { label: "Explanation on the way", text: "The Coach is explaining this result on its own; it will be ready shortly." },
    COMPLETE: { label: "Explanation ready", text: "The Coach explained this result on its own." },
    INVALIDATED: { label: "Explanation invalid, recalculate", text: "No explanation could be written for this result." },
  },

  historyTitle: "Score history",
  historySubtitle: (take: number) => `Up to the last ${take} calculations, oldest first.`,
  historyLoading: "Loading the score history…",
  historyFailed: "Could not load the score history.",
  historyNeedsTwo: "A trend needs at least two calculations.",
  historyOne: (score: number) => `You have one calculation so far (score ${score}). `,
  historyNone: "You have no saved calculation yet. ",
  historyHint: "When you update your profile and recalculate your score, your progress is drawn here.",
  updateProfile: "Update profile",
  historyCaption: "Each point is one calculation; points are evenly spaced in calculation order.",
  historyLast: "Latest score",
  historyChange: "Change",
  historyAverage: "3-pt avg.",
  historyChartLabel: (count: number, first: number, last: number) =>
    `Score history chart, ${count} calculations: first score ${first}, latest score ${last}.`,
  segmentRanges: tr.segmentRanges,

  debtTitle: "Debt payoff plan",
  debtSubtitle: "When will your saved total debt be paid off with your monthly installment?",
  debtLoading: "Calculating the debt payoff plan…",
  debtFailed: "Could not calculate the debt payoff plan.",
  debtNoProfile: "No saved financial profile was found.",
  noDebtTitle: "You have no debt",
  noDebtText: "Your saved profile shows no debt to pay off.",
  rateLabel: "Monthly interest rate (%)",
  rateHint: "Default 3.5%; enter 0 for an interest-free installment.",
  rateInvalid: "Enter the monthly interest rate as a number between 0 and 100 (e.g. 3.5).",
  rateOutOfRange: "The monthly interest rate must be between 0 and 100.",
  recalculate: "Recalculate",
  payoffMonths: "Time to pay off",
  totalInterest: "Total interest",
  totalPaid: "Total paid",
  totalDebt: "Total debt",
  monthlyPayment: "Monthly installment",
  monthlyRate: "Monthly interest rate",
  notPaidOffTitle: "This installment does not pay off the debt",
  notPaidOffText: "Raising the installment or recalculating with another interest rate changes the result.",
  months: (months: number) => {
    const unit = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;
    if (months < 12) return unit(months, "month", "months");
    const rest = months % 12;
    const years = unit(Math.floor(months / 12), "year", "years");
    return `${months} months (${years}${rest > 0 ? ` ${unit(rest, "month", "months")}` : ""})`;
  },
  monthAxis: (month: number) => (month === 0 ? "Today" : `Month ${month}`),
  balanceCaption: "Horizontal axis: month; vertical axis: remaining debt (TL).",
  balanceChartLabel: (months: number) => `Remaining debt chart, ${months} months.`,

  habitsTitle: "Payment discipline",
  habitsSubtitle: "Your answers do not affect the score yet.",
  habitsLoading: "Loading your payment habits…",
  habitsFailed: "Could not load your payment habits.",
  habitsEmpty: "You have not answered the payment habit questions yet. You can answer them on the profile page of the web panel.",
  notAnswered: "Not answered",
  habitQuestions: {
    billsOnTime: "How often do you pay your bills and debt payments on time?",
    minimumPaymentMonths: "In the last 12 months, in how many months did you pay only the credit card minimum?",
    latePayments: "In the last 12 months, was any payment more than 30 days late?",
  },
  habitAnswers: {
    billsOnTime: { ALL: "All of them", ALMOST_ALL: "Almost all", MOST: "Most", SOME: "Some", VERY_FEW: "Very few" },
    minimumPaymentMonths: { NONE: "Never", ONE_TWO: "1–2 months", THREE_FIVE: "3–5 months", SIX_PLUS: "6 months or more", NO_CARD: "I have no credit card" },
    latePayments: { NONE: "No", ONCE: "Once", TWICE_OR_MORE: "Twice or more" },
  },
};

export const panelStrings: Record<Lang, PanelStrings> = { tr, en };
