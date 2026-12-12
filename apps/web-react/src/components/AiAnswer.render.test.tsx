import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import AiAnswer from "./AiAnswer";

const META = { disclaimer: "", model: null, numbersVerified: false, fallbackUsed: false, fallbackReason: null };

// advisor, 12 Dec: after the first paragraph the explanation opens and closes
describe("AiAnswer", () => {
  it("shows the first paragraph and folds the rest under 'Devamını oku'", () => {
    const html = renderToString(<AiAnswer text={"Birinci.\n\nİkinci.\n\nÜçüncü."} meta={META} collapsible />);
    expect(html).toContain("<p>Birinci.</p>");
    expect(html).toContain("<details");
    expect(html.replace(/<!-- -->/g, "")).toContain("Devamını oku (2 paragraf)");
    expect(html).not.toMatch(/<details[^>]*open/);
  });

  it("has nothing to fold for a single paragraph", () => {
    expect(renderToString(<AiAnswer text="Tek paragraf." meta={META} />)).not.toContain("<details");
  });

  it("shows chat answers whole (not collapsible)", () => {
    const html = renderToString(<AiAnswer text={"Birinci.\n\nİkinci."} meta={META} />);
    expect(html).toContain("<p>İkinci.</p>");
    expect(html).not.toContain("<details");
  });
});
