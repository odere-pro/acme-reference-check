import type { Dataset } from "../../data/schema";

type ReviewRow = Dataset<"review">[number];
type Note = Dataset<"notes">[string];
export type NoteView = {
  id: string;
  text: string;
  medications: string[];
  labs: string[];
};
export type Facets = { split: string[]; tags: string[]; result: string[] };

export const BOTTOM_LINE = /^\s*\*\*Bottom line:\*\* /;

export function noteView(id: string, note: Note): NoteView {
  const medications = note.medications.map((m) => `${m.text} (${m.status})`);
  const labs = note.labs.map((lab) => `${lab.code}, ${lab.effective}`);
  return {
    id: `note-${id}`,
    text: note.text,
    medications: medications.length > 0 ? medications : ["None"],
    labs: labs.length > 0 ? labs : ["None"],
  };
}

export function reviewNotes(
  rows: ReviewRow[],
  notes: Dataset<"notes">,
): NoteView[] {
  return rows.map((row) => {
    const note = notes[row.id];
    if (note === undefined)
      throw new Error(`the review case has no masked note: ${row.id}`);
    return noteView(row.id, note);
  });
}

export function facets(rows: ReviewRow[]): Facets {
  const sorted = (values: string[]): string[] => [...new Set(values)].sort();
  return {
    split: sorted(rows.map((row) => row.split)),
    tags: sorted(rows.flatMap((row) => row.tags.split(" ").filter(Boolean))),
    result: sorted(rows.map((row) => row.result)),
  };
}

export function evidenceMarkdown(evidence: string): string {
  return evidence.replace(BOTTOM_LINE, "");
}
