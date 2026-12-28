import { describe, expect, it, vi } from "vitest";
import { homeParts } from "./home";
import { menuOf, nameOf } from "./part-links";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

const PAGES: Record<string, string> = {
  index:
    "# Idea\n\nLead.\n\n## One\n\nText.\n\n### Sub `x`\n\n## Two\n\nText.\n",
  faq: "# FAQ\n\nAnswers.\n\n## Three\n\nText.\n",
};

describe("links of a part", () => {
  it("R-S4 lists each section with its number and its h3 titles", async () => {
    const [idea] = await homeParts((name) => PAGES[name] ?? "");
    if (idea === undefined) throw new Error("no part");
    expect(menuOf(idea)).toEqual([
      { id: "one", label: "1.1 One", items: [{ id: "sub-x", label: "Sub x" }] },
      { id: "two", label: "1.2 Two", items: [] },
    ]);
  });

  it("R-S4 names a part with no number and no reading time", async () => {
    const parts = await homeParts((name) => PAGES[name] ?? "");
    expect(parts.map(nameOf)).toEqual(["Idea", "FAQ"]);
  });
});
