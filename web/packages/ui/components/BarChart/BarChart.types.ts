export type Step = { label: string; value: number };

export type Props = {
  title: string;
  steps: Step[];
  target: number;
  measured: number;
  unit: string;
  texts: {
    budget: string;
    measured: string;
    target: string;
    measuredKey: string;
  };
};
