export type Key = "s1" | "s2" | "s3" | "s4" | "s5" | "s6" | "done" | "target";

export type Props = {
  items: { key: Key; label: string }[];
};
