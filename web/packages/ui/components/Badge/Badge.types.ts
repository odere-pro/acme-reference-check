export type Tone = "pass" | "fail" | "warn" | "neutral";

export type Props = {
  label: string;
  tone?: Tone;
};
