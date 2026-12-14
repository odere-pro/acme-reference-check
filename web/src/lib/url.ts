const OUTSIDE = /^([a-z][a-z0-9+.-]*:|#)/i;

export function withBase(base: string, path: string): string {
  if (OUTSIDE.test(path)) {
    return path;
  }
  const head = base.replace(/\/+$/, "");
  const tail = path.replace(/^\/+/, "");
  return `${head}/${tail}`;
}
