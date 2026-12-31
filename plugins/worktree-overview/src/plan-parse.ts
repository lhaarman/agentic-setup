export interface PlanSummary {
  repo?: string;
  worktree?: string;
  branch?: string;
  tier?: number | string;
  phase?: string;
  unitsDone?: number;
  unitsTotal?: number;
  verification?: string;
  grillOutcome?: string;
  deltas?: number;
}

type HeaderField = "Repo" | "Worktree" | "Branch" | "Tier" | "Phase" | "Units" | "Verification" | "Deltas";

const FILENAME_SLUG = /^plan_(.+)_\d{8}\.md$/;
const HEADER_FIELD = /^(Repo|Worktree|Branch|Tier|Phase|Units|Verification|Deltas):\s*(.*)$/;
const GRILL_LINE = /^- Grill outcome:\s*(.*)$/;
const UNITS_VALUE = /^(\d+)\/(\d+)/;
const TABLE_ROW = /^\|\s*U\d+\s*\|([^|]*)\|/;
const DONE_GLYPH = "☑";

// Tolerant parser: missing sections, malformed lines, and unknown values never throw.
export function parsePlanFile(text: string, fileName: string): PlanSummary | null {
  const summary: PlanSummary = {};
  const seen = new Set<string>();
  let unitsFromLine = false;
  let tableRows = 0;
  let tableDone = 0;

  for (const line of text.split(/\r?\n/)) {
    const grillMatch = GRILL_LINE.exec(line);
    if (grillMatch) {
      if (!seen.has("Grill outcome")) {
        seen.add("Grill outcome");
        summary.grillOutcome = grillMatch[1].trim();
      }
      continue;
    }

    const rowMatch = TABLE_ROW.exec(line);
    if (rowMatch) {
      tableRows += 1;
      if (rowMatch[1].trim().startsWith(DONE_GLYPH)) tableDone += 1;
      continue;
    }

    if (!line.startsWith("- ")) continue;
    const segments = line
      .slice(2)
      .split(/(?=(?:Repo|Worktree|Branch|Tier|Phase|Units|Verification|Deltas):\s*)/)
      .filter((segment) => segment.trim().length > 0);
    for (const segment of segments) {
      const fieldMatch = HEADER_FIELD.exec(segment.trim());
      if (!fieldMatch) continue;
      const field = fieldMatch[1] as HeaderField;
      if (seen.has(field)) continue;
      seen.add(field);
      const value = fieldMatch[2].trim();

      if (field === "Units") {
        const unitsMatch = UNITS_VALUE.exec(value);
        if (unitsMatch) {
          summary.unitsDone = Number(unitsMatch[1]);
          summary.unitsTotal = Number(unitsMatch[2]);
          unitsFromLine = true;
        }
        continue;
      }

      switch (field) {
        case "Repo":
          summary.repo = value;
          break;
        case "Worktree":
          summary.worktree = value;
          break;
        case "Branch":
          summary.branch = value;
          break;
        case "Tier": {
          const tierValue = value.split(/\s+—\s+/)[0].trim();
          summary.tier = /^\d+$/.test(tierValue) ? Number(tierValue) : tierValue;
          break;
        }
        case "Phase":
          summary.phase = value;
          break;
        case "Verification":
          summary.verification = value;
          break;
        case "Deltas":
          if (/^\d+$/.test(value)) summary.deltas = Number(value);
          break;
      }
    }
  }

  if (!unitsFromLine && tableRows > 0) {
    summary.unitsDone = tableDone;
    summary.unitsTotal = tableRows;
  }

  if (!summary.worktree) {
    const fileMatch = FILENAME_SLUG.exec(fileName);
    if (fileMatch) summary.worktree = fileMatch[1];
  }

  return summary.worktree ? summary : null;
}
