import { renderToString as renderRaw } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { NewsResearch } from "../../types/market";
import { NewsResearchBody, NewsResearchCard } from "./NewsResearch";
import { RESEARCH_INTRO } from "./text";
import { pValue } from "./text";

// server render without the <!-- --> markers React puts between adjacent text nodes
const renderToString = (node: Parameters<typeof renderRaw>[0]) => renderRaw(node).replace(/<!-- -->/g, "");

const zone = (z: "DIP" | "TOP" | "ALL", n: number, news: number, newsP: number | null, fear: number, fearP: number | null) => ({
  zone: z, n, newsScore: news, newsScoreP: newsP, newsScoreExPrice: news / 2, newsScoreExPriceP: newsP, fear, fearP,
});

const study: NewsResearch = {
  title: "Haberler ve korku: tepe ve diplerde ne oluyor?",
  asOf: "2026-12-06", from: "2026-08-17", to: "2026-12-06", months: 4,
  summary: "Özet cümlesi.",
  method: ["Yöntem satırı."],
  assets: [
    {
      asset: "BTC", name: "Bitcoin", news: "kripto + ABD makro haberleri", gauge: "Kripto Korku-Açgözlülük endeksi",
      gaugeNote: "0 = aşırı korku", fearIsLow: true, zigzagPercent: 10, from: "2026-08-17", to: "2026-12-06", coveredDays: 91,
      zones: [zone("DIP", 2, -0.486, 0.0257, 10.5, 0.02), zone("TOP", 2, 0.525, 0.0143, 40.5, 0.6162), zone("ALL", 91, -0.021, null, 45.1, null)],
      pivots: [{ date: "2026-11-21", zone: "DIP", price: 55126.7, newsScore: -0.63, newsScoreExPrice: -0.44, fear: 12, nextMovePercent: 17.1 }],
      forward: [{ horizonDays: 10, n: 81, newsCorrelation: 0.099, newsCorrelationExPrice: 0.017, contrarianP: 0.9365, worstNewsReturnPercent: -3.74,
        bestNewsReturnPercent: 0.11, fearCorrelation: 0.5, mostFearfulReturnPercent: -11.14, calmestReturnPercent: -0.05, allDaysReturnPercent: -2.56 }],
      text: ["Bitcoin açıklaması."],
    },
  ],
  signal: { worked: false, title: "Sinyal olarak tuttu mu?", verdict: "Tutmadı: \"kötü haber geldi, al\" bu dönemde işe yaramadı.", text: ["Sinyal açıklaması."] },
  longTerm: { generated: "2026-12-07", newsPeriod: "27.11.2023 – 06.12.2026", intro: "Uzun dönem girişi.", statements: [{ id: "fear_dip_spx", strength: "STRONG", text: "Uzun dönem bulgusu." }] },
  limits: ["Süre kısa: yaklaşık 4 ay."],
};

describe("news and fear research", () => {
  it("shows only the intro and the button until the user opens the study", () => {
    const load = vi.fn(async () => study);
    const html = renderToString(<NewsResearchCard load={load} />);
    expect(html).toContain("Araştırma: haberler ve korku");
    expect(RESEARCH_INTRO).toContain("diplerde korku belirgin biçimde yüksekti");
    expect(html).toContain("diplerde korku belirgin biçimde yüksekti");
    expect(html).toContain("Çalışmayı aç");
    expect(html).not.toContain("Sinyal olarak tuttu mu?");
    expect(html).not.toContain("Yöntem");
    expect(load).not.toHaveBeenCalled();
  });

  it("renders the findings, the signal result, the long-term statements, the method and the limits", () => {
    const html = renderToString(<NewsResearchBody study={study} />);
    expect(html).toContain("Özet cümlesi.");
    expect(html).toContain("Veri: 17.08.2026 – 06.12.2026");
    expect(html).toContain("Bitcoin");
    expect(html).toContain("Dipler");
    expect(html).toContain("Bütün günler");
    expect(html).toContain("−0,49");
    expect(html).toContain("<b>0,03</b>");
    expect(html).toContain("0,62");
    expect(html).toContain("10,5");
    expect(html).toContain("21.11.2026");
    expect(html).toContain("55.127");
    expect(html).toContain("+17,1 %");
    expect(html).toContain("Tutmadı");
    expect(html).toContain("−11,1 %");
    expect(html).toContain("Uzun dönem bulgusu.");
    expect(html).toContain("güçlü");
    expect(html).toContain("Yöntem satırı.");
    expect(html).toContain("Süre kısa: yaklaşık 4 ay.");
  });

  it("has no disclaimer or sample-data text", () => {
    const html = renderToString(
      <>
        <NewsResearchCard load={async () => study} />
        <NewsResearchBody study={study} />
      </>
    );
    expect(html).not.toContain("tavsiye");
    expect(html).not.toContain("Örnek veri");
  });

  it("formats p values the way the study writes them", () => {
    expect(pValue(0.0004)).toBe("< 0,001");
    expect(pValue(0.0062)).toBe("0,006");
    expect(pValue(0.18)).toBe("0,18");
    expect(pValue(null)).toBe("–");
  });
});
