// Turkish labels and number formats of the 4.4 (market) screens. Ported from Aykut's src/portfolio/text.ts.
import type { MarketKind } from "../../types/market";
import { DATE_LOCALE, NUMBER_LOCALE, decimalText, tx, withPercent } from "../../lib/i18n";

const number = (digits: number) => new Intl.NumberFormat(NUMBER_LOCALE, { minimumFractionDigits: digits, maximumFractionDigits: digits });
const two = number(2);

export const usd = (v: number, digits = 2) => `${number(digits).format(v)} $`;
export const signedUsd = (v: number) => `${v < 0 ? "−" : "+"}${two.format(Math.abs(v))} $`;
export const percent = (v: number, digits = 0) => withPercent(number(digits).format(v));
export const signed = (v: number, digits = 2) => `${v < 0 ? "−" : "+"}${number(digits).format(Math.abs(v))}`;
export const price = (v: number) => two.format(v);
export const plain = (v: number, digits = 1) => number(digits).format(v);
// a p value as the research reports write it: "< 0,001", "0,006", "0,18"; "–" when there is none
export const pValue = (p: number | null) => (p === null ? "–" : p < 0.001 ? decimalText("< 0.001") : number(p < 0.01 ? 3 : 2).format(p));

// a time without a zone is UTC
export const date = (iso: string) =>
  new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(iso) ? iso : `${iso}Z`).toLocaleString(DATE_LOCALE, {
    day: "numeric",
    month: "long",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
export const day = (seconds: number) =>
  new Date(seconds * 1000).toLocaleDateString(DATE_LOCALE, { day: "2-digit", month: "2-digit", year: "numeric" });

export const KINDS: MarketKind[] = ["SCALP", "SCALP_SWING", "SWING"];
export const KIND: Record<MarketKind, string> = { SCALP: "Scalp", SCALP_SWING: tx("Scalp · swing ihtimalli"), SWING: "Swing" };
export const ASSET: Record<string, string> = { BTC: "Bitcoin", GOLD: tx("Altın"), SPX: "S&P 500", ALL: tx("Üçü tek kasada") };
export const DIRECTION: Record<string, string> = { LONG: tx("Uzun (long)"), SHORT: tx("Kısa (short)") };

export const assetName = (code: string) => ASSET[code] ?? code;

// The algorithm's setup codes (v1, H, M2, ...) are internal names of the research: the screens never show them.
export const kindName = (code: string) => KIND[code as MarketKind] ?? code;

// a profit zone or exit reason code as text ("HALF_AT_SCALP_TP", "TREND_5.618", "STOP", ...)
export function zone(kind: string): string {
  if (kind.startsWith("HALF_AT_")) return tx("Yarı kâr ({0})", zone(kind.slice(8)));
  const known: Record<string, string> = {
    HALF: tx("Yarı kâr (+%50)"),
    SCALP_TP: "Scalp TP",
    MARKET_SELL: "Market sell",
    STOP: "Stop",
    ENTRY_STOP: tx("Girişte stop (başabaş)"),
    PROFIT_STOP: tx("Kârda stop"),
    ENTRY: tx("Giriş"),
    TIME_EXIT: tx("Süre doldu"),
    TIME_LIMIT: tx("Süre sınırı"),
    LIFE_END: tx("Kurulumun ömrü bitti"),
    WEEK_END: tx("Hafta bitti"),
    FILL_CANDLE_STOP: tx("Dolum mumunda stop"),
  };
  if (known[kind]) return known[kind];
  // the algorithm's targets: TP_1.5R -> "Kâr 1,5R", TARGET_0.382 -> "Hedef 0,382"
  if (kind.startsWith("TP_")) return tx("Kâr {0}", decimalText(kind.slice(3)));
  if (kind.startsWith("TARGET_")) return tx("Hedef {0}", decimalText(kind.slice(7)));
  return decimalText(kind.replace("TREND_", "Trend "));
}

// the short name of a profit target in the trades table: TP_1.5R -> "1,5R"
export const targetName = (kind: string) => (kind.startsWith("TP_") ? decimalText(kind.slice(3)) : zone(kind));

// "Category|rule|variant" -> "rule (variant)"; the research's source codes (M1, M2, ...) are left out:
// "Kaynak|M1 Pazartesi aralığı|sapma" -> "Pazartesi aralığı (sapma)"
export function rule(tag: string): string {
  const [, raw = "", variant = ""] = tag.split("|");
  const name = tx(raw.replace(/^M\d+\s+/, ""));
  return variant ? `${name} (${variant})` : name || tag;
}

export const FRAMES = ["15m", "30m", "45m", "1h", "2h", "4h", "6h", "12h", "1d", "3d", "1w", "1M"];

export const TEXT = {
  description:
    tx("Kural tabanlı 4.4 algoritmasının BTC'deki sanal işlemleri (Binance BTCUSDT perp): ne zaman, kaç parayla açıldı, nerede kâr aldı ya da stop oldu, kasa ne oldu."),
  loading: tx("Piyasa verisi yükleniyor…"),
  loadError: tx("Piyasa verisi yüklenemedi"),
  refresh: tx("Yenile"),
  noPlanTitle: tx("Henüz plan yok"),
  noPlanText: tx("Algoritmanın bütün koşulları sağlanınca motorun açtığı ilk sanal işlem burada görünecek."),
  noOpenText: tx("Şu an açık sanal işlem yok. Motor her 15 dakikada bir bakıyor."),
  noStatsTitle: tx("Henüz kapanan işlem yok"),
  noStatsText: tx("İlk işlem kapanınca başarı oranı, çıkış türleri ve hangi onayın nasıl gittiği burada görünür."),
  noBacktestTitle: tx("Geçmiş test yok"),
  noBacktestText: tx("Portfolio Service'te kayıtlı bir geçmiş yıl testi bulunamadı."),
};

export const RESEARCH_TITLE = tx("Araştırma: haberler ve korku");
export const RESEARCH_INTRO =
  tx("Bitcoin ve S&P 500'ün günlük tepe ve diplerinde haberlerin tonu ve piyasadaki korku (Bitcoin'de Korku-Açgözlülük endeksi, ") +
  tx("S&P 500'de VIX) sıradan günlerle karşılaştırıldı. Kısaca: diplerde korku belirgin biçimde yüksekti, Bitcoin diplerinde haberler de ") +
  tx("daha olumsuzdu; ama \"kötü haber geldi, al\" bir sinyal olarak işe yaramadı. Veri az: birkaç aylık haber, tek haber kanalı.");
