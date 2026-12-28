import { PortfolioError, type InstitutionStyle, type PortfolioErrorCode, type PortfolioOption, type RiskLevel } from "../api/portfolioApi";
import { errorText, type Lang, type Strings } from "./index";

// Texts of the Portfolio screen, Turkish (default) and English; `en` has the type of `tr`. Same Turkish wording as the
// web (web-react lib/labels.ts, components/portfolio). Server texts (institution descriptions, sources, the Coach's
// explanation) are shown as they come.

// "10" -> "10", 12.5 -> "12,5" (tr) / "12.5" (en); display only, the numbers are the service's
function decimal(value: number, separator: string): string {
  const rounded = Math.round(value * 10) / 10;
  return String(rounded).replace(".", separator);
}

const MONTHS_TR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
const MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

// "2026-10" -> "Ekim 2026"; anything else is shown as it came
const period = (months: string[]) => (value: string | null | undefined) => {
  const match = /^(\d{4})-(\d{2})$/.exec(value ?? "");
  const month = match ? months[Number(match[2]) - 1] : undefined;
  return match && month ? `${month} ${match[1]}` : (value ?? "");
};

const ASSETS_TR: Record<string, string> = {
  GOLD: "Altın",
  SILVER: "Gümüş",
  TRY_DEPOSIT: "TL mevduat",
  TRY_BOND: "TL tahvil",
  BOND: "Tahvil",
  SPX: "S&P 500 endeksi",
  NDQ: "Nasdaq endeksi",
  BIST: "BIST 100 endeksi",
  BIST100: "BIST 100 endeksi",
  EUR: "Euro",
  USD: "Dolar",
  NVDA: "Nvidia hissesi",
  BTC: "Bitcoin",
  ETH: "Ethereum",
  OIL: "Petrol",
  AI_STOCKS: "Yapay zekâ şirketleri hisseleri",
  TRY_EQUITY: "TL hisse",
  FOREIGN_EQUITY: "Yabancı hisse",
  CONSERVATIVE_FUND: "Temkinli değişken fon",
  EUROBOND: "Eurobond",
  EQUITY: "Hisse",
  CASH_REPO: "Nakit ve ters repo",
  OTHER_FUNDS: "Diğer fon payları",
};

const ASSETS_EN: Record<string, string> = {
  GOLD: "Gold",
  SILVER: "Silver",
  TRY_DEPOSIT: "TRY deposit",
  TRY_BOND: "TRY bond",
  BOND: "Bond",
  SPX: "S&P 500 index",
  NDQ: "Nasdaq index",
  BIST: "BIST 100 index",
  BIST100: "BIST 100 index",
  EUR: "Euro",
  USD: "US dollar",
  NVDA: "Nvidia stock",
  BTC: "Bitcoin",
  ETH: "Ethereum",
  OIL: "Oil",
  AI_STOCKS: "AI company stocks",
  TRY_EQUITY: "TRY equity",
  FOREIGN_EQUITY: "Foreign equity",
  CONSERVATIVE_FUND: "Conservative variable fund",
  EUROBOND: "Eurobond",
  EQUITY: "Equity",
  CASH_REPO: "Cash and reverse repo",
  OTHER_FUNDS: "Other fund shares",
};

const REASONS_TR: Record<string, string> = {
  IQ_TILT_TO_SAFE_ASSETS: "Finansal IQ'na göre dağılım daha güvenli varlıklara kaydırıldı.",
  RESERVE_FIRST: "Önce 3 aylık acil durum fonunu tamamla; şimdilik yatırılabilir payın 0.",
  RISK_CAPPED_BY_IQ: "Seçebileceğin risk seviyesi Finansal IQ'nla sınırlandı.",
  NO_MONTHLY_SURPLUS: "Aylık artan paran yok.",
  DEBT_FIRST: "Borcun nakit ve yatırımından fazla; önce borcu düşünmek daha mantıklı olabilir.",
  CEILING_RESERVE: "Risk tavanın düşük: acil durum fonun 3 aylık giderini karşılamıyor.",
  CEILING_NO_SURPLUS: "Risk tavanın düşük: aylık artan paran yok.",
  CEILING_DEBT: "Risk tavanın en çok orta: taksitlerin gelirinin %36'sını ya da net borcun 3 yıllık gelirini aşıyor.",
  CEILING_IMPATIENCE: "Risk tavanın bir kademe düşürüldü: yatırım sabrın düşük (4–5).",
  RISK_CEILING_REACHED: "Riskli varlıkların toplamı, seçtiğin risk seviyesinin sınırında.",
};

const REASONS_EN: Record<string, string> = {
  IQ_TILT_TO_SAFE_ASSETS: "Based on your Financial IQ, the allocation was shifted towards safer assets.",
  RESERVE_FIRST: "Complete a 3-month emergency fund first; for now your investable share is 0.",
  RISK_CAPPED_BY_IQ: "The risk level you can choose is capped by your Financial IQ.",
  NO_MONTHLY_SURPLUS: "You have no monthly surplus.",
  DEBT_FIRST: "Your debt is larger than your cash and investments; dealing with the debt first may make more sense.",
  CEILING_RESERVE: "Your risk ceiling is low: your emergency fund does not cover 3 months of expenses.",
  CEILING_NO_SURPLUS: "Your risk ceiling is low: you have no monthly surplus.",
  CEILING_DEBT: "Your risk ceiling is at most medium: installments exceed 36% of income or net debt exceeds 3 years of income.",
  CEILING_IMPATIENCE: "Your risk ceiling was lowered one level: your investment patience is low (4–5).",
  RISK_CEILING_REACHED: "Risky assets in total are at the limit of the risk level you chose.",
};

const REPLACED = /^EXCLUDED_ASSET_REPLACED:([A-Z0-9_]{1,24})->([A-Z0-9_]{1,24})$/;
const FOCUS = /^FOCUS:([A-Z0-9_]{1,24})$/;
const PUBLISHED = /^PUBLISHED_ALLOCATION:[A-Z0-9_]{1,24}:(\d{4})-(\d{2})$/;

const assetTr = (code: string) => ASSETS_TR[code] ?? code;
const assetEn = (code: string) => ASSETS_EN[code] ?? code;

const tr = {
  title: "Portföy",
  intro: "Portföy türünü ve risk seviyeni seç; dağılımı Portföy servisi hesaplar, koç açıklar.",
  retry: "Tekrar dene",
  loadingIq: "Finansal IQ yükleniyor…",
  iqLoadFailed: "Finansal IQ sonucun yüklenemedi",
  noIqTitle: "Önce Finansal IQ skorunu hesapla",
  noIqText:
    "Portföy seçenekleri ve risk tavanı Finansal IQ skoruna göre belirlenir. Profil sekmesinde profilini doldurup skorunu hesapladıktan sonra buraya dön.",
  yourIq: "Finansal IQ'n",
  lastCalculated: (date: string) => `Son hesaplama ${date}. Risk tavanın bu skora göre belirlenir.`,

  // step 1
  step1Title: "1. Portföy türünü seç",
  step1Subtitle: "Dört seçenekten birini seç; dağılımı Portföy servisi hesaplar.",
  options: {
    INSTITUTION: {
      code: "4.1",
      title: "Kurum tarzı portföy",
      description: "Üç kurumun kendi yayımladığı dağılımlardan biri; kaynağı ve dönemiyle.",
    },
    CUSTOM: {
      code: "4.2",
      title: "Kendi seçtiğin alana odaklı portföy",
      description: "İlgilendiğin alanları seç; dağılım o alanlara ağırlık verir.",
    },
    STANDARD: {
      code: "4.3",
      title: "Standart dengeli sepet",
      description: "Farklı varlıklardan oluşan standart sepet; istemediğin varlıkların yerine alternatif konur.",
    },
    AINVEST: {
      code: "4.4",
      title: "AInvest önerisi (geçmiş verilerle test edilmiş kural tabanlı öneri)",
      description:
        "Geçmiş verilerle test edilen kural tabanlı algoritmanın Bitcoin'deki sanal işlemleri; işlem başı risk Finansal IQ'na göre.",
    },
  } satisfies Record<PortfolioOption, { code: string; title: string; description: string }>,
  optionsLoadFailed: "Portföy seçenekleri yüklenemedi",
  unavailableNote: "Henüz seçilemiyor.",
  ainvestUnavailable: "AInvest önerisi henüz bir portföy türü olarak seçilemiyor; koşullu piyasa planları Piyasa sekmesinde.",
  ainvestDetails:
    "AInvest önerisi bir dağılım değil: kural tabanlı algoritmanın Bitcoin'de (Binance BTCUSDT perp) açtığı sanal işlemlerdir; gerçek emir gönderilmez. Tek işlemde riske edilen para Finansal IQ'na göre kasanın %1–3'üdür. Sanal kasa, açık ve kapanan işlemler Piyasa sekmesinde.",
  institutionStyleLabel: "Kurum tarzı",
  styles: {
    ZIRAAT: {
      title: "Aktif yönetilen değişken fon (Ziraat)",
      description: "Yöneticinin piyasaya göre ağırlık değiştirdiği değişken fonların dağılımı.",
    },
    ISBANK: {
      title: "Çok varlıklı fon sepeti (İş Bankası)",
      description: "TL borçlanma, TL hisse, yabancı hisse, altın ve eurobond fonlarından oluşan sepet.",
    },
    YAPIKREDI: {
      title: "Mevduat temelli paket (Yapı Kredi)",
      description: "Paranın bir kısmı vadeli mevduatta durur, kalanı fon sepetine gider; risk arttıkça fon payı artar.",
    },
  } satisfies Record<InstitutionStyle, { title: string; description: string }>,
  // the service's own style names and descriptions are Turkish: shown in Turkish only
  useServiceStyleText: true,
  styleNoInfo: "Dağılım, kurumun kendi yayımladığı fon dağılımından alınır; kaynağı ve dönemi öneride yazar.",
  source: (name: string, when: string) => `Kaynak: ${name}${when ? `, ${when}` : ""}`,
  period: period(MONTHS_TR),
  focusLegend: "Odaklanmak istediğin alanlar",
  focusHint: "Birden fazla seçebilirsin; en az bir alan gerekli.",
  excludedLegend: "Sepette istemediğin varlıklar",
  excludedHint: "İşaretlediğin varlıkların yerine Portföy servisi bir alternatif koyar (ör. Bitcoin yerine altın).",
  asset: assetTr,
  // the service's Turkish asset label wins in Turkish
  useServiceAssetLabel: true,

  // step 2
  step2Title: "2. Risk seviyeni seç",
  step2Subtitle: "Finansal IQ'n ve finansal durumun, seçebileceğin en yüksek seviyeyi belirler.",
  riskTitles: { LOW: "Düşük", MEDIUM: "Orta", HIGH: "Yüksek" } satisfies Record<RiskLevel, string>,
  levels: { LOW: "düşük", MEDIUM: "orta", HIGH: "yüksek" } satisfies Record<RiskLevel, string>,
  riskDescriptions: {
    LOW: "Daha az dalgalanma; korunaklı varlıklara ağırlık.",
    MEDIUM: "Korunaklı ve dalgalı varlıklar arasında denge.",
    HIGH: "Daha çok dalgalanma; getiri beklentisi de kayıp riski de daha yüksek.",
  } satisfies Record<RiskLevel, string>,
  locked: "Kilitli",
  ceilingNote: (ceiling: RiskLevel): string =>
    ceiling === "HIGH"
      ? "Finansal IQ segmentin üç risk seviyesinin hepsine izin veriyor."
      : `IQ segmentin şu an en fazla ${tr.levels[ceiling]} seviyesine izin veriyor; skorun yükseldikçe açılır.`,
  serviceCeilingNote: (segment: RiskLevel, maxRisk: RiskLevel): string =>
    `IQ segmentin ${tr.levels[segment]}, ama risk tavanın şu an ${tr.levels[maxRisk]}: aşağıdaki nedenler tavanı düşürüyor.`,

  // step 3
  step3Title: "3. Yatırılabilir tutarın",
  step3Subtitle: "Öneriyi hesaplamadan önce, Portföy servisinin bu tutarları nasıl bulduğu adım adım.",
  investableShare: "Yatırılabilir pay",
  perMonth: "Her ay",
  oneTime: "Tek seferlik",
  percent: (value: number) => `%${decimal(value, ",")}`,
  stepShareTitle: "Yatırılabilir pay",
  stepShare: (iq: number, share: string, reserveFirst: boolean) =>
    `Finansal IQ'n ${iq}; pay IQ − 30 kuralıyla belirlenir (en az %0, en çok %70)${reserveFirst ? ", ama acil durum fonun tamamlanana kadar 0'dır" : ""} → ${share}.`,
  stepSurplusTitle: "Aylık artı",
  stepSurplus: (income: string, expenses: string, debt: string, surplus: string, share: string, monthly: string) =>
    `Gelir ${income} − gider ${expenses} − taksit ${debt} = ${surplus}. Pay (${share}) uygulanınca → her ay ${monthly}.`,
  stepReserveTitle: "Acil durum fonu",
  stepReserve: (months: number, fund: string, reserve: string) =>
    `${months} aylık gider = ${fund}. Acil fon kontrolünde nakdin tamamı ve yatırımlarının yarısı sayılır: ${reserve}.`,
  stepFreeCashTitle: "Serbest nakit",
  stepFreeCash: (cash: string, free: string, share: string, oneTime: string) =>
    `Nakdin ${cash}; acil durum fonunun üstünde kalan ${free}. Pay (${share}) uygulanınca → tek seferlik ${oneTime}.`,

  // choice summary and compute
  readyTitle: "Seçimin hazır",
  missingTitle: "Seçimin eksik",
  missingOption: "portföy türü",
  missingStyle: "kurum tarzı",
  missingFocus: "en az bir odak alanı",
  missingRisk: "risk seviyesi",
  missing: (items: string[]) => `Eksik: ${items.join(", ")}.`,
  riskSuffix: (level: string) => `${level} risk`,
  ainvestNoProposal: "AInvest önerisi bir dağılım değil; algoritmanın sanal işlemleri Piyasa sekmesinde.",
  computeHint: "Öneriyi hesapla dediğinde seçimin Portföy servisine kaydedilir ve dağılımı servis hesaplar.",
  compute: "Öneriyi hesapla",
  computeFailed: "Öneri hesaplanamadı",

  // proposal
  proposalTitle: "Öneri",
  proposalSubtitle: "Portföy servisinin hesapladığı son önerin.",
  loadingProposal: "Öneri yükleniyor…",
  proposalLoadFailed: "Öneri yüklenemedi",
  noProposalTitle: "Henüz önerin yok",
  noProposalText: "Portföy türünü ve risk seviyeni seçtikten sonra Portföy servisi önerini hesaplar.",
  staleTitle: "Önerin eski bir skora dayanıyor",
  staleText: "Finansal IQ'n bu öneri hazırlandıktan sonra yeniden hesaplandı. Güncel bir öneri oluşturmadan bu dağılımı kullanma.",
  basedOnTitle: "Dayandığı Finansal IQ",
  score: "Skor",
  segment: "Segment",
  calculatedAt: "Hesaplandığı tarih",
  scoringVersion: "Skor kuralı sürümü",
  appliedRule: "Uygulanan kural",
  riskTitle: "Risk",
  riskChosen: "Seçilen",
  riskMaxAllowed: "İzin verilen en yüksek",
  yourChoices: (summary: string) => `Seçimlerin: ${summary}`,
  focusSummary: (assets: string) => `odak: ${assets}`,
  excludedSummary: (assets: string) => `istenmeyen: ${assets}`,
  investableTitle: "Yatırılabilir",
  investableNote: "Pay, aylık artana ve 3 aylık acil durum fonunun üstündeki nakde uygulanır. Hesabı Portföy servisi yapar.",
  allocationTitle: "Dağılım",
  other: "Diğer",
  oneTimeAmount: (amount: string) => `tek seferlik ${amount}`,
  reasonsTitle: "Gerekçeler",
  reasonUnknown: "(açıklaması henüz yok)",
  reason: (code: string): string | null => {
    const replaced = REPLACED.exec(code);
    if (replaced) return `İstemediğin ${assetTr(replaced[1])} yerine ${assetTr(replaced[2])} kondu.`;
    const focus = FOCUS.exec(code);
    if (focus) return `${assetTr(focus[1])}: seçtiğin varlık.`;
    const published = PUBLISHED.exec(code);
    if (published) return `Kurumun ${published[2]}.${published[1]} döneminde yayımladığı dağılım.`;
    return REASONS_TR[code] ?? null;
  },
  serviceBadge: "Portföy servisi",
  proposalDate: (date: string) => `Öneri tarihi ${date}`,

  // coach
  coachTitle: "Koçun açıklaması",
  coachExplain: "Koç açıklasın",
  explainAgain: "Yeniden açıkla",
  explaining: "Koç açıklıyor… yerel model 5–20 saniye sürebilir.",
  explainFailed: "Açıklama alınamadı",
  explainedService: "Portföy servisindeki önerin açıklandı",
  explainStaleText: "Öneri, son Finansal IQ'ndan önceki bir skorla hesaplandığı için açıklanmadı; aşağıda nedeni yazıyor.",

  errors: {
    loadIqFailed: "Son Finansal IQ sonucu yüklenemedi.",
    loadOptionsFailed: "Portföy seçenekleri yüklenemedi.",
    loadPreferencesFailed: "Kayıtlı portföy seçimin yüklenemedi.",
    loadProposalFailed: "Portföy önerisi yüklenemedi.",
    saveChoiceFailed: "Seçimin kaydedilemedi.",
    computeFailed: "Öneri hesaplanamadı.",
  } satisfies Record<PortfolioErrorCode, string>,  // ---- returns of the assets in Turkey (informational card) ----
  trAssets: {
    title: "Türkiye'de hangi varlık ne kazandırdı?",
    intro: "Bir varlığa konan 1 TL'nin seçtiğin dönemde ne olduğu: TL olarak ve enflasyondan sonra. Varlık seçersen eşit ağırlıklı sepetini de görürsün.",
    period: (years: number) => `Son ${years} yıl`,
    loading: "Getiriler yükleniyor…",
    empty: "Portföy servisinde varlık getirileri henüz hesaplanmamış.",
    summary: (years: number, until: string, inflation: string) =>
      `Son ${years} yıl, ${until} sonuna kadar. Bu sürede fiyatlar ${inflation} arttı (TÜİK TÜFE). Enflasyondan sonra ×1'in üstü alım gücünün arttığını, altı eridiğini gösterir.`,
    lumpTitle: "Bir kerede yatırılan 1 TL",
    monthlyTitle: "Her ay düzenli yatıran",
    monthlyNote: "Dönem boyunca her ay sonunda aynı tutarı koyan biri: dönem sonundaki değer ÷ koyduğu para.",
    asset: "Varlık",
    nominal: "TL olarak",
    real: "Enflasyondan sonra",
    // the narrow four-column table: "Enflasyondan" does not fit its column and broke mid-word
    realShort: "Enflasyon sonrası",
    realYearly: "Yıllık reel",
    pickTitle: "Sepetin için varlık seç",
    basketTitle: "Seçtiğin sepet (eşit ağırlık)",
    basket: (names: string, lump: string, lumpReal: string, monthly: string, monthlyReal: string) =>
      `${names}: bir kerede yatırılan 1 TL ${lump}, enflasyondan sonra ${lumpReal}. Her ay düzenli yatıranda ${monthly}, enflasyondan sonra ${monthlyReal}.`,
    missing: (list: string) => `Bu dönemde verisi olmayan: ${list}.`,
    // no case suffix after the date: it would depend on how the year is read out
    since: (name: string, since: string) => `${name} (veri başlangıcı: ${since})`,
    sources: (list: string) => `Kaynak: ${list}. Hisse endekslerinde temettüler dahil değil.`,
  },
};

export type PortfolioStrings = typeof tr;

const en: PortfolioStrings = {
  title: "Portfolio",
  intro: "Choose a portfolio type and your risk level; the Portfolio service computes the allocation and the Coach explains it.",
  retry: "Try again",
  loadingIq: "Loading Financial IQ…",
  iqLoadFailed: "Your Financial IQ result could not be loaded",
  noIqTitle: "Calculate your Financial IQ first",
  noIqText:
    "Portfolio options and the risk ceiling depend on your Financial IQ. Fill in your profile on the Profile tab, calculate your score, then come back here.",
  yourIq: "Your Financial IQ",
  lastCalculated: (date: string) => `Last calculated ${date}. Your risk ceiling follows this score.`,

  step1Title: "1. Choose a portfolio type",
  step1Subtitle: "Pick one of the four options; the Portfolio service computes the allocation.",
  options: {
    INSTITUTION: {
      code: "4.1",
      title: "Institution-style portfolio",
      description: "One of the allocations published by three institutions, with its source and period.",
    },
    CUSTOM: {
      code: "4.2",
      title: "Portfolio focused on areas you choose",
      description: "Pick the areas you are interested in; the allocation leans towards them.",
    },
    STANDARD: {
      code: "4.3",
      title: "Standard balanced basket",
      description: "A standard basket of different assets; assets you don't want are replaced by alternatives.",
    },
    AINVEST: {
      code: "4.4",
      title: "AInvest proposal (rule-based, tested on historical data)",
      description: "Virtual Bitcoin trades of a rule-based algorithm tested on historical data; the risk per trade follows your Financial IQ.",
    },
  },
  optionsLoadFailed: "Portfolio options could not be loaded",
  unavailableNote: "Not selectable yet.",
  ainvestUnavailable: "The AInvest proposal cannot be chosen as a portfolio type yet; conditional market plans are on the Market tab.",
  ainvestDetails:
    "The AInvest proposal is not an allocation: it is the virtual trades the rule-based algorithm opens on Bitcoin (Binance BTCUSDT perp); no real orders are sent. The money risked per trade is 1–3% of the account, depending on your Financial IQ. The virtual account, open and closed trades are on the Market tab.",
  institutionStyleLabel: "Institution style",
  styles: {
    ZIRAAT: {
      title: "Actively managed variable fund (Ziraat)",
      description: "The allocation of variable funds whose manager shifts the weights with the market.",
    },
    ISBANK: {
      title: "Multi-asset fund basket (İş Bankası)",
      description: "A basket of TRY bond, TRY equity, foreign equity, gold and eurobond funds.",
    },
    YAPIKREDI: {
      title: "Deposit-based package (Yapı Kredi)",
      description: "Part of the money stays in a time deposit, the rest goes to a fund basket; the fund share grows with risk.",
    },
  },
  useServiceStyleText: false,
  styleNoInfo: "The allocation is taken from the fund allocation the institution publishes; its source and period are shown with the proposal.",
  source: (name: string, when: string) => `Source: ${name}${when ? `, ${when}` : ""}`,
  period: period(MONTHS_EN),
  focusLegend: "Areas you want to focus on",
  focusHint: "You can pick several; at least one is required.",
  excludedLegend: "Assets you don't want in the basket",
  excludedHint: "The Portfolio service replaces the assets you tick with an alternative (e.g. gold instead of Bitcoin).",
  asset: assetEn,
  useServiceAssetLabel: false,

  step2Title: "2. Choose your risk level",
  step2Subtitle: "Your Financial IQ and financial situation set the highest level you can choose.",
  riskTitles: { LOW: "Low", MEDIUM: "Medium", HIGH: "High" },
  levels: { LOW: "low", MEDIUM: "medium", HIGH: "high" },
  riskDescriptions: {
    LOW: "Less volatility; weighted towards safer assets.",
    MEDIUM: "A balance between safer and more volatile assets.",
    HIGH: "More volatility; both the expected return and the risk of loss are higher.",
  },
  locked: "Locked",
  ceilingNote: (ceiling: RiskLevel): string =>
    ceiling === "HIGH"
      ? "Your Financial IQ segment allows all three risk levels."
      : `Your IQ segment currently allows at most ${en.levels[ceiling]}; more opens up as your score rises.`,
  serviceCeilingNote: (segment: RiskLevel, maxRisk: RiskLevel): string =>
    `Your IQ segment is ${en.levels[segment]}, but your risk ceiling is currently ${en.levels[maxRisk]}: the reasons below lower it.`,

  step3Title: "3. Your investable amount",
  step3Subtitle: "Before computing a proposal: how the Portfolio service arrives at these amounts, step by step.",
  investableShare: "Investable share",
  perMonth: "Per month",
  oneTime: "One-time",
  percent: (value: number) => `${decimal(value, ".")}%`,
  stepShareTitle: "Investable share",
  stepShare: (iq: number, share: string, reserveFirst: boolean) =>
    `Your Financial IQ is ${iq}; the share follows the IQ − 30 rule (min 0%, max 70%)${reserveFirst ? ", but stays 0 until your emergency fund is complete" : ""} → ${share}.`,
  stepSurplusTitle: "Monthly surplus",
  stepSurplus: (income: string, expenses: string, debt: string, surplus: string, share: string, monthly: string) =>
    `Income ${income} − expenses ${expenses} − installments ${debt} = ${surplus}. Applying the share (${share}) → ${monthly} per month.`,
  stepReserveTitle: "Emergency fund",
  stepReserve: (months: number, fund: string, reserve: string) =>
    `${months} months of expenses = ${fund}. The emergency fund check counts all your cash and half of your investments: ${reserve}.`,
  stepFreeCashTitle: "Free cash",
  stepFreeCash: (cash: string, free: string, share: string, oneTime: string) =>
    `Your cash is ${cash}; ${free} is above the emergency fund. Applying the share (${share}) → ${oneTime} one-time.`,

  readyTitle: "Your choice is ready",
  missingTitle: "Your choice is incomplete",
  missingOption: "portfolio type",
  missingStyle: "institution style",
  missingFocus: "at least one focus area",
  missingRisk: "risk level",
  missing: (items: string[]) => `Missing: ${items.join(", ")}.`,
  riskSuffix: (level: string) => `${level} risk`,
  ainvestNoProposal: "The AInvest proposal is not an allocation; the algorithm's virtual trades are on the Market tab.",
  computeHint: "When you tap Compute, your choice is saved at the Portfolio service and the service computes the allocation.",
  compute: "Compute proposal",
  computeFailed: "The proposal could not be computed",

  proposalTitle: "Proposal",
  proposalSubtitle: "Your latest proposal computed by the Portfolio service.",
  loadingProposal: "Loading proposal…",
  proposalLoadFailed: "The proposal could not be loaded",
  noProposalTitle: "No proposal yet",
  noProposalText: "Once you choose a portfolio type and a risk level, the Portfolio service computes your proposal.",
  staleTitle: "Your proposal is based on an older score",
  staleText: "Your Financial IQ was recalculated after this proposal was made. Compute a new proposal before using this allocation.",
  basedOnTitle: "Based on Financial IQ",
  score: "Score",
  segment: "Segment",
  calculatedAt: "Calculated on",
  scoringVersion: "Scoring rules version",
  appliedRule: "Applied rule",
  riskTitle: "Risk",
  riskChosen: "Chosen",
  riskMaxAllowed: "Highest allowed",
  yourChoices: (summary: string) => `Your choices: ${summary}`,
  focusSummary: (assets: string) => `focus: ${assets}`,
  excludedSummary: (assets: string) => `excluded: ${assets}`,
  investableTitle: "Investable",
  investableNote:
    "The share is applied to the monthly surplus and to the cash above a 3-month emergency fund. The Portfolio service does the math.",
  allocationTitle: "Allocation",
  other: "Other",
  oneTimeAmount: (amount: string) => `one-time ${amount}`,
  reasonsTitle: "Reasons",
  reasonUnknown: "(no description yet)",
  reason: (code: string): string | null => {
    const replaced = REPLACED.exec(code);
    if (replaced) return `${assetEn(replaced[1])}, which you didn't want, was replaced by ${assetEn(replaced[2])}.`;
    const focus = FOCUS.exec(code);
    if (focus) return `${assetEn(focus[1])}: an asset you chose.`;
    const published = PUBLISHED.exec(code);
    if (published) return `The allocation the institution published for ${MONTHS_EN[Number(published[2]) - 1] ?? published[2]} ${published[1]}.`;
    return REASONS_EN[code] ?? null;
  },
  serviceBadge: "Portfolio service",
  proposalDate: (date: string) => `Proposal date ${date}`,

  coachTitle: "Coach's explanation",
  coachExplain: "Coach, explain this",
  explainAgain: "Explain again",
  explaining: "The Coach is explaining… the local model can take 5–20 seconds.",
  explainFailed: "No explanation could be loaded",
  explainedService: "Your proposal at the Portfolio service was explained",
  explainStaleText: "The proposal was computed from a score older than your latest Financial IQ, so it was not explained; the reason is below.",

  errors: {
    loadIqFailed: "Your latest Financial IQ result could not be loaded.",
    loadOptionsFailed: "Portfolio options could not be loaded.",
    loadPreferencesFailed: "Your saved portfolio choice could not be loaded.",
    loadProposalFailed: "The portfolio proposal could not be loaded.",
    saveChoiceFailed: "Your choice could not be saved.",
    computeFailed: "The proposal could not be computed.",
  },  // ---- returns of the assets in Turkey (informational card) ----
  trAssets: {
    title: "Which asset earned what in Turkey?",
    intro: "What 1 TL put into an asset became over the chosen period: in TL and after inflation. Pick assets to see their equal-weight basket.",
    period: (years: number) => `Last ${years} yr`,
    loading: "Loading returns…",
    empty: "The Portfolio service has not computed the asset returns yet.",
    summary: (years: number, until: string, inflation: string) =>
      `Last ${years} years, to the end of ${until}. Prices rose ${inflation} over this time (TÜİK CPI). After inflation, above ×1 means purchasing power grew, below means it shrank.`,
    lumpTitle: "1 TL invested at once",
    monthlyTitle: "Investing every month",
    monthlyNote: "Someone putting the same amount in at the end of every month: value at the end ÷ money put in.",
    asset: "Asset",
    nominal: "In TL",
    real: "After inflation",
    realShort: "After inflation",
    realYearly: "Real per year",
    pickTitle: "Pick assets for your basket",
    basketTitle: "Your basket (equal weights)",
    basket: (names: string, lump: string, lumpReal: string, monthly: string, monthlyReal: string) =>
      `${names}: 1 TL invested at once became ${lump}, ${lumpReal} after inflation. Investing every month: ${monthly}, ${monthlyReal} after inflation.`,
    missing: (list: string) => `No data for this period: ${list}.`,
    since: (name: string, since: string) => `${name} (data from ${since})`,
    sources: (list: string) => `Source: ${list}. Stock indices exclude dividends.`,
  },
};

export const portfolioStrings: Record<Lang, PortfolioStrings> = { tr, en };

// a Portfolio error: the service's own message as sent, else this file's text; every other error goes to errorText
export function portfolioErrorText(t: Strings, p: PortfolioStrings, err: unknown): string {
  if (err instanceof PortfolioError) return err.serverMessage ?? p.errors[err.code];
  return errorText(t, err);
}
