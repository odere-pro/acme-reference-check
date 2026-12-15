export const SCALE_PAGES = [
  "type",
  "space",
  "radius",
  "screens",
  "modes",
  "print",
] as const;

export type ScalePage = (typeof SCALE_PAGES)[number];

const title = (id: string) => `${id[0]?.toUpperCase()}${id.slice(1)}`;

export const FOUNDATIONS = [
  { name: "Colour", page: "foundations/colour/" },
  ...SCALE_PAGES.map((id) => ({ name: title(id), page: `foundations/${id}/` })),
];
