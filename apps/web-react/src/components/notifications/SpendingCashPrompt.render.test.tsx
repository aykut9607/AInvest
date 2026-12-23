import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import SpendingCashPrompt, { SpendingCashUpdated } from "./SpendingCashPrompt";

// Server rendering, no browser: each state is rendered directly.
const text = (html: string) => html.replace(/<!-- -->/g, "").replace(/<[^>]+>/g, "");

describe("SpendingCashPrompt", () => {
  it("asks first, with the service's estimate for today as the proposed cash", () => {
    const html = renderToString(<SpendingCashPrompt cashNow={64999.6} cashAsOf="2026-12-03" />);
    expect(html).toContain("Finansal IQ skorun da güncellensin mi?");
    expect(html).toContain('value="65.000"');
    expect(html).toContain("03.12.2026");
    expect(html).toContain("Hayır, aynı kalsın");
  });

  it("never proposes negative cash", () => {
    expect(renderToString(<SpendingCashPrompt cashNow={-4200} cashAsOf="2026-12-03" />)).toContain('value="0"');
  });

  it("shows the score before and after", () => {
    expect(text(renderToString(<SpendingCashUpdated cash={65000} before={62} after={58} />))).toContain("Finansal IQ skorun 62 → 58.");
    expect(text(renderToString(<SpendingCashUpdated cash={65000} before={62} after={62} />))).toContain("Finansal IQ skorun 62, değişmedi.");
    expect(text(renderToString(<SpendingCashUpdated cash={65000} before={null} after={58} />))).toContain("Finansal IQ skorun 58.");
  });
});
