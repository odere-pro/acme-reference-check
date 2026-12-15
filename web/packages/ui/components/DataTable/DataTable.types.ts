import type { Tone } from "../Badge/Badge.types.ts";

export type Props = {
  csv: string;
  id?: string;
  caption?: string;
  badges?: Record<string, Tone>;
  tagColumns?: string[];
};
