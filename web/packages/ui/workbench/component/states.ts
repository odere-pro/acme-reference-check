export type StateGroup = { id: string; title: string; fixtures: string[] };

const EDGES = ["default", "long"];

export const stateGroups = (fixtures: Record<string, object>): StateGroup[] => {
  const names = Object.keys(fixtures);
  const only = (name: string) => names.filter((found) => found === name);
  return [
    { id: "default", title: "Default", fixtures: only("default") },
    {
      id: "variants",
      title: "Variants",
      fixtures: names.filter((name) => !EDGES.includes(name)),
    },
    { id: "long", title: "Long content", fixtures: only("long") },
  ].filter((group) => group.fixtures.length > 0);
};
