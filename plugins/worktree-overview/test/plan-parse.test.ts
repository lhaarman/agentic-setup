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
