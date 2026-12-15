import type { Page } from "@playwright/test";
import { describe, expect, it } from "vitest";
import { consoleCode, watch } from "./probe.ts";

type Handler = (value: unknown) => void;

function fakePage() {
  const handlers: Record<string, Handler> = {};
  let router: (route: unknown) => unknown = () => undefined;
  const page = {
    on(event: string, handler: Handler) {
      handlers[event] = handler;
    },
    async route(_: string, handler: (route: unknown) => unknown) {
      router = handler;
    },
  };
  const request = (url: string) => {
    const done: string[] = [];
    router({
      request: () => ({ url: () => url }),
      continue: () => done.push("continue"),
      abort: () => done.push("abort"),
    });
    return done;
  };
  return { page: page as unknown as Page, handlers, request };
}

describe("probe", () => {
  it("R-S6 gives a code for a CSP violation, a Trusted Types violation and other console lines", () => {
    expect(
      consoleCode(
        "error",
        "Refused to run the inline script because it violates the following Content Security Policy directive: \"script-src 'self'\".",
      ),
    ).toBe("csp");
    expect(
      consoleCode("error", "This document requires 'TrustedHTML' assignment."),
    ).toBe("trusted-types");
    expect(
      consoleCode(
        "error",
        `Refused to create a TrustedTypePolicy named 'x' because it violates the following Content Security Policy directive: "trusted-types a".`,
      ),
    ).toBe("trusted-types");
    expect(
      consoleCode(
        "error",
        `Refused to load the script 'x' because it violates the following Content Security Policy directive: "script-src 'self'".`,
      ),
    ).toBe("csp");
    expect(consoleCode("warning", "x")).toBe("console-warning");
    expect(consoleCode("error", "Content Security Policy loaded OK")).toBe(
      "console-error",
    );
    expect(consoleCode("log", "Trusted HTML editor ready")).toBe("console-log");
  });

  it("R-S6 watch records a code and a detail for each problem, and stops a request to another host", async () => {
    const fake = fakePage();
    const found = await watch(fake.page);
    const message = (type: string, text: string) => ({
      type: () => type,
      text: () => text,
    });
    fake.handlers["console"]?.(message("log", "fine"));
    fake.handlers["console"]?.(message("error", "boom"));
    fake.handlers["pageerror"]?.(new Error("thrown"));
    const response = (status: number) => ({
      status: () => status,
      url: () => "http://127.0.0.1:1/base/x.css?y",
    });
    fake.handlers["response"]?.(response(200));
    fake.handlers["response"]?.(response(404));
    expect(fake.request("http://127.0.0.1:1/base/")).toEqual(["continue"]);
    expect(fake.request("data:image/png;base64,AA")).toEqual(["continue"]);
    expect(fake.request("https://example.org/a.js")).toEqual(["abort"]);
    expect(found.problems).toEqual([
      { code: "console-error", detail: "boom" },
      { code: "page-error", detail: "thrown" },
      { code: "http-404", detail: "/base/x.css" },
      { code: "outside-host", detail: "example.org" },
    ]);
  });
});
