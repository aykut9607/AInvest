// Turkish wording for every code the services send. Sources (keep in sync):
// factors, warnings, segments, rules: services/ai-rag-service/core/domain.py; fallback reasons: evaluation/playground.html
// (REASONS); portfolio assets, options, reasons: services/ai-rag-service/services/portfolio.py.
import type {
  AppliedRule,
  BillsOnTime,
  FactorBreakdown,
  FallbackReason,
  InstitutionStyle,
  LatePayments,
  MinimumPaymentMonths,
  MonthlyPaymentCategory,
  PortfolioOption,
  RiskLevel,
  Segment,
  Severity,
} from "../types/api";
import type { SpendingCategory } from "../types/notification";
import { NUMBER_LOCALE, tx } from "./i18n";

// ---- Financial IQ factors ----------------------------------------------------------------------------------------

export const FACTOR_LABELS: Record<string, string> = {
  CashReserveMonths: tx("Nakit rezervi"),
  DebtToIncomeRatio: tx("Borç/gelir oranı"),
  // scoring v3 splits the debt factor in two and drops the expense ratio
  InstallmentToIncome: tx("Taksit/gelir oranı"),
  NetDebtToIncome: tx("Net borç/gelir oranı"),
  SavingsRate: tx("Tasarruf oranı"),
  ExpenseRatio: tx("Gider/gelir oranı"),
  Impatience: tx("Sabır"),
};

// scoring v2 maximums (25/25/25/15/10 = 100); used when the breakdown carries no factorMaximums
export const V2_FACTOR_MAXIMUMS: Record<string, number> = {
  CashReserveMonths: 25,
  DebtToIncomeRatio: 25,
  SavingsRate: 25,
  ExpenseRatio: 15,
  Impatience: 10,
};

// display order for known keys (v2 and v3); unknown keys follow in the order the service sent them
const FACTOR_ORDER = Object.keys(FACTOR_LABELS);

export interface FactorRow {
  key: string;
  // Turkish label, or the raw key for a factor this app does not know yet
  label: string;
  points: number;
  // null when neither the breakdown nor the v2 table knows the maximum
  max: number | null;
}

// Data-driven factor list: maximums from breakdown.factorMaximums when present (a later scoring version), else the
// v2 table for a v2 breakdown; labels from FACTOR_LABELS, else the raw key. Works for any factor keys the IQ service sends.
export function factorRows(breakdown: FactorBreakdown | null | undefined): FactorRow[] {
  if (!breakdown?.factors) return [];
  // the v2 table only applies to v2 (or an unversioned breakdown); another version must bring factorMaximums
  const fallback: Record<string, number> = !breakdown.version || breakdown.version === "v2" ? V2_FACTOR_MAXIMUMS : {};
  const keys = Object.keys(breakdown.factors).sort((a, b) => {
    const ia = FACTOR_ORDER.indexOf(a);
    const ib = FACTOR_ORDER.indexOf(b);
    return (ia === -1 ? Number.MAX_SAFE_INTEGER : ia) - (ib === -1 ? Number.MAX_SAFE_INTEGER : ib);
  });
  return keys.map((key) => {
    const max = breakdown.factorMaximums?.[key] ?? fallback[key];
    return {
      key,
      label: FACTOR_LABELS[key] ?? key,
      points: Number(breakdown.factors[key]) || 0,
      max: typeof max === "number" && max > 0 ? max : null,
    };
  });
}

// ---- IQ warnings and rules -----------------------------------------------------------------------------------------

export const WARNING_LABELS: Record<string, string> = {
  "Low cash reserve": tx("Nakit rezervi düşük"),
  "High debt burden": tx("Taksit yükü yüksek"),
  "High total debt": tx("Toplam borç yüksek"),
  "Negative savings rate": tx("Tasarruf oranı negatif"),
  "Overspending relative to income": tx("Giderler gelire göre çok yüksek"),
  "High impatience": tx("Sabırsızlık yüksek"),
  "Extreme total debt": tx("Toplam borç aşırı yüksek"),
  // scoring v3
  "Elevated debt burden": tx("Taksit yükü dikkat gerektiren düzeyde"),
  "Elevated total debt": tx("Toplam borç dikkat gerektiren düzeyde"),
  "Low savings rate": tx("Tasarruf oranı düşük"),
  "High expense ratio": tx("Gider oranı yüksek"),
  "Installment below interest": tx("Taksit, borcun tahmini faizini karşılamıyor"),
  "Expenses look too low": tx("Bildirilen gider gerçekçi olamayacak kadar düşük"),
  "Installment without debt": tx("Borç yokken taksit bildirilmiş"),
  "Installment exceeds total debt": tx("Taksit toplam borçtan büyük"),
};

export function warningLabel(warning: string): string {
  return WARNING_LABELS[warning] ?? warning;
}

export interface AppliedRuleLabel {
  title: string;
  // what the rule means (domain.py RULES)
  description: string;
  // the score a v2 rule sets; null for a v3 label, where the score is still the sum of the factors
  score: number | null;
}

export const APPLIED_RULE_LABELS: Record<AppliedRule, AppliedRuleLabel> = {
  VERY_HIGH_INCOME: {
    title: tx("Çok yüksek gelir kuralı"),
    description:
      tx("Aylık gelir çok yüksek ve net borç bir yıllık geliri aşmıyor; bu gelirle diğer eksikler kısa sürede kapanır."),
    score: 100,
  },
  VERY_HIGH_WEALTH: {
    title: tx("Çok yüksek servet kuralı"),
    description:
      tx("Net servet (nakit ve yatırımlardan borç çıkınca kalan) çok yüksek; bu servet giderleri uzun yıllar karşılar."),
    score: 100,
  },
  EXTREME_DEBT: {
    title: tx("Aşırı borç kuralı"),
    description: tx("Net borç aşırı yüksek; bu borç düzeyinde diğer göstergeler skoru kurtaramaz."),
    score: 0,
  },
  SOLVENCY_CAP: {
    title: tx("Ödeme gücü tavanı"),
    description:
      tx("Net borç yıllık gelire göre çok yüksek; bu borç düzeyinde bütün faktörlerin puanı ödeme gücü tavanıyla aşağı çekildi."),
    score: null,
  },
  WEALTH_RUNWAY: {
    title: tx("Servet pisti"),
    description:
      tx("Likit servet (nakit ve yatırımların yarısından borç çıkınca kalan) giderleri en az beş yıl karşılıyor; bu yüzden tasarruf ve taksit puanları servete göre yukarı çekildi."),
    score: null,
  },
};

// v3 labels describe how the factor points were shaped; only the v2 rules replace the factors
export function ruleSetsScore(rule: AppliedRule): boolean {
  return APPLIED_RULE_LABELS[rule].score !== null;
}

// thresholds of the three rules (ScoringRules.cs), for an "how was this score set" note
export const APPLIED_RULE_THRESHOLDS: Record<AppliedRule, string> = {
  VERY_HIGH_INCOME: tx("Aylık gelir en az 1.000.000 ve net borç en fazla 1 yıllık gelir olduğunda skor 100 olur."),
  VERY_HIGH_WEALTH: tx("Net servet (nakit + yatırım − borç) en az 10.000.000 olduğunda skor 100 olur."),
  EXTREME_DEBT: tx("Net borç (borç − nakit − yatırım) en az 100.000.000 olduğunda skor 0 olur."),
  SOLVENCY_CAP:
    tx("Net borç 5 yıllık gelirin üstüne çıkınca her faktörün puanı kademeli olarak azalır; 15 yıllık gelirde sıfıra iner."),
  WEALTH_RUNWAY:
    tx("Likit servet giderlerin kaç yılını karşılıyorsa puanlar o kadar yukarı çekilir; 25 yıl (yüzde 4 kuralı) ve üstü tam etki verir. Etiket beş yıldan itibaren gösterilir."),
};

// ---- Segments ------------------------------------------------------------------------------------------------------

export const SEGMENT_LABELS: Record<Segment, string> = { LOW: tx("DÜŞÜK"), MEDIUM: tx("ORTA"), HIGH: tx("YÜKSEK") };

export const SEGMENT_MEANINGS: Record<Segment, string> = {
  LOW: tx("Finansal durum zayıf, öncelikli iyileştirme gerekiyor."),
  MEDIUM: tx("Finansal durum dengeli, bazı alanlar güçlendirilmeli."),
  HIGH: tx("Finansal durum güçlü."),
};

export const SEGMENT_RANGES: Record<Segment, string> = { LOW: "0–40", MEDIUM: "41–70", HIGH: "71–100" };

// lower-case level words (risk level, "düşük segment"), domain.py LEVEL_TR
export const LEVEL_LABELS: Record<RiskLevel, string> = { LOW: tx("düşük"), MEDIUM: tx("orta"), HIGH: tx("yüksek") };

export function capitalizeTr(text: string): string {
  return text.charAt(0).toLocaleUpperCase(NUMBER_LOCALE) + text.slice(1);
}

// ---- AI responses --------------------------------------------------------------------------------------------------

export const FALLBACK_REASON_LABELS: Record<FallbackReason, string> = {
  NO_BREAKDOWN: tx("Skor dökümü yok"),
  NO_DATA: tx("Veri yok"),
  DATA_UNAVAILABLE: tx("Veriye ulaşılamadı"),
  LLM_UNAVAILABLE: tx("Model çalışmadı"),
  EMPTY_OUTPUT: tx("Model boş cevap verdi"),
  WRONG_LANGUAGE: tx("Model başka alfabe kullandı"),
  UNVERIFIED_NUMBERS: tx("Model veride olmayan sayı yazdı"),
  BLOCKED_INPUT: tx("Enjeksiyon filtresi soruyu engelledi"),
  UNSUPPORTED: tx("Desteklenmeyen konu: sabit cevap"),
  UNSAFE_ADVICE: tx("Model al-sat tavsiyesi verdi"),
};

export function fallbackReasonLabel(reason: string | null | undefined): string {
  if (!reason) return "";
  return FALLBACK_REASON_LABELS[reason as FallbackReason] ?? reason;
}

export const SEVERITY_LABELS: Record<Severity, string> = { CRITICAL: tx("KRİTİK"), WARNING: tx("UYARI"), INFO: tx("BİLGİ") };

// ---- Impatience (profile form) -----------------------------------------------------------------------------------

export const IMPATIENCE_LEVELS = [1, 2, 3, 4, 5] as const;

export const IMPATIENCE_HINTS: Record<number, string> = {
  1: tx("Yıllarca bekleyebilirim, acelem yok"),
  2: tx("Bir-iki yıl"),
  3: tx("Birkaç ay"),
  4: tx("Birkaç hafta"),
  5: tx("Sonucu hemen görmek isterim"),
};

// ---- Payment discipline (profile form + dashboard card; not part of the score yet) ---------------------------------

export const BILLS_ON_TIME_QUESTION = tx("Faturalarını ve borç ödemelerini ne sıklıkla zamanında ödersin?");
export const BILLS_ON_TIME_OPTIONS: { value: BillsOnTime; label: string }[] = [
  { value: "ALL", label: tx("Hepsini") },
  { value: "ALMOST_ALL", label: tx("Neredeyse hepsini") },
  { value: "MOST", label: tx("Çoğunu") },
  { value: "SOME", label: tx("Bir kısmını") },
  { value: "VERY_FEW", label: tx("Çok azını") },
];

export const MINIMUM_PAYMENT_QUESTION = tx("Son 12 ayda kaç ay kredi kartında yalnızca asgari ödemeyi yaptın?");
export const MINIMUM_PAYMENT_OPTIONS: { value: MinimumPaymentMonths; label: string }[] = [
  { value: "NONE", label: tx("Hiç") },
  { value: "ONE_TWO", label: tx("1–2 ay") },
  { value: "THREE_FIVE", label: tx("3–5 ay") },
  { value: "SIX_PLUS", label: tx("6 ay ve üstü") },
  { value: "NO_CARD", label: tx("Kredi kartım yok") },
];

export const LATE_PAYMENTS_QUESTION = tx("Son 12 ayda 30 günden fazla geciken bir ödemen oldu mu?");
export const LATE_PAYMENTS_OPTIONS: { value: LatePayments; label: string }[] = [
  { value: "NONE", label: tx("Hayır") },
  { value: "ONCE", label: tx("Bir kez") },
  { value: "TWICE_OR_MORE", label: tx("İki ve daha fazla") },
];

// label of a stored answer; null for unanswered or unknown values (a newer server may add options)
export function paymentAnswerLabel<T extends string>(options: { value: T; label: string }[], value: T | null | undefined): string | null {
  if (!value) return null;
  return options.find((option) => option.value === value)?.label ?? null;
}

// ---- Portfolio -----------------------------------------------------------------------------------------------------

export const ASSET_LABELS: Record<string, string> = {
  GOLD: tx("Altın"),
  SILVER: tx("Gümüş"),
  TRY_DEPOSIT: tx("TL mevduat"),
  TRY_BOND: tx("TL tahvil"),
  BOND: tx("Tahvil"),
  SPX: tx("S&P 500 endeksi"),
  NDQ: tx("Nasdaq endeksi"),
  BIST: tx("BIST 100 endeksi"),
  BIST100: tx("BIST 100 endeksi"),
  EUR: "Euro",
  USD: tx("Dolar"),
  NVDA: tx("Nvidia hissesi"),
  BTC: "Bitcoin",
  ETH: "Ethereum",
  OIL: tx("Petrol"),
  AI_STOCKS: tx("Yapay zekâ şirketleri hisseleri"),
  // fund categories of the institutions' published allocations (4.1); the service also sends its own label
  TRY_EQUITY: tx("TL hisse"),
  FOREIGN_EQUITY: tx("Yabancı hisse"),
  CONSERVATIVE_FUND: tx("Temkinli değişken fon"),
  EUROBOND: "Eurobond",
  EQUITY: tx("Hisse"),
  CASH_REPO: tx("Nakit ve ters repo"),
  OTHER_FUNDS: tx("Diğer fon payları"),
};

export function assetLabel(code: string): string {
  return ASSET_LABELS[code] ?? code;
}

export const PORTFOLIO_OPTION_LABELS: Record<PortfolioOption, string> = {
  INSTITUTION: tx("Kurum tarzı portföy"),
  CUSTOM: tx("Kendi seçtiğin alana odaklı portföy"),
  STANDARD: tx("Standart dengeli sepet"),
  AINVEST: tx("AInvest önerisi (geçmiş verilerle test edilmiş kural tabanlı öneri)"),
};

export const INSTITUTION_STYLE_LABELS: Record<InstitutionStyle, string> = {
  // the code names whose PUBLISHED allocation is used, not a risk style: each institution publishes all three levels
  ZIRAAT: tx("Aktif yönetilen değişken fon (Ziraat)"),
  ISBANK: tx("Çok varlıklı fon sepeti (İş Bankası)"),
  YAPIKREDI: tx("Mevduat temelli paket (Yapı Kredi)"),
};

// sentences for the Portfolio Service's reason codes (same texts as the service's own portfolio pages)
const PORTFOLIO_REASON_LABELS: Record<string, string> = {
  IQ_TILT_TO_SAFE_ASSETS: tx("Finansal IQ'na göre dağılım daha güvenli varlıklara kaydırıldı."),
  RESERVE_FIRST: tx("Önce 3 aylık acil durum fonunu tamamla; şimdilik yatırılabilir payın 0."),
  RISK_CAPPED_BY_IQ: tx("Seçebileceğin risk seviyesi Finansal IQ'nla sınırlandı."),
  NO_MONTHLY_SURPLUS: tx("Aylık artan paran yok."),
  DEBT_FIRST: tx("Borcun nakit ve yatırımından fazla; önce borcu düşünmek daha mantıklı olabilir."),
  CEILING_RESERVE: tx("Risk tavanın düşük: acil durum fonun 3 aylık giderini karşılamıyor."),
  CEILING_NO_SURPLUS: tx("Risk tavanın düşük: aylık artan paran yok."),
  CEILING_DEBT: tx("Risk tavanın en çok orta: taksitlerin gelirinin %36'sını ya da net borcun 3 yıllık gelirini aşıyor."),
  CEILING_IMPATIENCE: tx("Risk tavanın bir kademe düşürüldü: yatırım sabrın düşük (4–5)."),
  RISK_CEILING_REACHED: tx("Riskli varlıkların toplamı, seçtiğin risk seviyesinin sınırında."),
};

const REPLACED = /^EXCLUDED_ASSET_REPLACED:([A-Z0-9_]{1,24})->([A-Z0-9_]{1,24})$/;
const FOCUS = /^FOCUS:([A-Z0-9_]{1,24})$/;
const PUBLISHED = /^PUBLISHED_ALLOCATION:[A-Z0-9_]{1,24}:(\d{4})-(\d{2})$/;

// null for an unknown code. The AI service drops unknown codes from its explanation; the portfolio page lists them
// as the raw code (escaped by React), so a new service code is visible until it gets a Turkish sentence here.
export function portfolioReasonLabel(code: string): string | null {
  const replaced = REPLACED.exec(code);
  if (replaced) return tx("İstemediğin {0} yerine {1} kondu.", assetLabel(replaced[1]), assetLabel(replaced[2]));
  const focus = FOCUS.exec(code);
  if (focus) return tx("{0}: seçtiğin varlık.", assetLabel(focus[1]));
  const published = PUBLISHED.exec(code);
  if (published) return tx("Kurumun {0}.{1} döneminde yayımladığı dağılım.", published[2], published[1]);
  return PORTFOLIO_REASON_LABELS[code] ?? null;
}

// ---- monthly payments (Finance Profile) and spending (Notification Service) ----------------------------------------

export const PAYMENT_CATEGORY_LABELS: Record<MonthlyPaymentCategory, { label: string; hint: string; namePlaceholder: string }> = {
  RENT: { label: tx("Kira"), hint: tx("Ev ya da iş yeri kirası."), namePlaceholder: tx("Ev kirası") },
  HOME: { label: tx("Ev"), hint: tx("Aidat, bakım ve diğer ev giderleri."), namePlaceholder: tx("Aidat") },
  CAR: { label: tx("Araba"), hint: tx("Yakıt, sigorta, otopark, bakım. Taşıt kredisini Kredi'ye yaz."), namePlaceholder: tx("Kasko") },
  BILLS: { label: tx("Fatura"), hint: tx("Elektrik, su, doğalgaz, internet, telefon; her birini ayrı ekleyebilirsin."), namePlaceholder: tx("Elektrik") },
  CREDIT: { label: tx("Kredi"), hint: tx("İhtiyaç, konut, taşıt kredisi ve kart taksitleri."), namePlaceholder: tx("İhtiyaç kredisi") },
  OTHER: { label: tx("Diğer"), hint: tx("Market, ulaşım, okul gibi giderler. Günü yoksa ay içine yayılmış sayılır."), namePlaceholder: tx("Market") },
};

export const SPENDING_CATEGORY_LABELS: Record<SpendingCategory, string> = {
  FOOD: tx("Yemek ve market"),
  SHOPPING: tx("Alışveriş"),
  TRANSPORT: tx("Ulaşım"),
  ENTERTAINMENT: tx("Eğlence"),
  HEALTH: tx("Sağlık"),
  EDUCATION: tx("Eğitim"),
  TRAVEL: tx("Seyahat"),
  OTHER: tx("Diğer"),
};
