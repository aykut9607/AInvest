// Turkish labels and number formats of the 4.4 (market) screens. Ported from Aykut's src/portfolio/text.ts.
import type { MarketKind } from "../../types/market";

const number = (digits: number) => new Intl.NumberFormat("tr-TR", { minimumFractionDigits: digits, maximumFractionDigits: digits });
const two = number(2);

export const usd = (v: number, digits = 2) => `${number(digits).format(v)} $`;
export const signedUsd = (v: number) => `${v < 0 ? "−" : "+"}${two.format(Math.abs(v))} $`;
export const percent = (v: number, digits = 0) => `%${number(digits).format(v)}`;
export const signed = (v: number, digits = 2) => `${v < 0 ? "−" : "+"}${number(digits).format(Math.abs(v))}`;
export const price = (v: number) => two.format(v);
export const plain = (v: number, digits = 1) => number(digits).format(v);
// a p value as the research reports write it: "< 0,001", "0,006", "0,18"; "–" when there is none
export const pValue = (p: number | null) => (p === null ? "–" : p < 0.001 ? "< 0,001" : number(p < 0.01 ? 3 : 2).format(p));

// a time without a zone is UTC
export const date = (iso: string) =>
  new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(iso) ? iso : `${iso}Z`).toLocaleString("tr-TR", {
    day: "numeric",
    month: "long",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
export const day = (seconds: number) =>
  new Date(seconds * 1000).toLocaleDateString("tr-TR", { day: "2-digit", month: "2-digit", year: "numeric" });

export const KINDS: MarketKind[] = ["SCALP", "SCALP_SWING", "SWING"];
export const KIND: Record<MarketKind, string> = { SCALP: "Scalp", SCALP_SWING: "Scalp · swing ihtimalli", SWING: "Swing" };
export const ASSET: Record<string, string> = { BTC: "Bitcoin", GOLD: "Altın", SPX: "S&P 500", ALL: "Üçü tek kasada" };
export const DIRECTION: Record<string, string> = { LONG: "Uzun (long)", SHORT: "Kısa (short)" };

export const assetName = (code: string) => ASSET[code] ?? code;

// The algorithm's setup codes (v1, H, M2, ...) are internal names of the research: the screens never show them.
export const kindName = (code: string) => KIND[code as MarketKind] ?? code;

// a profit zone or exit reason code as text ("HALF_AT_SCALP_TP", "TREND_5.618", "STOP", ...)
export function zone(kind: string): string {
  if (kind.startsWith("HALF_AT_")) return `Yarı kâr (${zone(kind.slice(8))})`;
  const known: Record<string, string> = {
    HALF: "Yarı kâr (+%50)",
    SCALP_TP: "Scalp TP",
    MARKET_SELL: "Market sell",
    STOP: "Stop",
    ENTRY_STOP: "Girişte stop (başabaş)",
    PROFIT_STOP: "Kârda stop",
    ENTRY: "Giriş",
    TIME_EXIT: "Süre doldu",
    TIME_LIMIT: "Süre sınırı",
    LIFE_END: "Kurulumun ömrü bitti",
    WEEK_END: "Hafta bitti",
    FILL_CANDLE_STOP: "Dolum mumunda stop",
  };
  if (known[kind]) return known[kind];
  // the algorithm's targets: TP_1.5R -> "Kâr 1,5R", TARGET_0.382 -> "Hedef 0,382"
  if (kind.startsWith("TP_")) return `Kâr ${kind.slice(3).replace(".", ",")}`;
  if (kind.startsWith("TARGET_")) return `Hedef ${kind.slice(7).replace(".", ",")}`;
  return kind.replace("TREND_", "Trend ").replace(".", ",");
}

// the short name of a profit target in the trades table: TP_1.5R -> "1,5R"
export const targetName = (kind: string) => (kind.startsWith("TP_") ? kind.slice(3).replace(".", ",") : zone(kind));

// "Category|rule|variant" -> "rule (variant)"; the research's source codes (M1, M2, ...) are left out:
// "Kaynak|M1 Pazartesi aralığı|sapma" -> "Pazartesi aralığı (sapma)"
export function rule(tag: string): string {
  const [, raw = "", variant = ""] = tag.split("|");
  const name = raw.replace(/^M\d+\s+/, "");
  return variant ? `${name} (${variant})` : name || tag;
}

export const FRAMES = ["15m", "30m", "45m", "1h", "2h", "4h", "6h", "12h", "1d", "3d", "1w", "1M"];

export const TEXT = {
  description:
    "Kural tabanlı 4.4 algoritmasının BTC'deki sanal işlemleri (Binance BTCUSDT perp): ne zaman, kaç parayla açıldı, nerede kâr aldı ya da stop oldu, kasa ne oldu.",
  loading: "Piyasa verisi yükleniyor…",
  loadError: "Piyasa verisi yüklenemedi",
  refresh: "Yenile",
  noPlanTitle: "Henüz plan yok",
  noPlanText: "Algoritmanın bütün koşulları sağlanınca motorun açtığı ilk sanal işlem burada görünecek.",
  noOpenText: "Şu an açık sanal işlem yok. Motor her 15 dakikada bir bakıyor.",
  noStatsTitle: "Henüz kapanan işlem yok",
  noStatsText: "İlk işlem kapanınca başarı oranı, çıkış türleri ve hangi onayın nasıl gittiği burada görünür.",
  noBacktestTitle: "Geçmiş test yok",
  noBacktestText: "Portfolio Service'te kayıtlı bir geçmiş yıl testi bulunamadı.",
};
