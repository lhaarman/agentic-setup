import assert from "node:assert/strict";
import { mkdir, mkdtemp, readFile, rm, stat as fsStat, writeFile } from "node:fs/promises";
import path from "node:path";
import test from "node:test";
import { resolveRoots, scanPlans } from "../src/plan-scan.ts";

const TEMP_BASE = "/tmp/opencode";
const PLUGIN_WORKTREE = "/home/luukh/projects/agentic-setup-plugin-overview";

async function makeTempDir(t: test.TestContext): Promise<string> {
  await mkdir(TEMP_BASE, { recursive: true });
  const tempDir = await mkdtemp(path.join(TEMP_BASE, "plan-scan-"));
  t.after(() => rm(tempDir, { recursive: true, force: true }));
  return tempDir;
}

async function writePlan(root: string, fileName: string, lines: string[]): Promise<void> {
  const plansDir = path.join(root, "plans");
  await mkdir(plansDir, { recursive: true });
  await writeFile(path.join(plansDir, fileName), lines.join("\n"), "utf8");
}

const readFileText = (filePath: string) => readFile(filePath, "utf8");

test("dedupes the same plan basename across roots keeping the newest mtime", async (t) => {
  const tempDir = await makeTempDir(t);
  const rootOld = path.join(tempDir, "old");
  const rootNew = path.join(tempDir, "new");
  await writePlan(rootOld, "plan_alpha_20261230.md", [
    "- Repo: /home/me/repo   Worktree: alpha   Branch: feature/old",
    "- Tier: 2 — alpha fixture   Phase: planning",
  ]);
  await writePlan(rootNew, "plan_alpha_20261230.md", [
    "- Repo: /home/me/repo   Worktree: alpha   Branch: feature/new",
    "- Tier: 2 — alpha fixture   Phase: building",
  ]);

  const result = await scanPlans({
    roots: [{ path: rootOld }, { path: rootNew }],
    read: readFileText,
    stat: (filePath) => ({ mtimeMs: filePath.startsWith(rootNew + path.sep) ? 2000 : 1000 }),
  });

  assert.equal(result.plans.length, 1);
  assert.equal(result.plans[0].fileName, "plan_alpha_20261230.md");
  assert.equal(result.plans[0].mtimeMs, 2000);
  assert.equal(result.plans[0].summary.branch, "feature/new");
});

test("ignores non-plan files and roots without a plans directory", async (t) => {
  const tempDir = await makeTempDir(t);
  const rootNotes = path.join(tempDir, "notes");
  const rootBare = path.join(tempDir, "bare");
  await writePlan(rootNotes, "notes.md", ["# not a plan"]);
  await mkdir(rootBare, { recursive: true });

  const result = await scanPlans({
    roots: [{ path: rootNotes }, { path: rootBare }],
    read: readFileText,
    stat: fsStat,
  });

  assert.deepEqual(result, { plans: [], counts: { active: 0, done: 0 } });
});

test("sorts plans by worktree slug and counts active and done phases", async (t) => {
  const tempDir = await makeTempDir(t);
  const root = path.join(tempDir, "root");
  await writePlan(root, "plan_aaa_20261230.md", [
    "- Repo: /home/me/repo   Worktree: beta   Branch: feature/beta",
    "- Tier: 2 — beta fixture   Phase: done",
  ]);
  await writePlan(root, "plan_alpha_20261230.md", [
    "- Repo: /home/me/repo   Worktree: alpha   Branch: feature/alpha",
    "- Tier: 2 — alpha fixture   Phase: building",
  ]);

  const result = await scanPlans({
    roots: [{ path: root }],
    read: readFileText,
    stat: fsStat,
  });

  assert.deepEqual(
    result.plans.map((entry) => entry.summary.worktree),
    ["alpha", "beta"],
  );
  assert.deepEqual(result.counts, { active: 1, done: 1 });
});

test("resolveRoots lists the plugin worktree with its branch", async () => {
  const roots = await resolveRoots(PLUGIN_WORKTREE);
  const entry = roots.find((root) => root.path === PLUGIN_WORKTREE);
  assert.ok(entry);
  assert.equal(entry.branch, "plugin-overview");
});

test("resolveRoots returns an empty list outside a git repository", async (t) => {
  const tempDir = await makeTempDir(t);
  assert.deepEqual(await resolveRoots(tempDir), []);
});
