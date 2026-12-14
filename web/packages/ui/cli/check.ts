import type { Result } from "./ds.ts";
import type { Mode } from "./probe.ts";
import { drive, fail, MODES, parse, site, type Browse } from "./shot.ts";

interface Finding {
  page: string;
  mode: Mode;
  code: string;
  count: number;
}

const POOL = 4;

export async function check(args: string[], browse: Browse): Promise<Result> {
  const parsed = parse(args, { json: { type: "boolean", default: false } });
  if (!parsed) return fail("ds: ds check [page...] [--json]");
  const known = await site(browse, parsed.positionals);
  if ("code" in known) return known;
  const listed = parsed.positionals.length ? parsed.positionals : known.known;
  const pages = [...new Set(listed.map(known.path))];
  if (!pages.length) return fail("ds: no pages to check");
  const jobs = pages.flatMap((page) => MODES.map((mode) => ({ page, mode })));
  return drive(browse, async (driver) => {
    const found: Finding[][] = [];
    let next = 0;
    const work = async () => {
      while (next < jobs.length) {
        const index = next++;
        const { page, mode } = jobs[index] as { page: string; mode: Mode };
        const codes = await driver
          .check(`${browse.url}${page.slice(1)}`, mode)
          .then(
            (visit) =>
              visit.status === 200
                ? visit.problems.map((problem) => problem.code)
                : [`status-${visit.status}`],
            () => ["load-failed"],
          );
        const counts = new Map<string, number>();
        for (const code of codes) counts.set(code, (counts.get(code) ?? 0) + 1);
        found[index] = [...counts].map(([code, count]) => ({
          page,
          mode,
          code,
          count,
        }));
      }
    };
    await Promise.all(
      Array.from({ length: Math.min(POOL, jobs.length) }, work),
    );
    const findings = found.flat();
    const total = findings.reduce((sum, item) => sum + item.count, 0);
    const out = (parsed.values as { json?: boolean }).json
      ? `${JSON.stringify({ pages: pages.length, findings })}\n`
      : [
          ...findings.map(
            (item) => `${item.page} ${item.mode} ${item.code} ${item.count}`,
          ),
          `ds check: ${pages.length} pages, ${total} findings`,
          "",
        ].join("\n");
    return { code: total ? 1 : 0, out, err: "" };
  });
}
