import { describe, expect, it } from "vitest";
import { SUGGESTED_QUESTIONS } from "../components/assistant/assistantLabels";
import { EN } from "./en";
import { lang, translate, tx } from "./i18n";

const FILES = import.meta.glob<string>(["../**/*.{ts,tsx}", "!../**/*.test.*", "!./en.ts", "!./i18n.ts"], { query: "?raw", import: "default", eager: true });

const holes = (text: string) => [...new Set(text.match(/\{\d+\}/g) ?? [])].sort();

describe("interface language", () => {
  it("is Turkish by default and leaves the text as it is", () => {
    expect(lang).toBe("tr");
    expect(tx("{0} ay", 13)).toBe("13 ay");
  });

  it("fills the values into the English text", () => {
    expect(translate("en", "{0} ay", [13])).toBe("13 months");
    expect(translate("en", "a text without a translation")).toBe("a text without a translation");
  });

  it("has an English entry for every text in the code", () => {
    const texts = Object.values(FILES).flatMap((source) =>
      [...source.matchAll(/\btx\(\s*("(?:[^"\\\n]|\\.)*")/g)].map((match) => JSON.parse(match[1]) as string),
    );
    expect(texts.length).toBeGreaterThan(900);
    expect([...texts, ...SUGGESTED_QUESTIONS].filter((text) => !(text in EN))).toEqual([]);
  });

  it("uses the same values in both languages", () => {
    expect(Object.entries(EN).filter(([tr, en]) => holes(tr).join() !== holes(en).join())).toEqual([]);
  });
});
