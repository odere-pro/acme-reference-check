import { describe, expect, it } from "vitest";
import { faqGroups } from "./faq";

const row = (number: number, role: string) => ({
  number,
  role,
  question: `Q ${number}`,
  answer: `A ${number}`,
});

describe("faq groups", () => {
  it("R-S4 groups the questions by role and keeps the numbers", () => {
    expect(faqGroups([row(1, "EM"), row(2, "EM"), row(3, "QA")])).toEqual([
      {
        role: "EM",
        items: [
          { number: 1, question: "Q 1", answer: "A 1" },
          { number: 2, question: "Q 2", answer: "A 2" },
        ],
      },
      { role: "QA", items: [{ number: 3, question: "Q 3", answer: "A 3" }] },
    ]);
  });

  it("R-S4 stops on a gap in the numbers", () => {
    expect(() => faqGroups([row(1, "EM"), row(3, "EM")])).toThrow(
      "the FAQ numbers are not in order at 3",
    );
  });
});
