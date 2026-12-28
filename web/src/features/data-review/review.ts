import type { Dataset } from "../../data/schema";

type ReviewRow = Dataset<"review">[number];
type Note = Dataset<"notes">[string];
export type NoteView = {
  id: string;
  title: string;
  text: string;
  medications: string[];
  labs: string[];
  misses: string[];
  bundle: string;
};
export type Facets = { filters: string[] };

export function noteView(id: string, note: Note, misses = ""): NoteView {
  const medications = note.medications.map((m) => `${m.text} (${m.status})`);
  const labs = note.labs.map((lab) => `${lab.code}, ${lab.effective}`);
  return {
    id: `note-${id}`,
    title: id,
    text: note.text,
    medications: medications.length > 0 ? medications : ["None"],
    labs: labs.length > 0 ? labs : ["None"],
    misses: misses.split("; ").filter(Boolean),
    bundle: note.bundle,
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
    return noteView(row.id, note, row.model_misses);
  });
}

export function facets(rows: ReviewRow[]): Facets {
  const tags = rows.flatMap((row) => row.tags.split(" ").filter(Boolean));
  return { filters: ["All", "PASS", "FAIL", ...new Set(tags)] };
}
