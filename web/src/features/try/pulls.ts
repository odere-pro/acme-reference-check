import type { Dataset } from "../../data/schema";

export function pullCommands(pulls: Dataset<"pulls">): {
  primary: string;
  others: string;
} {
  return {
    primary: `ollama pull ${pulls.primary}`,
    others: pulls.others.map((id) => `ollama pull ${id}`).join("\n"),
  };
}
