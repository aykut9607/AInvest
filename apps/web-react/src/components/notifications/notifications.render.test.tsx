import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { RateLimitError } from "../../api/http";
import type { AlertsExplanationResponse } from "../../types/api";
import AlertsCoach, { AlertsCoachView } from "./AlertsCoach";

// Server rendering, no browser: effects and clicks do not run, so each state is rendered directly.

const noop = () => {};

const ANSWER: AlertsExplanationResponse = {
  explanation: "Kira ödemen 3 gün sonra.\n\nBu ay limitinin 4.500 TL altındasın.",
  disclaimer: "Eğitim amaçlıdır.",
  persona: "coach",
  model: "gemma3:4b",
  numbersVerified: true,
  fallbackUsed: false,
  fallbackReason: null,
  alertCount: 2,
};

describe("AlertsCoach", () => {
  it("starts with the button only: nothing is asked before the user clicks", () => {
    const html = renderToString(<AlertsCoach />);
    expect(html).toContain("Koç bu uyarıları açıklasın");
    expect(html).not.toContain('data-testid="ai-answer"');
  });

  it("shows the wait while the model writes", () => {
    const html = renderToString(<AlertsCoachView data={undefined} loading error={null} blocked={false} onStart={noop} />);
    expect(html).toContain('aria-busy="true"');
    expect(html).toContain("Model düşünüyor");
  });

  it("shows the answer with its model and the verified-numbers badge, never the disclaimer", () => {
    const html = renderToString(<AlertsCoachView data={ANSWER} loading={false} error={null} blocked={false} onStart={noop} />);
    expect(html).toContain('data-testid="ai-answer"');
    expect(html).toContain("Kira ödemen 3 gün sonra.");
    expect(html).toContain("Bu ay limitinin 4.500 TL altındasın.");
    expect(html.replaceAll("<!-- -->", "")).toContain("Model: gemma3:4b");
    expect(html).toContain("Sayılar doğrulandı");
    expect(html).toContain("Yeniden açıklasın");
    expect(html).not.toContain("Eğitim amaçlıdır");
  });

  it("marks a template answer with its reason", () => {
    const template: AlertsExplanationResponse = {
      ...ANSWER,
      explanation: "Şu an bir uyarın yok.",
      model: null,
      numbersVerified: false,
      fallbackUsed: true,
      fallbackReason: "LLM_UNAVAILABLE",
      alertCount: 0,
    };
    const html = renderToString(<AlertsCoachView data={template} loading={false} error={null} blocked={false} onStart={noop} />);
    expect(html).toContain("Şablon cevap");
    expect(html).toContain("Model çalışmadı");
    expect(html).not.toContain("Sayılar doğrulandı");
  });

  it("counts down a 429 and keeps the button disabled meanwhile", () => {
    const html = renderToString(
      <AlertsCoachView data={undefined} loading={false} error={new RateLimitError(12)} blocked onStart={noop} />
    );
    expect(html).toContain("dakikalık istek sınırına ulaşıldı. 12 saniye sonra");
    expect(html).toMatch(/<button[^>]*disabled/);
  });
});
