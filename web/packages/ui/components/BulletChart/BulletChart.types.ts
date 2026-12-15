export type Row = {
  label: string;
  value: number;
  target: number;
  unit: string;
};

export type Props = {
  title: string;
  rows: Row[];
  texts: { scale: string; value: string; valueKey: string; targetKey: string };
};
