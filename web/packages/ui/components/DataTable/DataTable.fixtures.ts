import type { Props } from "./DataTable.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    id: "runs",
    caption: "Each run",
    csv: "id,result,tags\nrun-1,PASS,slow\nrun-2,FAIL,\nrun-3,PASS,",
    badges: { PASS: "pass", FAIL: "fail" },
    tagColumns: ["result", "tags"],
  },
};
