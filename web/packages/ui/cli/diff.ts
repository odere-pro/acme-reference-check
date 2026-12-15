import { existsSync, readFileSync } from "node:fs";
import { inflateSync } from "node:zlib";
import type { Result } from "./ds.ts";

export interface Image {
  width: number;
  height: number;
  pixels: Buffer;
}

const LIMIT = 0.01;
export const SIGNATURE = "89504e470d0a1a0a";
const CHANNELS: Record<number, number> = { 2: 3, 6: 4 };

class BadImage extends Error {}

const paeth = (a: number, b: number, c: number): number => {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
};

function unfilter(raw: Buffer, height: number, stride: number, step: number) {
  const out = Buffer.alloc(height * stride);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)] ?? 0;
    if (filter > 4) throw new BadImage();
    for (let x = 0; x < stride; x++) {
      const at = y * stride + x;
      const a = x >= step ? (out[at - step] ?? 0) : 0;
      const b = y > 0 ? (out[at - stride] ?? 0) : 0;
      const c = x >= step && y > 0 ? (out[at - stride - step] ?? 0) : 0;
      const guess = [0, a, b, (a + b) >> 1, paeth(a, b, c)][filter] ?? 0;
      out[at] = ((raw[y * (stride + 1) + 1 + x] ?? 0) + guess) & 255;
    }
  }
  return out;
}

export function decode(data: Buffer): Image {
  if (data.subarray(0, 8).toString("hex") !== SIGNATURE) throw new BadImage();
  const parts: Buffer[] = [];
  let header: Buffer = Buffer.alloc(0);
  for (let at = 8; at + 8 <= data.length;) {
    const size = data.readUInt32BE(at);
    const type = data.toString("latin1", at + 4, at + 8);
    const body = data.subarray(at + 8, at + 8 + size);
    if (type === "IHDR") header = body;
    if (type === "IDAT") parts.push(body);
    at += size + 12;
  }
  if (header.length !== 13) throw new BadImage();
  const width = header.readUInt32BE(0);
  const height = header.readUInt32BE(4);
  const step = CHANNELS[header[9] ?? 0];
  if (header[8] !== 8 || !step || header[12] !== 0) throw new BadImage();
  if (!width || !height) throw new BadImage();
  const raw = inflateSync(Buffer.concat(parts));
  if (raw.length < height * (width * step + 1)) throw new BadImage();
  const plain = unfilter(raw, height, width * step, step);
  const pixels = Buffer.alloc(width * height * 4, 255);
  for (let index = 0; index < width * height; index++) {
    plain.copy(pixels, index * 4, index * step, index * step + step);
  }
  return { width, height, pixels };
}

function changed(a: Image, b: Image): number {
  let count = 0;
  for (let index = 0; index < a.pixels.length; index += 4) {
    if (a.pixels.readUInt32BE(index) !== b.pixels.readUInt32BE(index)) count++;
  }
  return count;
}

function load(path: string): Image {
  try {
    return decode(readFileSync(path));
  } catch {
    throw new BadImage(path);
  }
}

export function diff(args: string[]): Result {
  if (args.length !== 2) {
    return { code: 2, out: "", err: "ds: ds diff <a.png> <b.png>\n" };
  }
  const missing = args.find((path) => !existsSync(path));
  if (missing) return { code: 2, out: "", err: `ds: no file ${missing}\n` };
  let a: Image;
  let b: Image;
  try {
    [a, b] = args.map(load) as [Image, Image];
  } catch (error) {
    const path = (error as Error).message;
    return {
      code: 2,
      out: "",
      err: `ds: not an 8-bit RGB or RGBA PNG: ${path}\n`,
    };
  }
  const same = a.width === b.width && a.height === b.height;
  const total = Math.max(a.width * a.height, b.width * b.height);
  const count = same ? changed(a, b) : total;
  const share = total ? count / total : 0;
  const size = same
    ? ""
    : `size ${a.width}x${a.height} and ${b.width}x${b.height}: `;
  const out = `${size}changed ${count} of ${total} pixels, ${(share * 100).toFixed(2)}%\n`;
  return { code: share > LIMIT ? 1 : 0, out, err: "" };
}
