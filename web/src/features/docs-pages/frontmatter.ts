import { z } from "astro/zod";

export const docFrontmatter = z.strictObject({
  description: z.string().min(1).max(200).endsWith("."),
  tags: z
    .array(z.string().regex(/^[a-z][a-z0-9-]*$/))
    .min(1)
    .max(5),
  timestamp: z.coerce.date(),
});
