import { useMemo } from "react";
import { MarketError } from "../../api/marketApi";
import { errorText, useLanguage, type Lang } from "../../i18n";
import { marketStrings, type MarketStrings } from "../../i18n/market";

// Number and code formatting of the 4.4 screen. Grouping by regex instead of Intl so the output is the same on
// every JS engine (like lib/format.ts). Turkish: 1.234,56 and %12,5; English: 1,234.56 and 12.5%.

export function makeFormat(lang: Lang, m: MarketStrings) {
  const group = lang === "tr" ? "." : ",";
  const decimal = lang === "tr" ? "," : ".";
  const MINUS = "−";

  const num = (v: number, digits: number): string => {
    const fixed = Math.abs(v).toFixed(digits);
    const [whole, fraction] = fixed.split(".");
    const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, group);
    const negative = v < 0 && Number(fixed) !== 0;
    return `${negative ? MINUS : ""}${grouped}${fraction ? decimal + fraction : ""}`;
  };
  const unsigned = (v: number, digits: number) => num(Math.abs(v), digits);
  const pct = (body: string) => (lang === "tr" ? `%${body}` : `${body}%`);
  // "1.5" in a code -> "1,5" in Turkish
  const codeNumber = (s: string) => (lang === "tr" ? s.replace(".", ",") : s);

  const zone = (kind: string): string => {
    if (kind.startsWith("HALF_AT_")) return m.halfAt(zone(kind.slice(8)));
    if (m.exits[kind]) return m.exits[kind];
    if (kind.startsWith("TP_")) return m.takeProfit(codeNumber(kind.slice(3)));
    if (kind.startsWith("TARGET_")) return m.target(codeNumber(kind.slice(7)));
    if (kind.startsWith("TREND_")) return m.trend(codeNumber(kind.slice(6)));
    return codeNumber(kind);
  };

  return {
    num,
    usd: (v: number, digits = 2) => `${num(v, digits)} $`,
    signedUsd: (v: number) => `${v < 0 ? MINUS : "+"}${unsigned(v, 2)} $`,
    percent: (v: number, digits = 0) => pct(num(v, digits)),
    signedPercent: (v: number, digits = 1) => pct(`${v < 0 ? MINUS : "+"}${unsigned(v, digits)}`),
    signed: (v: number, digits = 2) => `${v < 0 ? MINUS : "+"}${unsigned(v, digits)}`,
    price: (v: number) => num(v, 2),
    plain: (v: number, digits = 1) => num(v, digits),
    // "< 0,001", "0,006", "0,18"; "–" when there is none
    pValue: (p: number | null) =>
      p === null ? m.dash : p < 0.001 ? `< ${num(0.001, 3)}` : num(p, p < 0.01 ? 3 : 2),
    zone,
    // the short name of a profit target in a trade row: TP_1.5R -> "1,5R"
    target: (kind: string) => (kind.startsWith("TP_") ? codeNumber(kind.slice(3)) : zone(kind)),
    // "Category|rule|variant" -> "rule (variant)"; the research's source codes (M1, M2, ...) are dropped
    rule: (tag: string): string => {
      const [, raw = "", variant = ""] = tag.split("|");
      const name = raw.replace(/^M\d+\s+/, "");
      return variant ? `${name} (${variant})` : name || tag;
    },
    kind: (code: string) => (m.kinds as Record<string, string>)[code] ?? code,
    asset: (code: string) => m.assets[code] ?? code,
    // epoch seconds -> "08.12.2026"
    day: (seconds: number) => {
      const d = new Date(seconds * 1000);
      return `${pad(d.getDate())}.${pad(d.getMonth() + 1)}.${d.getFullYear()}`;
    },
    // ISO time (a time without a zone is UTC) -> "08.12.2026 14:30" on the device's clock
    dateTime: (iso: string) => {
      const d = new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(iso) ? iso : `${iso}Z`);
      if (Number.isNaN(d.getTime())) return iso;
      return `${pad(d.getDate())}.${pad(d.getMonth() + 1)}.${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
    },
    // "2026-12-08" -> "08.12.2026"
    isoDay: (iso: string) => iso.split("-").reverse().join("."),
  };
}

const pad = (n: number) => String(n).padStart(2, "0");

export type MarketFormat = ReturnType<typeof makeFormat>;

// everything a market component needs from the language: app strings, market strings and formatters
export function useMarket() {
  const { lang, t } = useLanguage();
  return useMemo(() => {
    const m = marketStrings[lang];
    const f = makeFormat(lang, m);
    // a market load without the service's message has its own text; everything else is an API error code
    const error = (err: unknown) => (err instanceof MarketError ? m.errors[err.what] : errorText(t, err));
    return { lang, t, m, f, error };
  }, [lang, t]);
}

// green for a gain, red for a loss, nothing near zero
export const toneOf = (v: number | null | undefined): "good" | "bad" | undefined =>
  v === undefined || v === null || Math.abs(v) < 0.005 ? undefined : v > 0 ? "good" : "bad";
