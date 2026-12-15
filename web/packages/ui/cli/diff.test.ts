import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { crc32, deflateSync } from "node:zlib";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { decode, diff } from "./diff.ts";

let dir: string;

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "ds-diff-"));
});

afterEach(() => {
  rmSync(dir, { recursive: true, force: true });
});

function chunk(type: string, data: Buffer): Buffer {
  const head = Buffer.alloc(4);
  head.writeUInt32BE(data.length);
  const body = Buffer.concat([Buffer.from(type, "latin1"), data]);
  const tail = Buffer.alloc(4);
  tail.writeUInt32BE(crc32(body));
  return Buffer.concat([head, body, tail]);
}

const paeth = (a: number, b: number, c: number): number => {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
};

function png(
  width: number,
  rows: number[][],
  options: { channels?: 3 | 4; filters?: number[]; depth?: number } = {},
): Buffer {
  const channels = options.channels ?? 4;
  const stride = width * channels;
  const raw: number[] = [];
  rows.forEach((row, y) => {
    const filter = options.filters?.[y % options.filters.length] ?? 0;
    const up = rows[y - 1] ?? [];
    raw.push(filter);
    row.forEach((value, x) => {
      const a = x >= channels ? (row[x - channels] ?? 0) : 0;
      const b = up[x] ?? 0;
      const c = x >= channels ? (up[x - channels] ?? 0) : 0;
      const guess = [0, a, b, (a + b) >> 1, paeth(a, b, c)][filter] ?? 0;
      raw.push((value - guess) & 255);
    });
    expect(row.length).toBe(stride);
  });
  const header = Buffer.alloc(13);
  header.writeUInt32BE(width, 0);
  header.writeUInt32BE(rows.length, 4);
  header[8] = options.depth ?? 8;
  header[9] = channels === 4 ? 6 : 2;
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk("IHDR", header),
    chunk("tEXt", Buffer.from("Comment\0SECRET-TEXT", "latin1")),
    chunk("IDAT", deflateSync(Buffer.from(raw))),
    chunk("IEND", Buffer.alloc(0)),
  ]);
}

function image(width: number, height: number, changed = 0): number[][] {
  let left = changed;
  return Array.from({ length: height }, (_, y) =>
    Array.from({ length: width }).flatMap((_, x) => {
      const value = (x * 7 + y * 13) % 251;
      const flip = left > 0 ? 1 : 0;
      left -= flip;
      return [value ^ flip, 255 - value, (value * 3) % 256, 255];
    }),
  );
}

function file(name: string, data: Buffer): string {
  const path = join(dir, name);
  writeFileSync(path, data);
  return path;
}

describe("diff", () => {
  it("R-S6 decodes each PNG filter of an RGB or RGBA image to the same pixels", () => {
    const rows = image(5, 5);
    const plain = decode(png(5, rows));
    expect(plain.width).toBe(5);
    expect(plain.height).toBe(5);
    expect(decode(png(5, rows, { filters: [1, 2, 3, 4, 0] }))).toEqual(plain);
    const rgb = rows.map((row) => row.filter((_, index) => index % 4 !== 3));
    expect(decode(png(5, rgb, { channels: 3, filters: [4, 3, 2, 1] }))).toEqual(
      plain,
    );
  });

  it("R-S6 joins the image data of several IDAT chunks", () => {
    const whole = png(4, image(4, 4));
    const start = whole.indexOf("IDAT", 0, "latin1") - 4;
    const size = whole.readUInt32BE(start);
    const data = whole.subarray(start + 8, start + 8 + size);
    const split = Buffer.concat([
      whole.subarray(0, start),
      chunk("IDAT", data.subarray(0, 5)),
      chunk("IDAT", data.subarray(5)),
      whole.subarray(start + 12 + size),
    ]);
    expect(decode(split)).toEqual(decode(whole));
  });

  it("R-S6 gives exit 0 and the share 0 for two equal images", () => {
    const a = file("a.png", png(10, image(10, 10)));
    const b = file("b.png", png(10, image(10, 10), { filters: [4] }));
    expect(diff([a, b])).toEqual({
      code: 0,
      out: "changed 0 of 100 pixels, 0.00%\n",
      err: "",
    });
  });

  it("R-S6 gives exit 0 at 1% and exit 1 above 1% of changed pixels", () => {
    const a = file("a.png", png(10, image(10, 10)));
    const one = file("one.png", png(10, image(10, 10, 1)));
    const two = file("two.png", png(10, image(10, 10, 2)));
    expect(diff([a, one])).toEqual({
      code: 0,
      out: "changed 1 of 100 pixels, 1.00%\n",
      err: "",
    });
    expect(diff([a, two])).toEqual({
      code: 1,
      out: "changed 2 of 100 pixels, 2.00%\n",
      err: "",
    });
  });

  it("R-S6 gives exit 1 and all pixels for two sizes, with numbers only", () => {
    const a = file("a.png", png(10, image(10, 10)));
    const b = file("b.png", png(10, image(10, 12)));
    const result = diff([a, b]);
    expect(result.code).toBe(1);
    expect(result.out).toBe(
      "size 10x10 and 10x12: changed 120 of 120 pixels, 100.00%\n",
    );
    expect(result.out).not.toContain("SECRET-TEXT");
  });

  it("R-S6 gives exit 2 for bad use, a missing file or a PNG that it cannot read", () => {
    const a = file("a.png", png(3, image(3, 3)));
    const text = file("text.png", Buffer.from("SECRET-TEXT"));
    const deep = file("deep.png", png(3, image(3, 3), { depth: 16 }));
    const empty = file("empty.png", png(0, image(0, 3)));
    const cut = file("cut.png", png(3, image(3, 3)).subarray(0, 40));
    for (const args of [[], [a], [a, a, a], [a, join(dir, "none.png")]]) {
      expect(diff(args).code).toBe(2);
    }
    for (const bad of [text, deep, empty, cut]) {
      const result = diff([a, bad]);
      expect(result.code).toBe(2);
      expect(result.err).toBe(`ds: not an 8-bit RGB or RGBA PNG: ${bad}\n`);
    }
    expect(diff([a, join(dir, "none.png")]).err).toBe(
      `ds: no file ${join(dir, "none.png")}\n`,
    );
  });
});
