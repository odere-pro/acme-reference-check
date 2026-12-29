import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, type Locator, type Page, test } from "@playwright/test";
import {
  expectMode,
  type Mode,
  MODES,
  modeSwitch,
  pressModeKey,
  saveMode,
} from "./mode";
import { DIST } from "./pages";
import { tagsFor } from "./tags";
import { watch } from "./watch";

const home = { tag: tagsFor("") };

const other = (mode: Mode): Mode => (mode === "dark" ? "light" : "dark");

const expectPressed = (button: Locator, mode: Mode): Promise<void> =>
  expect(button).toHaveAttribute("aria-pressed", String(mode === "dark"));

const background = (page: Page): Promise<string> =>
  page.evaluate(() => {
    const painted = getComputedStyle(document.documentElement);
    return painted.backgroundColor;
  });

for (const mode of MODES) {
  const next = other(mode);

  test(
    `R-S4 the mode button changes the ${mode} mode of the system, and the page keeps the choice after a reload`,
    home,
    async ({ page }) => {
      await page.emulateMedia({ colorScheme: mode });
      await page.goto("");
      const button = modeSwitch(page);
      await expectPressed(button, mode);
      const before = await background(page);
      await button.click();
      await expectMode(page, next);
      await expectPressed(button, next);
      await expect.poll(() => background(page)).not.toBe(before);
      const after = await background(page);
      await page.reload();
      await expectMode(page, next);
      await expectPressed(button, next);
      expect(await background(page)).toBe(after);
      await page.goto("docs/usage/");
      await expectMode(page, next);
    },
  );
}

test(
  "R-S4 the mode key switches the mode on the focused button only",
  home,
  async ({ page }) => {
    await saveMode(page, "light");
    await page.goto("");
    await expectMode(page, "light");
    await pressModeKey(page);
    await expectMode(page, "dark");
    await modeSwitch(page).blur();
    await page.keyboard.press("t");
    await expectMode(page, "dark");
    await page.evaluate(() => {
      const field = document.createElement("input");
      field.setAttribute("aria-label", "Test field");
      document.body.prepend(field);
    });
    const field = page.getByRole("textbox", { name: "Test field" });
    await field.press("t");
    await expect(field).toHaveValue("t");
    await expectMode(page, "dark");
  },
);

const caseTable = (page: Page): Locator =>
  page.getByRole("table").filter({
    has: page.getByRole("columnheader", { name: "clinical question" }),
  });

const caseRows = (page: Page): Locator =>
  caseTable(page)
    .getByRole("row")
    .filter({ has: page.getByRole("rowheader") });

const chips = (page: Page): Locator =>
  page.getByRole("group", { name: "Filter" }).getByRole("button");

const cellsOf = (page: Page): Promise<string[][]> =>
  caseRows(page).evaluateAll((rows) =>
    rows.map((row) =>
      [...row.querySelectorAll("th, td")].map((cell) =>
        (cell.textContent ?? "").trim(),
      ),
    ),
  );

const tagOf = (label: string): string =>
  ({ Pass: "PASS", Fail: "FAIL" })[label] ?? label.replaceAll(" ", "_");

const caseCount = (): number => {
  const file = join(import.meta.dirname, "..", "..", "eval", "cases.yaml");
  return readFileSync(file, "utf8").match(/\bid: case-/g)?.length ?? 0;
};

test(
  "R-S4 each case filter shows only the cases with its tag and counts them",
  home,
  async ({ page }) => {
    await page.goto("");
    const heads = await caseTable(page)
      .getByRole("columnheader")
      .allTextContents();
    const at = ["tags", "result"].map((name) => heads.indexOf(name));
    expect(at).not.toContain(-1);
    const all = await cellsOf(page);
    expect(all).toHaveLength(caseCount());
    const count = (shown: number) =>
      page.getByText(`${shown} of ${all.length} cases`, { exact: true });
    await expect(count(all.length)).toBeVisible();
    const labels = (await chips(page).allTextContents()).map((label) =>
      label.trim(),
    );
    expect(labels.slice(0, 3)).toEqual(["All", "Pass", "Fail"]);
    let narrowed = 0;
    for (const label of [...labels.slice(1), "All"]) {
      const wanted = all
        .filter(
          (cells) =>
            label === "All" ||
            at.some((i) => cells[i]?.split(" ").includes(tagOf(label))),
        )
        .map((cells) => cells[0]);
      await page
        .getByRole("group", { name: "Filter" })
        .getByRole("button", { name: label, exact: true })
        .click();
      await expect(count(wanted.length)).toBeVisible();
      expect(
        (await cellsOf(page)).map((cells) => cells[0]),
        label,
      ).toEqual(wanted);
      await expect(
        page
          .getByRole("group", { name: "Filter" })
          .getByRole("button", { pressed: true }),
      ).toHaveText([label]);
      if (wanted.length > 0 && wanted.length < all.length) narrowed += 1;
    }
    expect(narrowed).toBeGreaterThan(1);
  },
);

test(
  "R-S4 a case row opens its referral and its record, and a second click closes them",
  home,
  async ({ page }) => {
    const found = await watch(page);
    await page.goto("");
    const title = page.getByRole("heading", { name: "Referral text, masked" });
    const record = page.getByRole("heading", {
      name: "Input: the FHIR bundle, masked",
    });
    const text = page.getByRole("blockquote").filter({ hasText: "Referral" });
    const first = caseRows(page).nth(0);
    const second = caseRows(page).nth(2);
    await expect(title).toHaveCount(0);
    await first.click();
    await expect(title).toBeVisible();
    await expect(record).toBeVisible();
    const shown = (await text.textContent()) ?? "";
    expect(shown).not.toBe("");
    await second.click();
    await expect(title).toHaveCount(1);
    await expect(text).not.toHaveText(shown);
    await second.click();
    await expect(title).toHaveCount(0);
    await first.press("Enter");
    await expect(text).toHaveText(shown);
    await first.press("Space");
    await expect(title).toHaveCount(0);
    expect(found.problems).toEqual([]);
  },
);

test(
  "R-S4 the note of a case opens on the screen, under its row, with the case ID and a close button",
  home,
  async ({ page }) => {
    const found = await watch(page);
    await page.goto("");
    const row = caseRows(page).nth(0);
    const id = ((await row.getByRole("rowheader").textContent()) ?? "").trim();
    const total = await caseRows(page).count();
    await row.click();
    const title = page.getByRole("heading", { name: id, exact: true });
    await expect(title).toBeInViewport();
    await expect(row).toBeInViewport();
    const gap = await row.evaluate(
      (node) =>
        (node.nextElementSibling?.getBoundingClientRect().top ?? -1) -
        node.getBoundingClientRect().bottom,
    );
    expect(Math.abs(gap)).toBeLessThan(2);
    await chips(page).nth(1).click();
    await expect(title).toHaveCount(0);
    await expect(
      page.getByText(new RegExp(`^\\d+ of ${total} cases$`)),
    ).toBeVisible();
    await chips(page).nth(0).click();
    await row.press("Enter");
    await page.getByRole("button", { name: "Close", exact: true }).click();
    await expect(title).toHaveCount(0);
    await expect(row).toBeFocused();
    expect(found.problems).toEqual([]);
  },
);

test(
  "R-S6 a part link from the keyboard puts the focus ring on the title of the part, not around the part",
  home,
  async ({ page }) => {
    const found = await watch(page);
    await page.goto("");
    await page
      .getByRole("navigation", { name: "Parts" })
      .getByRole("link")
      .nth(1)
      .focus();
    await page.keyboard.press("Enter");
    const part = page.locator("main .ui-part").nth(1);
    await expect(part).toBeFocused();
    await expect(part).toBeInViewport();
    const seen = await part.evaluate((node) => {
      const title = node.querySelector("h1");
      return {
        keyboard: node.matches(":focus-visible"),
        part: getComputedStyle(node).outlineStyle,
        title: title ? getComputedStyle(title).outlineStyle : "",
      };
    });
    expect(seen).toEqual({ keyboard: true, part: "none", title: "solid" });
    await expect
      .poll(() => part.evaluate((node) => node.getBoundingClientRect().top))
      .toBeGreaterThan(8);
    expect(found.problems).toEqual([]);
  },
);

const copyButtons = (page: Page): Locator =>
  page
    .locator(".code-block")
    .getByRole("button", { name: /Copy|Copied|Select the text/ });

const blockOf = (button: Locator): Locator =>
  button.locator("xpath=ancestor::*[.//pre][1]//pre");

test(
  "R-S4 each Copy button puts its command on the clipboard and says so",
  home,
  async ({ page, context }, info) => {
    info.setTimeout(180_000);
    const found = await watch(page);
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    await page.clock.install({ time: new Date("2026-12-15T00:00:00Z") });
    await page.goto("");
    await page.clock.pauseAt(new Date("2026-12-15T01:00:00Z"));
    const copied: string[] = [];
    const names = new Map<string, string>();
    for (const button of await copyButtons(page).all()) {
      const label = button.locator("[data-ui-copy-label]");
      const name = (await button.textContent()) ?? "";
      await expect(label).toHaveText("Copy");
      const command = ((await blockOf(button).textContent()) ?? "").trim();
      expect(name.trim()).not.toBe("Copy");
      expect(names.get(name) ?? command).toBe(command);
      names.set(name, command);
      await button.click();
      await expect(label).toHaveText("Copied");
      expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
        command,
      );
      await page.clock.runFor(5000);
      await expect(label).toHaveText("Copy");
      copied.push(command);
    }
    expect(copied).toHaveLength(await page.locator("main pre:visible").count());
    expect(copied).toContain("make api");
    expect(copied).toContainEqual(expect.stringMatching(/^ollama pull \S+$/));
    expect(found.problems).toEqual([]);
  },
);

test(
  "R-S4 Copy tells the reader to select the text when the clipboard refuses",
  home,
  async ({ page }) => {
    await page.addInitScript(() => {
      navigator.clipboard.writeText = () => Promise.reject(new Error("no"));
    });
    await page.clock.install({ time: new Date("2026-12-15T00:00:00Z") });
    await page.goto("");
    await page.clock.pauseAt(new Date("2026-12-15T01:00:00Z"));
    const button = copyButtons(page).first();
    await button.click();
    await expect(button).toContainText("Select the text");
  },
);

const partLinks = (page: Page): Locator =>
  page.getByRole("navigation", { name: "Parts" }).getByRole("link");

const contents = (page: Page): Locator =>
  page.getByRole("navigation", { name: "In this part" });

const scrollTo = (page: Page, top: number): Promise<void> =>
  page.evaluate((y) => {
    window.scrollTo(0, y);
  }, top);

const current = (page: Page, links: Locator): Locator =>
  links.and(page.locator("[aria-current]"));

test(
  "R-S4 the part counter, the part link, the address and the progress bar follow the scroll",
  home,
  async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("");
    const links = partLinks(page);
    const names = (await links.allTextContents()).map((name) => name.trim());
    expect(names.length).toBeGreaterThan(1);
    const counter = (part: number) =>
      page.getByText(`Part ${part} of ${names.length}`, { exact: true });
    const progress = page.getByRole("progressbar", {
      name: "Part of the page read",
    });
    await expect(counter(1)).toBeVisible();
    await expect(progress).toHaveJSProperty("value", 0);
    for (const [i, name] of names.entries()) {
      const link = links.nth(i);
      await link.click();
      await expect(counter(i + 1)).toBeVisible();
      await expect(current(page, links)).toHaveText([name]);
      await expect(contents(page)).toHaveCount(1);
      await expect(page).toHaveURL(
        new RegExp(`${await link.getAttribute("href")}$`),
      );
    }
    await scrollTo(page, Number.MAX_SAFE_INTEGER);
    await expect(progress).toHaveJSProperty("value", 100);
    await scrollTo(page, 0);
    await expect(counter(1)).toBeVisible();
    await expect(progress).toHaveJSProperty("value", 0);
  },
);

for (const width of [1280, 700]) {
  test(
    `R-S6 the current part has no line, and its text does not move, at ${width} px`,
    home,
    async ({ page }) => {
      await page.setViewportSize({ width, height: 800 });
      await page.emulateMedia({ reducedMotion: "reduce" });
      await page.goto("");
      await partLinks(page).first().click();
      const links = partLinks(page);
      await expect(current(page, links)).toHaveCount(1);
      const looks = await links.evaluateAll((nodes) =>
        nodes.slice(0, 2).map((node) => {
          const style = getComputedStyle(node);
          return {
            line: style.borderInlineStartWidth,
            padding: style.paddingInlineStart,
            margin: style.marginInlineStart,
            isCurrent: node.hasAttribute("aria-current"),
            look: `${style.color} ${style.fontWeight}`,
          };
        }),
      );
      const [first, second] = looks;
      expect([first?.isCurrent, second?.isCurrent]).toEqual([true, false]);
      expect(first?.line).toBe("0px");
      expect(first?.padding).toBe(second?.padding);
      expect(first?.margin).toBe(second?.margin);
      expect(first?.look).not.toBe(second?.look);
    },
  );
}

test(
  "R-S4 the contents list marks the section on the screen",
  home,
  async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("");
    const part = partLinks(page).nth(2);
    await part.click();
    await expect(part).toHaveAttribute("aria-current");
    const links = contents(page).getByRole("link");
    const names = (await links.allTextContents()).map((name) => name.trim());
    expect(names.length).toBeGreaterThan(2);
    for (const i of [2, 0, 1]) {
      const id = (await links.nth(i).getAttribute("href"))?.slice(1);
      await page.locator(`[id="${id}"]`).evaluate((node) => {
        const top = node.getBoundingClientRect().top + window.scrollY;
        window.scrollTo(0, top - 80);
      });
      await expect(current(page, links)).toHaveText([names[i] ?? ""]);
    }
    await links.nth(2).click();
    await expect(current(page, links)).toHaveText([names[2] ?? ""]);
  },
);

test(
  "R-S4 the site links no CSV file and publishes none",
  home,
  async ({ page }) => {
    await page.goto("");
    await expect(caseTable(page)).toBeVisible();
    await expect(page.getByRole("link", { name: /csv/i })).toHaveCount(0);
    const files = readdirSync(DIST, { recursive: true, encoding: "utf8" });
    expect(files).toContain("index.html");
    expect(files.filter((file) => file.endsWith(".csv"))).toEqual([]);
  },
);

const COLUMNS = { left: "Parts", right: "Sections of this part" };

const columnToggle = (page: Page, side: keyof typeof COLUMNS): Locator =>
  page.getByRole("button", { name: COLUMNS[side], exact: true });

const textRight = (line: Locator): Promise<number> =>
  line.evaluate((node) => {
    const range = document.createRange();
    range.selectNodeContents(node);
    return range.getBoundingClientRect().right;
  });

const columnEdge = (page: Page, side: keyof typeof COLUMNS): Locator =>
  page.getByRole("separator", { name: COLUMNS[side], exact: true });

test(
  "R-S6 a side column changes its width and closes, and the page keeps both after a reload",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1700, height: 900 });
    await page.goto("");
    const main = page.getByRole("main");
    const width = async (): Promise<number> =>
      (await main.boundingBox())?.width ?? 0;
    const edge = columnEdge(page, "left");
    const first = await width();
    expect(first / 1700).toBeGreaterThan(0.6);

    const box = await edge.boundingBox();
    if (!box) throw new Error("the edge has no box");
    const x = box.x + box.width / 2;
    await page.mouse.move(x, 500);
    await page.mouse.down();
    await page.mouse.move(x + 60, 500, { steps: 4 });
    await page.mouse.up();
    const dragged = await width();
    expect(Math.abs(first - dragged - 60)).toBeLessThan(3);

    await edge.press("Home");
    const wide = await width();
    expect(wide).toBeGreaterThan(first);
    await edge.click({ position: { x: box.width / 2, y: 300 } });
    expect(await width()).toBeLessThan(wide);
    await edge.press("Home");

    for (const side of ["left", "right"] as const) {
      const toggle = columnToggle(page, side);
      await expect(toggle).toHaveAttribute("aria-expanded", "true");
      await toggle.click();
      await expect(toggle).toHaveAttribute("aria-expanded", "false");
    }
    await expect(partLinks(page)).toHaveCount(0);
    const closed = await width();
    expect(closed).toBeGreaterThan(wide + 300);

    await page.reload();
    expect(await width()).toBe(closed);
    await columnToggle(page, "left").click();
    await columnToggle(page, "right").click();
    expect(await width()).toBe(wide);
  },
);

const cutItems = (list: Locator): Promise<string[]> =>
  list.evaluateAll((nodes) =>
    nodes
      .filter((node) => node.getClientRects().length > 0)
      .filter((node) => {
        const range = document.createRange();
        range.selectNodeContents(node);
        const row = node.closest("li, p") ?? node;
        const { height, right } = range.getBoundingClientRect();
        const line = parseFloat(getComputedStyle(node).lineHeight);
        return height > 1.5 * line || right > row.getBoundingClientRect().right;
      })
      .map((node) => node.textContent.trim()),
  );

test(
  "R-S6 each item of the side columns fits on one line at the first width",
  home,
  async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    for (const width of [1280, 1440, 1700]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("");
      const links = partLinks(page);
      expect(await cutItems(links)).toEqual([]);
      const label = page.getByText("Prototype. Synthetic data only.");
      expect(await cutItems(label.filter({ visible: true }))).toEqual([]);
      for (let part = 0; part < (await links.count()); part += 1) {
        await links.nth(part).click();
        await expect(current(page, links)).toHaveText(
          await links.nth(part).innerText(),
          { ignoreCase: true },
        );
        const items = contents(page).getByRole("link");
        expect(await cutItems(items), `part ${part + 1}`).toEqual([]);
      }
    }
  },
);

test(
  "R-S6 a long title in the list of docs stays on one line, shows in full on hover and has a full focus frame",
  { tag: tagsFor("docs/architecture/") },
  async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("docs/architecture/");
    const links = page
      .getByRole("navigation", { name: "Docs" })
      .getByRole("link");
    const rows = await links.evaluateAll((nodes) =>
      nodes.map((node) => {
        const style = getComputedStyle(node);
        const row = node.closest("li");
        return {
          lines: Math.floor(node.clientHeight / parseFloat(style.lineHeight)),
          cut: node.scrollWidth > node.clientWidth,
          dots: style.textOverflow,
          same: node.getAttribute("title") === node.textContent.trim(),
          frame: row ? getComputedStyle(row).overflow : "",
        };
      }),
    );
    expect(rows.some(({ cut }) => cut)).toBe(true);
    for (const { lines, dots, same, frame } of rows) {
      expect(lines).toBe(1);
      expect(dots).toBe("ellipsis");
      expect(same).toBe(true);
      expect(frame).toBe("visible");
    }
  },
);

test(
  "R-S6 the edge of a side column has a focus frame for the keyboard, not for the mouse",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("");
    const edge = columnEdge(page, "right");
    const box = await edge.boundingBox();
    if (!box) throw new Error("the edge has no box");
    const x = box.x + box.width / 2;
    await page.mouse.move(x, 500);
    await page.mouse.down();
    await page.mouse.move(x - 40, 500, { steps: 4 });
    await page.mouse.up();
    await expect(edge).toBeFocused();
    await expect(edge).toHaveCSS("outline-style", "none");
    await edge.press("ArrowLeft");
    await expect(edge).toHaveCSS("outline-style", "solid");
  },
);

test(
  "R-S6 a narrow page has no control of the side columns and shows the parts, also when the column is closed",
  home,
  async ({ page }) => {
    await page.goto("");
    await columnToggle(page, "left").click();
    await page.setViewportSize({ width: 700, height: 900 });
    await expect(page.getByRole("separator")).toHaveCount(0);
    await expect(columnToggle(page, "left")).toHaveCount(0);
    await expect(columnToggle(page, "right")).toHaveCount(0);
    await expect(partLinks(page).first()).toBeVisible();
  },
);

test(
  "R-S4 the print view shows each diagram inside the page",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("");
    await page.emulateMedia({ media: "print" });
    const boxes = await page
      .locator("figure svg")
      .evaluateAll((nodes) =>
        nodes.map((node) => node.getBoundingClientRect().toJSON()),
      );
    expect(boxes.length).toBeGreaterThan(0);
    for (const { left, right } of boxes) {
      expect(left).toBeGreaterThanOrEqual(0);
      expect(right).toBeLessThanOrEqual(1280);
    }
  },
);

test(
  "R-S4 the print view shows the full title while the left column is closed",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("");
    const label = page
      .getByRole("main")
      .getByText("Prototype. Synthetic data only.", { exact: true });
    await columnToggle(page, "left").click();
    await expect(label).toBeVisible();
    await page.emulateMedia({ media: "print" });
    await expect(label).toBeHidden();
    await expect(
      page.getByRole("heading", { level: 1, name: "Referral gap check" }),
    ).toBeInViewport({ ratio: 1 });
  },
);

test(
  "R-S6 the button of each side column is a quiet icon beside the first line of the column",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("");
    const quiet = "rgba(0, 0, 0, 0)";
    for (const [side, line] of [
      ["left", page.getByRole("link", { name: "Referral gap check" })],
      ["right", page.getByText("In this part", { exact: true })],
    ] as const) {
      const toggle = columnToggle(page, side);
      await expect(toggle).toHaveCSS("background-color", quiet);
      const button = await toggle.boundingBox();
      const text = await line.boundingBox();
      const column = await page
        .getByRole("complementary", { name: COLUMNS[side], exact: true })
        .boundingBox();
      if (!button || !text || !column) throw new Error(`no ${side} column`);
      const middle = (box: { y: number; height: number }) =>
        box.y + box.height / 2;
      expect(Math.abs(middle(button) - middle(text))).toBeLessThan(6);
      expect(button.x).toBeGreaterThanOrEqual(await textRight(line));
      expect(button.x + button.width).toBeLessThanOrEqual(
        column.x + column.width,
      );
      const panel = toggle.locator("svg");
      await expect(panel).not.toHaveCSS("background-image", "none");
      await toggle.click();
      await expect(panel).toHaveCSS("background-image", "none");
      await expect(toggle).toHaveCSS("background-color", quiet);
      await toggle.click();
    }
  },
);

for (const [mode, icon, other] of [
  ["dark", "sun", "moon"],
  ["light", "moon", "sun"],
] as const)
  test(
    `R-S4 the mode button shows only a ${icon} in the ${mode} mode`,
    home,
    async ({ page }) => {
      await page.setViewportSize({ width: 1440, height: 900 });
      await saveMode(page, mode);
      await page.goto("");
      const button = modeSwitch(page);
      const box = await button.boundingBox();
      expect(box?.width).toBe(box?.height);
      const icons = page.getByRole("complementary", { name: COLUMNS.left });
      await expect(icons.locator(`[data-icon="${icon}"]`)).toBeVisible();
      await expect(icons.locator(`[data-icon="${other}"]`)).toBeHidden();
      const text = await textRight(button);
      const start = await button.evaluate((node) => {
        const range = document.createRange();
        range.selectNodeContents(node);
        return range.getBoundingClientRect().left;
      });
      expect(text).toBeGreaterThan(start);
      expect(start).toBeGreaterThanOrEqual(
        (box?.x ?? 0) + (box?.width ?? 0) - 1,
      );
      const colours = await button.evaluate((node) => [
        getComputedStyle(node).backgroundColor,
        getComputedStyle(document.body).color,
      ]);
      expect(colours[0]).not.toBe(colours[1]);
      await button.click();
      await expect(icons.locator(`[data-icon="${other}"]`)).toBeVisible();
      await expect(icons.locator(`[data-icon="${icon}"]`)).toBeHidden();
    },
  );

test(
  "R-S6 a scrolled list item does not show through the button of the left column",
  { tag: tagsFor("docs/system-design/") },
  async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("docs/system-design/");
    const clip = await page
      .getByRole("button", { name: "Docs", exact: true })
      .locator("svg")
      .boundingBox();
    if (!clip) throw new Error("no button");
    const before = await page.screenshot({ clip });
    const covered = await page
      .getByRole("link", { name: /^ADR 0006/ })
      .first()
      .evaluate((link, icon) => {
        const column = link.closest("aside");
        if (!column) throw new Error("no column");
        column.scrollTop += link.getBoundingClientRect().top - icon.y;
        const range = document.createRange();
        range.selectNodeContents(link);
        return [...range.getClientRects()].some(
          (line) =>
            line.left < icon.x + icon.width &&
            line.right > icon.x &&
            line.top < icon.y + icon.height &&
            line.bottom > icon.y,
        );
      }, clip);
    expect(covered).toBe(true);
    expect((await page.screenshot({ clip })).equals(before)).toBe(true);
  },
);

test(
  "R-S6 the button of the narrowest left column does not cover the name of the site",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("");
    await columnEdge(page, "left").press("Home");
    const button = await columnToggle(page, "left").boundingBox();
    const right = await textRight(
      page.getByRole("link", { name: "Referral gap check" }),
    );
    expect(right).toBeLessThanOrEqual(button?.x ?? 0);
  },
);

test(
  "R-S6 a control of a side column shows only when it can close the column",
  home,
  async ({ page }) => {
    for (const width of [880, 889, 894, 900, 1266, 1275, 1280, 1300]) {
      await page.setViewportSize({ width, height: 800 });
      await page.goto("");
      for (const side of ["left", "right"] as const) {
        const toggle = columnToggle(page, side);
        const from = side === "left" ? 880 : 1266;
        const frame = await page
          .locator(".ui-frame")
          .evaluate((node) => node.clientWidth);
        await expect(toggle).toBeVisible({ visible: frame >= from });
        if (frame < from) continue;
        const column = page.locator(`aside[data-slot="${side}"]`);
        await expect(column, `${side} at ${width}`).toBeVisible();
        await toggle.click();
        await expect(column, `${side} at ${width}`).toBeHidden();
        await toggle.click();
      }
    }
  },
);

test(
  "R-S6 the label of the synthetic data stays on the screen while the left column is closed",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("");
    const label = page
      .getByText("Prototype. Synthetic data only.")
      .filter({ visible: true });
    await expect(label).toHaveCount(1);
    await columnToggle(page, "left").click();
    await expect(label).toHaveCount(1);
    await contents(page).getByRole("link").nth(2).click();
    await expect(label).toBeInViewport();
    const id = new URL(page.url()).hash.slice(1);
    const heading = page.locator(`[id="${id}"]`);
    await expect(heading).toBeInViewport();
    const text = await heading.boundingBox();
    const box = await label.boundingBox();
    if (!text || !box) throw new Error("no box");
    expect(text.y).toBeGreaterThanOrEqual(box.y + box.height);
  },
);

test(
  "R-S6 the links of the docs list use the full width of the left column",
  { tag: tagsFor("docs/system-design/") },
  async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("docs/system-design/");
    const column = page.locator('aside[data-slot="left"]');
    const inner = await column.evaluate((node) => {
      const style = getComputedStyle(node);
      return (
        node.clientWidth -
        parseFloat(style.paddingLeft) -
        parseFloat(style.paddingRight)
      );
    });
    const item = await column.getByRole("listitem").first().boundingBox();
    expect(Math.abs((item?.width ?? 0) - inner)).toBeLessThan(4);
  },
);

test(
  "R-S4 the Copy button of each code block is inside the block",
  home,
  async ({ page }) => {
    await page.goto("");
    const outside = await page.evaluate(
      () =>
        [...document.querySelectorAll(".ui-copy-button")].filter((block) => {
          const button = block.querySelector("button")?.getBoundingClientRect();
          const code = block.getBoundingClientRect();
          return !(
            button &&
            button.top >= code.top &&
            button.bottom <= code.bottom &&
            button.right <= code.right
          );
        }).length,
    );
    expect(outside).toBe(0);
    expect(await copyButtons(page).count()).toBeGreaterThan(0);
  },
);

test(
  "R-S4 the Copy button of a table cell does not cover the command",
  home,
  async ({ page }) => {
    for (const width of [1920, 1440, 375]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("");
      const blocks = page.locator("main td > .code-block:visible");
      expect(await blocks.count()).toBeGreaterThan(0);
      const covered = await blocks.evaluateAll((nodes) =>
        nodes
          .filter((block) => {
            const range = document.createRange();
            range.selectNodeContents(block.querySelector("code") ?? block);
            const button = block.querySelector("button");
            return (
              range.getBoundingClientRect().right >
              (button?.getBoundingClientRect().left ?? 0)
            );
          })
          .map((block) => block.querySelector("code")?.textContent),
      );
      expect(covered, `${width} px`).toEqual([]);
    }
  },
);

test(
  "R-S4 the search opens with its keys, finds a case and opens the note of the case",
  home,
  async ({ page }) => {
    const found = await watch(page);
    await page.goto("");
    const dialog = page.getByRole("dialog", { name: "Search" });
    await expect(dialog).toBeHidden();
    await page.keyboard.press("ControlOrMeta+k");
    await expect(dialog).toBeVisible();
    await dialog.getByRole("button", { name: "Questions" }).click();
    await expect(dialog.getByRole("option", { name: /^make / })).toHaveCount(0);
    await dialog.getByRole("button", { name: "All" }).click();
    await dialog.getByRole("combobox").fill("case-10");
    const result = dialog.getByRole("option", { name: /case-10/ });
    await expect(result).toHaveCount(1);
    await page.keyboard.press("Enter");
    await expect(dialog).toBeHidden();
    await expect(page).toHaveURL(/#case-10$/);
    await expect(
      page.getByRole("heading", { name: "case-10", exact: true }),
    ).toBeInViewport();
    await page.getByRole("button", { name: /^Search/ }).click();
    await expect(dialog).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(dialog).toBeHidden();
    await page.locator("body").press("/");
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole("combobox")).toHaveValue("case-10");
    expect(found.problems).toEqual([]);
  },
);

test(
  "R-S4 each section title has its number and a link to itself, and each question has its ID",
  home,
  async ({ page }) => {
    await page.goto("");
    const title = page.locator("#the-idea > h2");
    await expect(title).toContainText(/^\s*1\.1\s+The idea/);
    const link = title.getByRole("link");
    await expect(link).toHaveAttribute("href", "#the-idea");
    await title.hover();
    await expect(link).toHaveCSS("opacity", "1");
    const numbers = await page
      .locator("main section[data-section] > h2 > .number")
      .allTextContents();
    expect(new Set(numbers).size).toBe(numbers.length);
    expect(numbers.every((number) => /^\d+\.\d+$/.test(number))).toBe(true);
    const question = page.locator("#q7");
    await expect(question.getByRole("link", { name: "Q7" })).toHaveAttribute(
      "href",
      "#q7",
    );
    const colours = await question.evaluate((node) => [
      getComputedStyle(node.querySelector(".a") ?? node).color,
      getComputedStyle(node.querySelector(".src") ?? node).color,
      getComputedStyle(document.body).color,
    ]);
    expect(colours[0]).toBe(colours[2]);
    expect(colours[1]).not.toBe(colours[2]);
  },
);

test(
  "R-S4 each table header of the home page is on one line",
  home,
  async ({ page }) => {
    for (const width of [600, 1280]) {
      await page.setViewportSize({ width, height: 800 });
      await page.goto("");
      const wrapped = await page.evaluate(() =>
        [...document.querySelectorAll("main thead th")]
          .filter((head) => {
            const range = document.createRange();
            range.selectNodeContents(head);
            const tops = [...range.getClientRects()].map((box) =>
              Math.round(box.top),
            );
            return new Set(tops).size > 1;
          })
          .map((head) => head.textContent),
      );
      expect(wrapped).toEqual([]);
    }
  },
);

test(
  "R-S6 the bar at the top of a narrow page lets the page show through",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 600, height: 800 });
    await page.goto("");
    const bar = page.locator('.ui-frame > [data-slot="left"]');
    await expect(bar).toHaveCSS("backdrop-filter", /blur/);
    await expect(bar).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
    const tint = await bar.evaluate((node) =>
      Number(getComputedStyle(node, "::before").opacity),
    );
    expect(tint).toBeGreaterThan(0.5);
    expect(tint).toBeLessThan(1);
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.setViewportSize({ width: 1280, height: 800 });
    await expect(bar).toHaveCSS("backdrop-filter", "none");
  },
);

test(
  "R-S4 a command in a sentence is a button that copies the command",
  home,
  async ({ page, context }) => {
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    await page.goto("");
    const commands = page.locator("main [data-copy-inline]");
    expect(await commands.count()).toBeGreaterThan(0);
    expect(await page.locator("main pre [data-copy-inline]").count()).toBe(0);
    expect(await page.locator("main a [data-copy-inline]").count()).toBe(0);
    const command = commands.first();
    const text = ((await command.textContent()) ?? "").trim();
    await expect(command).toHaveAccessibleName(`Copy ${text}`);
    await command.focus();
    await page.keyboard.press("Enter");
    await expect(command).toHaveAttribute("data-state", "done");
    await expect(page.locator("[data-copy-live]")).toHaveText(`Copied ${text}`);
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
      text,
    );
  },
);

test(
  "R-S4 a code block names its language on its top border",
  home,
  async ({ page }) => {
    await page.goto("");
    const labels = page.locator(
      'main .code-block > [data-part="language"]:visible',
    );
    expect(await labels.allTextContents()).toContain("shell");
    const wrong = await labels.evaluateAll(
      (found) =>
        found.filter((label) => {
          const block = label.parentElement?.getBoundingClientRect();
          const button = label.parentElement
            ?.querySelector("button")
            ?.getBoundingClientRect();
          const own = label.getBoundingClientRect();
          return !(
            block &&
            button &&
            own.top < block.top &&
            own.bottom > block.top &&
            own.left >= block.left &&
            own.right <= button.left
          );
        }).length,
    );
    expect(wrong).toBe(0);
  },
);

test(
  "R-S4 the role chips of the FAQ show one role, and a link to a hidden question shows all roles",
  home,
  async ({ page }) => {
    await page.goto("");
    const bar = page.locator("[data-faq-roles]");
    const chips = bar.getByRole("button");
    const questions = page.locator("main .qa");
    const total = await questions.count();
    expect(await chips.count()).toBeGreaterThan(2);
    await expect(bar.getByRole("status")).toHaveText(
      `${total} of ${total} questions`,
    );
    await chips.last().click();
    await expect(chips.last()).toHaveAttribute("aria-pressed", "true");
    await expect(chips.first()).toHaveAttribute("aria-pressed", "false");
    const shown = await page.locator("main .qa:visible").count();
    expect(shown).toBeGreaterThan(0);
    expect(shown).toBeLessThan(total);
    await expect(bar.getByRole("status")).toHaveText(
      `${shown} of ${total} questions`,
    );
    await expect(page.locator("#q1")).toBeHidden();
    await page.evaluate(() => {
      location.hash = "#q1";
    });
    await expect(page.locator("#q1")).toBeInViewport();
    await expect(chips.first()).toHaveAttribute("aria-pressed", "true");
    await expect(page.locator("main .qa:visible")).toHaveCount(total);
  },
);

test(
  "R-S4 a part title starts with its number and has no line above or below it",
  home,
  async ({ page }) => {
    await page.goto("");
    const titles = page.locator("main section > header > h1");
    const texts = (await titles.allTextContents()).map((text) => text.trim());
    expect(texts.length).toBeGreaterThan(1);
    texts.forEach((text, at) =>
      expect(text).toMatch(new RegExp(`^${at + 1}\\.\\s+\\S`)),
    );
    await expect(
      page.locator("main section > header:has(> h1) > *"),
    ).toHaveCount(texts.length);
  },
);

test(
  "R-S4 the contents list shows the same section numbers as the text",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1700, height: 900 });
    await page.goto("");
    await partLinks(page).nth(2).click();
    const links = contents(page).getByRole("link");
    await expect(links.first()).toHaveText(/^\s*3\.1 /);
    for (const link of await links.all()) {
      const number = (await link.textContent())?.trim().split(" ")[0] ?? "";
      const href = (await link.getAttribute("href")) ?? "";
      await expect(
        page.locator(`[id="${href.slice(1)}"] > h2 > .number`),
      ).toHaveText(number);
    }
  },
);

test(
  "R-S4 the head of a table that fits stays at the top of the window",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 800 });
    await page.goto("");
    const table = page.locator("main .ui-table:has(#make-targets)");
    await expect(table).toHaveAttribute("data-fits", "");
    await table.locator("tbody tr").nth(30).scrollIntoViewIfNeeded();
    const head = table.locator("thead th").first();
    await expect(head).toBeInViewport();
    const box = await head.boundingBox();
    expect(Math.round(box?.y ?? -1)).toBeLessThan(200);
  },
);

test(
  "R-S4 a group chip shows only the make targets of its group and counts them",
  home,
  async ({ page }) => {
    await page.goto("");
    const rows = page.locator("#make-targets tbody tr");
    const total = await rows.count();
    const group = page.getByRole("group", { name: "Group of targets" });
    await group.getByRole("button", { name: "Website" }).click();
    const shown = page.locator("#make-targets tbody tr:visible");
    const names = await shown.locator("td pre").allTextContents();
    expect(names.length).toBeGreaterThan(0);
    expect(names.every((name) => name.trim().startsWith("make web-"))).toBe(
      true,
    );
    await expect(
      page.getByText(`${names.length} of ${total} make targets`, {
        exact: true,
      }),
    ).toBeVisible();
    await expect(group.getByRole("button", { name: "Other" })).toHaveCount(0);
  },
);

test(
  "R-S4 a diagram opens large, and Close and Escape put it back",
  home,
  async ({ page }) => {
    await page.goto("");
    const box = page.locator("[data-diagram]").first();
    const open = box.getByRole("button", { name: /^Open large/ });
    const svg = box.locator("svg[viewBox]").and(box.locator("[role=img]"));
    const before = (await svg.boundingBox())?.width ?? 0;
    for (const leave of ["close", "escape"]) {
      await open.click();
      const dialog = page.getByRole("dialog");
      await expect(dialog.locator("svg[role=img]")).toBeVisible();
      expect((await svg.boundingBox())?.width ?? 0).toBeGreaterThan(before);
      if (leave === "close")
        await dialog.getByRole("button", { name: "Close" }).click();
      else await page.keyboard.press("Escape");
      await expect(dialog).toBeHidden();
      await expect(box.locator("figure svg[role=img]")).toBeVisible();
      await expect(open).toBeFocused();
    }
  },
);

test(
  "R-S4 a diagram on a phone keeps a readable width and scrolls in its own box",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 800 });
    await page.goto("");
    const view = page.locator("[data-diagram-view]").first();
    const size = await view.evaluate((box) => [
      box.scrollWidth,
      box.clientWidth,
      document.documentElement.scrollWidth - window.innerWidth,
    ]);
    expect(size[0]).toBeGreaterThan(800);
    expect(size[1]).toBeLessThan(390);
    expect(size[2]).toBeLessThanOrEqual(0);
  },
);

test(
  "R-S6 code, labels and small text are 14 px or more",
  home,
  async ({ page }) => {
    await page.goto("");
    const small = await page.evaluate(
      () =>
        [
          ...document.querySelectorAll(
            "main pre code, main th, main figcaption, .ui-part-nav a, .ui-toc a, .code-block > [data-part='language']",
          ),
        ].filter((node) => parseFloat(getComputedStyle(node).fontSize) < 14)
          .length,
    );
    expect(small).toBe(0);
  },
);

test(
  "R-S4 each part ends with links to the part before and after it and to its source",
  home,
  async ({ page }) => {
    await page.goto("");
    const ends = page.getByRole("navigation", { name: /^After: / });
    const total = await page.locator("main section > header > h1").count();
    await expect(ends).toHaveCount(total);
    await expect(ends.getByRole("link", { name: /^Next: / })).toHaveCount(
      total - 1,
    );
    await expect(ends.getByRole("link", { name: /^← Previous: / })).toHaveCount(
      total - 1,
    );
    await expect(ends.getByRole("link", { name: "View source" })).toHaveCount(
      total,
    );
    const foot = page.locator("main footer");
    await expect(foot).toContainText(
      /Built from commit [0-9a-f]{7,} of \d{4}-\d{2}-\d{2}/,
    );
    await foot.getByRole("link", { name: "Back to top" }).click();
    await expect(
      page.getByRole("main").getByRole("heading", { level: 1 }).first(),
    ).toBeInViewport();
  },
);

test(
  "R-S4 each link into the home page has its target",
  home,
  async ({ page }) => {
    await page.goto("");
    const lost = await page.evaluate(() =>
      [...document.querySelectorAll('main a[href^="#"]')]
        .map((link) => link.getAttribute("href") ?? "")
        .filter((href) => document.getElementById(href.slice(1)) === null),
    );
    expect(lost).toEqual([]);
  },
);

test(
  "R-S4 a page with no contents column has a menu of the part with its sections",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 800 });
    await page.goto("");
    const menu = page.locator(".part-menu").nth(2);
    await expect(menu).toBeHidden();
    await page.setViewportSize({ width: 800, height: 800 });
    await expect(menu).toBeVisible();
    const link = menu.getByRole("link", { name: /Data flow$/ });
    await expect(link).toBeHidden();
    await menu.locator("summary").click();
    await link.click();
    await expect(page.locator("#data-flow h2")).toBeInViewport();
  },
);

test(
  "R-S6 the skip link is the first stop of the Tab key and goes to the text",
  home,
  async ({ page }) => {
    await page.goto("");
    await page.keyboard.press("Tab");
    const skip = page.getByRole("link", { name: "Skip to the text" });
    await expect(skip).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.locator("#main")).toBeFocused();
  },
);

test(
  "R-S4 the page has a description and the tags of a shared link",
  home,
  async ({ page }) => {
    await page.goto("");
    for (const tag of [
      'meta[name="description"]',
      'meta[property="og:description"]',
      'meta[property="og:title"]',
    ])
      await expect(page.locator(tag)).toHaveAttribute("content", /\S{3,}/);
    await expect(page.locator('meta[property="og:url"]')).toHaveAttribute(
      "content",
      /^https:\/\/.+\/acme-reference-check\/$/,
    );
  },
);

test(
  "R-S4 a phone shows what each make target does with no scroll to the side",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 800 });
    await page.goto("");
    const text = page.locator("#make-targets tbody tr").first().locator("td");
    await expect(text.nth(1)).toBeHidden();
    await expect(text.nth(2)).toBeVisible();
    const wider = await page
      .locator("main .ui-table:has(#make-targets)")
      .evaluate((table) => table.scrollWidth - table.clientWidth);
    expect(wider).toBeLessThanOrEqual(0);
  },
);

test(
  "R-S6 each metric name of the eval tables looks like code in the text",
  home,
  async ({ page }) => {
    await page.goto("");
    const look = (node: Element) => {
      const style = getComputedStyle(node);
      return `${style.color} ${style.fontStyle}`;
    };
    const code = await page.locator("main p > code").first().evaluate(look);
    const names = page
      .getByRole("table")
      .filter({ hasText: "recall_missing" })
      .getByRole("rowheader");
    const looks = await names.evaluateAll((nodes) =>
      nodes.map((node) => {
        const style = getComputedStyle(node);
        return `${style.color} ${style.fontStyle}`;
      }),
    );
    expect(looks.length).toBeGreaterThan(8);
    expect(new Set(looks)).toEqual(new Set([code]));
  },
);

for (const width of [1700, 1200, 390]) {
  test(
    `R-S6 the page starts with the site name, a lead and a glow over the full main column, at ${width} px`,
    home,
    async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("");
      const glow = page.locator("main header:has(> h1) > [aria-hidden]");
      await expect(glow).toHaveCount(1);
      await expect(glow).toHaveCSS("background-image", /radial-gradient/);
      await expect(glow).toHaveCSS("pointer-events", "none");
      const main = await page.getByRole("main").boundingBox();
      const box = await glow.boundingBox();
      if (!main || !box) throw new Error("no box");
      expect(Math.abs(box.x - main.x)).toBeLessThanOrEqual(1);
      expect(Math.abs(box.y - main.y)).toBeLessThanOrEqual(1);
      expect(Math.abs(box.width - main.width)).toBeLessThanOrEqual(1);
      expect(box.height).toBeGreaterThanOrEqual(900);
      const card = page.getByRole("main").getByText("Start here").first();
      const front = await card.evaluate((node) => {
        node.scrollIntoView({ block: "center", behavior: "instant" });
        const at = node.getBoundingClientRect();
        return node.contains(
          document.elementFromPoint(at.left + 4, at.top + at.height / 2),
        );
      });
      expect(front).toBe(true);
      await scrollTo(page, 0);
      const title = page.getByRole("main").getByRole("heading", { level: 1 });
      await expect(title.first()).toHaveText(await page.title());
      await expect(title.first()).toBeInViewport();
      const lead = await page
        .locator('meta[name="description"]')
        .getAttribute("content");
      await expect(
        page.getByRole("main").getByText(lead ?? "", { exact: true }),
      ).toBeInViewport();
      const sizes = await title.evaluateAll((nodes) =>
        nodes.map((node) => parseFloat(getComputedStyle(node).fontSize)),
      );
      expect(sizes[0]).toBeGreaterThanOrEqual(sizes[1] ?? 999);
      const lefts = await title.evaluateAll((nodes) =>
        nodes.map((node) => Math.round(node.getBoundingClientRect().left)),
      );
      expect(new Set(lefts).size).toBe(1);
      const over = await page.evaluate(
        () => document.documentElement.scrollWidth - window.innerWidth,
      );
      expect(over).toBeLessThanOrEqual(0);
      await page.emulateMedia({ media: "print" });
      await expect(glow).toBeHidden();
    },
  );
}

test(
  "R-S4 each start card names one role and takes the reader to its 2 sections",
  home,
  async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    for (const [role, targets] of [
      ["General practitioner", ["The idea", "General practitioner"]],
      ["AI engineer", ["Data flow", "Each eval metric"]],
      ["Tech lead", ["The key decision", "Install"]],
    ] as const)
      for (const [at, target] of targets.entries()) {
        await page.goto("");
        const card = page
          .locator(".ui-card")
          .filter({ hasText: "Start here" })
          .filter({ hasText: role });
        await card.getByRole("link").nth(at).click();
        await expect(
          page
            .getByRole("main")
            .getByRole("heading", { level: 2 })
            .filter({ hasText: target })
            .first(),
        ).toBeInViewport();
      }
  },
);

test("R-S4 each key result says if its goal is met", home, async ({ page }) => {
  await page.goto("");
  const tiles = page
    .getByRole("main")
    .locator("dl > div")
    .filter({ hasText: "Goal:" });
  const total = await tiles.count();
  expect(total).toBeGreaterThan(2);
  await expect(tiles.getByText(/^Goal (not )?met$/)).toHaveCount(total);
});

test(
  "R-S4 the latency chart names the target line with its value and shows the time of each step",
  home,
  async ({ page }) => {
    await page.goto("");
    const chart = page.locator(".latency");
    const line = await chart.locator('line[data-part="target"]').boundingBox();
    const name = await chart
      .locator("svg text", { hasText: /^Target \d+(\.\d+)? s$/ })
      .boundingBox();
    if (!line || !name) throw new Error("no box");
    const gap = line.y - (name.y + name.height);
    expect(gap).toBeGreaterThanOrEqual(-2);
    expect(gap).toBeLessThan(16);
    await expect(
      chart.getByText(/measured$/).and(chart.locator(":visible")),
    ).toHaveCount(0);
    const steps = await chart.locator('[data-part="label"]').count();
    expect(steps).toBeGreaterThan(5);
    const times = chart.locator('[data-part="number"]:visible');
    await expect(times).toHaveCount(steps);
    await expect(times.filter({ hasText: /^\d+(\.\d+)?( s)?$/ })).toHaveCount(
      steps,
    );
    expect((await chart.boundingBox())?.height ?? 999).toBeLessThan(600);
  },
);

test(
  "R-S4 the home page shows each diagram one time",
  home,
  async ({ page }) => {
    await page.goto("");
    const names = await page
      .locator("main [data-diagram] svg[role=img] > title")
      .allTextContents();
    expect(names.length).toBeGreaterThan(5);
    expect(new Set(names).size).toBe(names.length);
  },
);

test(
  "R-S4 a FAQ answer has the text colour and its source line is muted",
  home,
  async ({ page }) => {
    await page.goto("");
    const item = page.locator("#q1");
    const colour = (node: Element) => getComputedStyle(node).color;
    const body = await page.locator("main li").first().evaluate(colour);
    expect(await item.locator(".a").first().evaluate(colour)).toBe(body);
    expect(await item.locator(".src").first().evaluate(colour)).not.toBe(body);
  },
);

test(
  "R-S4 no command that the reader can copy has a placeholder",
  home,
  async ({ page }) => {
    await page.goto("");
    const commands = await page.locator("main pre > code").allTextContents();
    expect(commands.length).toBeGreaterThan(10);
    expect(commands.filter((text) => /<repo|<url|TODO/i.test(text))).toEqual(
      [],
    );
  },
);

test(
  "R-S4 the eval metrics have one table for each split",
  home,
  async ({ page }) => {
    await page.goto("");
    for (const name of ["All cases", "Dev split", "Test split"]) {
      const table = page.getByRole("table", { name });
      await expect(table).toHaveCount(1);
      await expect(
        table.getByRole("rowheader", { name: "recall_missing" }),
      ).toHaveCount(1);
      await expect(
        table.getByRole("columnheader", { name: "split" }),
      ).toHaveCount(0);
    }
  },
);

test(
  "R-S4 a link that opens a new tab has a mark, and a link in the page has none",
  home,
  async ({ page }) => {
    await page.goto("");
    const marks = (selector: string) =>
      page
        .locator(selector)
        .evaluateAll((nodes) =>
          nodes.map((node) =>
            getComputedStyle(node, "::after").content.includes("\u2197"),
          ),
        );
    const out = await marks('main a[target="_blank"]');
    expect(out.length).toBeGreaterThan(20);
    expect(out.every(Boolean)).toBe(true);
    const inside = await marks('main a[href^="#"]');
    expect(inside.length).toBeGreaterThan(20);
    expect(inside.some(Boolean)).toBe(false);
  },
);

test(
  "R-S4 a warning and a precondition are callouts, and a key looks like a key",
  home,
  async ({ page }) => {
    await page.goto("");
    const callouts = page.locator("main .ui-callout");
    for (const text of [
      "Do not expose the server to a network",
      "Use the API for tests on this computer only",
      "The check does not run without the audit key",
    ])
      await expect(callouts.filter({ hasText: text })).toHaveCount(1);
    await expect(page.locator("main")).not.toContainText("Warning: ");
    await expect(page.locator("main kbd")).toHaveText(["Ctrl + C"]);
  },
);

test(
  "R-S4 the tab, the brand link and the footer show one site name",
  home,
  async ({ page }) => {
    await page.goto("");
    const name = await page.title();
    await expect(page.locator('meta[property="og:title"]')).toHaveAttribute(
      "content",
      name,
    );
    await expect(
      page.getByRole("link", { name, exact: true }).first(),
    ).toBeVisible();
    await expect(page.locator("main footer")).toContainText(name);
  },
);

for (const mode of MODES)
  test(
    `R-S6 the mode button keeps one line in ${mode} mode and the progress shows no percent`,
    home,
    async ({ page }) => {
      await page.emulateMedia({ colorScheme: mode });
      await page.setViewportSize({ width: 1280, height: 800 });
      await page.goto("");
      const lines = await modeSwitch(page).evaluate((button) => {
        const range = document.createRange();
        range.selectNodeContents(button);
        const tops = [...range.getClientRects()].map((r) => Math.round(r.top));
        return Math.max(...tops) - Math.min(...tops);
      });
      expect(lines).toBeLessThan(12);
      await expect(
        page.getByText(/^\d+%$/).and(page.locator("aside *")),
      ).toBeHidden();
    },
  );

test(
  "R-S4 the search opens with its keys and its button while the left column is closed",
  home,
  async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("");
    const dialog = page.getByRole("dialog", { name: "Search" });
    const button = page.getByRole("button", { name: /^Search/ });
    await columnToggle(page, "left").click();
    await expect(
      page.getByRole("main").and(page.locator(":has(button)")),
    ).toBeVisible();
    await expect(button).toBeVisible();
    const edges = await page.evaluate(() => {
      const box = (selector: string) => {
        const found = document.querySelector(selector)?.getBoundingClientRect();
        return found && [found.left, found.right, found.top, found.bottom];
      };
      return {
        bar: box(".left-collapsed-label"),
        glow: box("main header > [aria-hidden]"),
        main: box("main"),
      };
    });
    expect(edges.bar?.slice(0, 3)).toEqual(edges.main?.slice(0, 3));
    expect(edges.glow?.[2]).toBe(edges.bar?.[3]);
    const covered = await columnToggle(page, "left").evaluate((node) => {
      const box = node.getBoundingClientRect();
      return [box.top + 3, box.bottom - 3].some((y) => {
        const top = document.elementFromPoint(box.left + box.width / 2, y);
        return !node.contains(top);
      });
    });
    expect(covered).toBe(false);
    for (const key of ["ControlOrMeta+k", "/"]) {
      await page.locator("body").press(key);
      await expect(dialog).toBeVisible();
      await page.keyboard.press("Escape");
      await expect(dialog).toBeHidden();
    }
    await button.click();
    await dialog.getByRole("combobox").fill("latency budget");
    await page.keyboard.press("Enter");
    await expect(dialog).toBeHidden();
    await expect(page.locator("#latency-budget > h2")).toBeInViewport();
    await columnToggle(page, "left").click();
    await expect(
      page
        .getByRole("complementary", { name: "Parts" })
        .and(page.locator(":has([data-ui-search-dialog])")),
    ).toBeVisible();
    await page.reload();
    await page.locator("body").press("ControlOrMeta+k");
    await expect(dialog).toBeVisible();
  },
);

for (const width of [1440, 390])
  test(
    `R-S4 the search shows an icon for each result and its full hint, at ${width} px`,
    home,
    async ({ page }) => {
      await page.setViewportSize({ width, height: 800 });
      await page.goto("");
      await page.getByRole("button", { name: /^Search/ }).click();
      const dialog = page.getByRole("dialog", { name: "Search" });
      const all = await dialog.getByRole("option").count();
      expect(all).toBeGreaterThan(100);
      await expect(
        dialog.getByRole("option").filter({ has: page.locator("svg") }),
      ).toHaveCount(all);
      const spare = await dialog.getByRole("combobox").evaluate((node) => {
        if (!(node instanceof HTMLInputElement)) return -1;
        const pen = document.createElement("canvas").getContext("2d");
        if (!pen) return -1;
        const style = getComputedStyle(node);
        pen.font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
        return node.clientWidth - pen.measureText(node.placeholder).width;
      });
      expect(spare).toBeGreaterThanOrEqual(0);
    },
  );

test(
  "R-S4 the API reference shows each status code with no scroll, an example call and its result",
  home,
  async ({ page }) => {
    await page.goto("");
    for (const width of [1280, 1440, 1920]) {
      await page.setViewportSize({ width, height: 900 });
      const row = page.getByRole("row", { name: /POST \/v1\/check/ });
      await expect(row).toContainText("200 401 403 413 415 422 429 500 503");
      await expect(row).not.toContainText("text/plain");
      const cut = await row.evaluate((node) => {
        const table = node.closest("table");
        const box = table?.parentElement;
        return Math.max(
          (table?.scrollWidth ?? 0) - (table?.clientWidth ?? 0),
          (box?.scrollWidth ?? 0) - (box?.clientWidth ?? 0),
        );
      });
      expect(cut, `${width} px`).toBeLessThanOrEqual(1);
    }
    const codes = page.getByRole("row").filter({ hasText: "rate_limited" });
    await expect(codes).toContainText("429");
    const call = page.getByRole("button", { name: /Copy.*\/v1\/check/ });
    await expect(call.first()).toBeVisible();
    const result = page.getByText('"request_id": "sr-008"').first();
    await expect(result).toBeVisible();
  },
);

test(
  "R-S4 the MCP part says that no server exists and links the CLI and the API",
  home,
  async ({ page }) => {
    await page.goto("#mcp");
    await expect(
      page.getByText("no Model Context Protocol (MCP) server"),
    ).toBeInViewport();
    for (const [way, id] of [
      ["CLI", "cli-reference"],
      ["HTTP API", "api-reference"],
    ] as const) {
      const row = page.getByRole("row", { name: new RegExp(`^${way} `) });
      await expect(row.getByRole("link")).toHaveAttribute("href", `#${id}`);
    }
  },
);
