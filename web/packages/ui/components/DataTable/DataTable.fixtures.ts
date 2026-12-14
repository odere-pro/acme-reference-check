import type { Props } from "./DataTable.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    id: "runs",
    caption: "Each run",
    csv: "id,result,tags\nrun-1,PASS,slow\nrun-2,FAIL,\nrun-3,PASS,",
    badges: { PASS: "pass", FAIL: "fail" },
    tagColumns: ["result", "tags"],
  },
  long: {
    id: "runs-long",
    caption: "Each run of a long batch, with long values that wrap",
    csv: [
      "id,result,tags,note",
      ...Array.from(
        { length: 12 },
        (_, i) =>
          `run-${i + 1},${i % 3 ? "PASS" : "FAIL"},tag-${(i % 8) + 1},A long note for run ${i + 1} that must wrap in a narrow column`,
      ),
    ].join("\n"),
    badges: { PASS: "pass", FAIL: "fail" },
    tagColumns: ["result", "tags"],
  },
};
