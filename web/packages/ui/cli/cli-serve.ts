import { join, resolve } from "node:path";
import { parseArgs } from "node:util";
import config from "../../../astro.config.mjs";
import { saveTokens } from "./save.ts";
import { commandBuild, serve, type Build } from "./serve.ts";

const { values } = parseArgs({
  options: {
    once: { type: "boolean", default: false },
    port: { type: "string", default: "4322" },
  },
});

const pkg = resolve(import.meta.dirname, "..");
const web = resolve(pkg, "../..");
const base = `${(config.base ?? "").replace(/\/+$/, "")}/`;
const npm = process.platform === "win32" ? "npm.cmd" : "npm";
const tokens = commandBuild(
  npm,
  ["-w", "odere_ds", "run", "tokens", "--silent"],
  web,
);
const astro = commandBuild(npm, ["run", "build", "--silent"], web);

const build: Build = async () => {
  const first = await tokens();
  const result = first.ok ? await astro() : first;
  const status = result.ok ? "ok" : `failed, code ${result.code}`;
  console.log(`ds serve: build ${status} in ${result.ms} ms`);
  return result;
};

const served = await serve({
  root: join(web, "dist"),
  base,
  build,
  watchDirs: values.once ? [] : [pkg, join(web, "src")],
  port: values.once ? 0 : Number(values.port),
  routes: {
    "POST /__ds/tokens": saveTokens({ pkg, lintDirs: [join(web, "src")] }),
  },
});

console.log(`ds serve: ${served.url}`);

if (values.once) {
  const response = await fetch(served.url);
  console.log(`ds serve: GET ${base} ${response.status}`);
  await served.close();
  process.exit(served.first.ok && response.status === 200 ? 0 : 1);
}

process.on("SIGINT", () => {
  void served.close().then(() => process.exit(0));
});
