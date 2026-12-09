import { describe, expect, it } from "vitest";
import { portfolioSourceFrom } from "./config";

describe("portfolioSourceFrom", () => {
  it("uses the Portfolio Service unless mock is asked for", () => {
    expect(portfolioSourceFrom(undefined)).toBe("service");
    expect(portfolioSourceFrom("")).toBe("service");
    expect(portfolioSourceFrom("service")).toBe("service");
    expect(portfolioSourceFrom("something-else")).toBe("service");
  });

  it("keeps the schema example selectable", () => {
    expect(portfolioSourceFrom("mock")).toBe("mock");
    expect(portfolioSourceFrom(" MOCK ")).toBe("mock");
  });
});
