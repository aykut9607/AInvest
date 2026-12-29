// Interface language: Turkish is the source text in the code, English comes from en.ts (the mobile app has the same
// TR | EN choice). Texts the services write in Turkish: enServices.ts and serviceText.ts; only the language model's
// answers (coach, assistant) stay Turkish.
import { EN } from "./en";
import { EN_SERVICES } from "./enServices";

export type Lang = "tr" | "en";

const STORAGE_KEY = "ainvest.lang";

function savedLang(): Lang {
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "en" ? "en" : "tr";
  } catch {
    return "tr"; // storage blocked, or no window (tests)
  }
}

// read once: label tables are built when their module loads, so changing the language reloads the page
export const lang: Lang = savedLang();

export function setLang(next: Lang): void {
  if (next === lang) return;
  try {
    window.localStorage.setItem(STORAGE_KEY, next);
  } catch {
    return; // nothing to remember the choice with
  }
  window.location.reload();
}

export const NUMBER_LOCALE = lang === "en" ? "en-US" : "tr-TR";
export const DATE_LOCALE = lang === "en" ? "en-GB" : "tr-TR";

export function translate(language: Lang, text: string, values: readonly (string | number | null | undefined)[] = []): string {
  const found = language === "en" ? (EN[text] ?? EN_SERVICES[text] ?? text) : text;
  return values.length === 0 ? found : found.replace(/\{(\d+)\}/g, (_, index: string) => String(values[Number(index)]));
}

// tx("Profil"), tx("{0} ay", months): the Turkish text is the key
export function tx(text: string, ...values: (string | number | null | undefined)[]): string {
  return translate(lang, text, values);
}

// the percent sign goes before the number in Turkish: "%18", "18%"
export function withPercent(number: string): string {
  return lang === "en" ? `${number}%` : `%${number}`;
}

// a number that comes as text: "1.5R" -> "1,5R" in Turkish
export function decimalText(text: string): string {
  return lang === "en" ? text : text.replace(".", ",");
}
