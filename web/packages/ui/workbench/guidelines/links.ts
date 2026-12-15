import { dirname } from "node:path";
import { fileURLToPath } from "node:url";

type Anchor = {
  type?: string;
  properties?: Record<string, unknown>;
  children?: Anchor[];
};

type Context = {
  setProperty: (node: Anchor, key: string, value: unknown) => void;
  replaceNode: (node: Anchor, nodes: Anchor[]) => void;
};

const GUIDE = /^(?:\.\/)?([a-z0-9-]+)\.md(#.*)?$/;

const OUTSIDE = /^([a-z][a-z0-9+.-]*:|#|\/)/i;

export const guideHref = (href: unknown) => {
  if (typeof href !== "string" || OUTSIDE.test(href)) return undefined;
  const found = GUIDE.exec(href);
  return found ? `../${found[1]}/${found[2] ?? ""}` : "";
};

export const guideLinks =
  (docs: string) =>
  ({ fileURL }: { fileURL: URL | undefined }) =>
    fileURL && dirname(fileURLToPath(fileURL)) === docs
      ? {
          name: "odere_ds/guide-links",
          element: {
            filter: ["a"],
            visit: (node: Anchor, context: Context) => {
              const href = guideHref(node.properties?.["href"]);
              if (href) context.setProperty(node, "href", href);
              if (href === "") context.replaceNode(node, node.children ?? []);
            },
          },
        }
      : null;
