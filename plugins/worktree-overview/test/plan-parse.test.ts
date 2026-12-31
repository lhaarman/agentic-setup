import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";
import { parsePlanFile } from "../src/plan-parse.ts";

const FIXTURE_DIR = path.join(import.meta.dirname, "fixtures");

function readFixture(fileName: string): string {
  return readFileSync(path.join(FIXTURE_DIR, fileName), "utf8");
}

test("parses a complete plan header and units table", () => {
  const summary = parsePlanFile(readFixture("plan_alpha_20261230.md"), "plan_alpha_20261230.md");
  assert.ok(summary);
  assert.equal(summary.repo, "/home/me/repo");
  assert.equal(summary.worktree, "alpha");
  assert.equal(summary.branch, "feature/alpha");
  assert.equal(summary.tier, 2);
  assert.equal(summary.phase, "building");
  assert.equal(summary.unitsDone, 2);
  assert.equal(summary.unitsTotal, 4);
  assert.equal(summary.verification, "pending");
  assert.equal(summary.grillOutcome, "pending");
  assert.equal(summary.deltas, 2);
});

test("tolerates a header-only plan file", () => {
  const summary = parsePlanFile(readFixture("plan_beta_20261230.md"), "plan_beta_20261230.md");
  assert.ok(summary);
  assert.equal(summary.repo, "/home/me/repo");
  assert.equal(summary.worktree, "beta");
  assert.equal(summary.branch, "feature/beta");
  assert.equal(summary.tier, undefined);
  assert.equal(summary.phase, undefined);
  assert.equal(summary.unitsDone, undefined);
  assert.equal(summary.unitsTotal, undefined);
  assert.equal(summary.verification, undefined);
  assert.equal(summary.grillOutcome, undefined);
  assert.equal(summary.deltas, undefined);
});

test("passes through raw values and falls back to filename slug and table counts", () => {
  const summary = parsePlanFile(readFixture("plan_gamma_20261230.md"), "plan_gamma_20261230.md");
  assert.ok(summary);
  assert.equal(summary.worktree, "gamma");
  assert.equal(summary.branch, "feature/gamma");
  assert.equal(summary.tier, 3);
  assert.equal(summary.phase, "bilding");
  assert.equal(summary.unitsDone, 0);
  assert.equal(summary.unitsTotal, 3);
  assert.equal(summary.verification, "pending");
  assert.equal(summary.grillOutcome, undefined);
});

test("derives unit counts from the table when the Units line is absent", () => {
  const text = [
    "# Plan — zeta",
    "",
    "- Repo: /home/me/repo   Worktree: zeta   Branch: feature/zeta",
    "",
    "| Unit | Status |",
    "|---|---|",
    "| U1 | ☑ | first |",
    "| U2 | ☐ | second |",
  ].join("\n");
  const summary = parsePlanFile(text, "inline.md");
  assert.ok(summary);
  assert.equal(summary.worktree, "zeta");
  assert.equal(summary.phase, undefined);
  assert.equal(summary.unitsDone, 1);
  assert.equal(summary.unitsTotal, 2);
});

test("ignores a malformed Deltas line", () => {
  const text = [
    "- Repo: /home/me/repo   Worktree: zeta   Branch: feature/zeta",
    "- Deltas: many",
  ].join("\n");
  const summary = parsePlanFile(text, "inline.md");
  assert.ok(summary);
  assert.equal(summary.deltas, undefined);
});

test("returns null when neither header nor filename yields a worktree slug", () => {
  assert.equal(parsePlanFile("", "unrelated.md"), null);
});

test("parses a field that follows Phase on the same line", () => {
  const text = [
    "- Repo: /home/me/repo   Worktree: delta   Branch: feature/delta",
    "- Tier: 2 — two fields   Phase: building   Verification: pending",
  ].join("\n");
  const summary = parsePlanFile(text, "inline.md");
  assert.ok(summary);
  assert.equal(summary.tier, 2);
  assert.equal(summary.phase, "building");
  assert.equal(summary.verification, "pending");
});

test("handles one-space and five-space separators between header fields", () => {
  const oneSpace = parsePlanFile(
    "- Repo: /home/me/repo Worktree: one Branch: feature/one",
    "inline.md",
  );
  assert.ok(oneSpace);
  assert.equal(oneSpace.worktree, "one");
  assert.equal(oneSpace.branch, "feature/one");

  const fiveSpaces = parsePlanFile(
    [
      "- Repo: /home/me/repo   Worktree: five   Branch: feature/five",
      "- Units: 0/2 done     Verification: pending",
    ].join("\n"),
    "inline.md",
  );
  assert.ok(fiveSpaces);
  assert.equal(fiveSpaces.unitsDone, 0);
  assert.equal(fiveSpaces.unitsTotal, 2);
  assert.equal(fiveSpaces.verification, "pending");
});

test("keeps a double space inside a Tier rationale when no known key follows", () => {
  const text = [
    "- Repo: /home/me/repo   Worktree: delta   Branch: feature/delta",
    "- Tier: 2 — rationale  with  double spaces   Phase: planning",
  ].join("\n");
  const summary = parsePlanFile(text, "inline.md");
  assert.ok(summary);
  assert.equal(summary.tier, 2);
  assert.equal(summary.phase, "planning");

  const rawTier = parsePlanFile(
    [
      "- Repo: /home/me/repo   Worktree: delta   Branch: feature/delta",
      "- Tier: custom  tier   Phase: planning",
    ].join("\n"),
    "inline.md",
  );
  assert.ok(rawTier);
  assert.equal(rawTier.tier, "custom  tier");
});

test("does not split on a colon-terminated token that is not a header key", () => {
  const text = [
    "- Repo: /home/me/repo   Worktree: echo   Branch: feature/echo",
    "- Tier: 2 — scope: minimal   Phase: planning",
  ].join("\n");
  const summary = parsePlanFile(text, "inline.md");
  assert.ok(summary);
  assert.equal(summary.worktree, "echo");
  assert.equal(summary.branch, "feature/echo");
  assert.equal(summary.tier, 2);
  assert.equal(summary.phase, "planning");
});

test("parses the canonical template header fixture", () => {
  const summary = parsePlanFile(readFixture("template-header.md"), "template-header.md");
  assert.ok(summary);
  assert.equal(summary.worktree, "sample");
  assert.equal(summary.phase, "planning");
  assert.equal(summary.unitsDone, 0);
  assert.equal(summary.unitsTotal, 4);
  assert.equal(summary.deltas, 0);
  assert.equal(summary.verification, "pending");
  assert.equal(summary.grillOutcome, "pending");
});
