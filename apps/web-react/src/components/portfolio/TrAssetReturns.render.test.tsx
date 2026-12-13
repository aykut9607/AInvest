import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { TrAssetReturns } from "../../types/market";
import { ReportView } from "./TrAssetReturns";

const data: TrAssetReturns = {
  asOf: "2026-11",
  years: 5,
  periods: [1, 3, 5, 10, 20],
  inflation: 7.49,
  lumpSum: [
    { key: "GOLD", name: "Gram altın", note: "", nominal: 8.27, real: 1.1, realYearly: 0.019 },
    { key: "USD", name: "Dolar", note: "", nominal: 4, real: 0.53, realYearly: -0.119 },
  ],
  monthly: [
    { key: "GOLD", name: "Gram altın", note: "", nominal: 3.1, real: 1.2 },
    { key: "USD", name: "Dolar", note: "", nominal: 2.2, real: 0.8 },
  ],
  missing: [{ key: "BTC", name: "Bitcoin (TL)", since: "2014-09" }],
  sources: [{ name: "TCMB, Tüketici Fiyatları" }],
  basket: { assets: ["GOLD", "USD"], lumpSum: { nominal: 6.14, real: 0.82 }, monthly: { nominal: 2.65, real: 1.0 } },
};

describe("TrAssetReturns", () => {
  it("shows both tables ranked by the service, inflation, the basket and the assets without data", () => {
    const html = renderToString(<ReportView data={data} chosen={["GOLD", "USD"]} onToggle={() => {}} />);
    expect(html).toContain("Kasım 2026");
    expect(html).toContain("×7,49");
    expect(html).toContain("Bir kerede yatırılan 1 TL");
    expect(html).toContain("Her ay düzenli yatıran");
    expect(html.indexOf("Gram altın")).toBeLessThan(html.indexOf("Dolar"));
    expect(html).toContain("×8,27");
    expect(html).toContain("−%11,9");
    expect(html).toContain("Seçtiğin sepet");
    expect(html).toContain("×6,14");
    expect(html).toContain("Bitcoin (TL) (veri başlangıcı: Eylül 2014)");
  });

  it("asks for a choice when no asset is ticked", () => {
    const html = renderToString(<ReportView data={{ ...data, basket: null }} chosen={[]} onToggle={() => {}} />);
    expect(html).toContain("ilk tablodan varlık seç");
  });
});
