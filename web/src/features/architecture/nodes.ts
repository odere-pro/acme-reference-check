import { siteData } from "../../data";
import type { UiNode } from "../../lib/nodes";
import { withoutDiagrams } from "../docs-pages/images";
import { markdownNodes } from "../presentation/markdown";

export async function sidecarNodes(): Promise<UiNode[]> {
  const heading: UiNode = {
    type: "element",
    tag: "h3",
    attrs: {},
    children: [{ type: "text", value: "The sidecar and the kernel" }],
  };
  return [
    heading,
    ...withoutDiagrams(
      await markdownNodes(siteData.architecture.sidecar, "docs"),
    ),
  ];
}
