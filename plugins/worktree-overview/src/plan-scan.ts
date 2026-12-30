import { execFile } from "node:child_process";
import { readdir } from "node:fs/promises";
import path from "node:path";
import { parsePlanFile } from "./plan-parse.ts";
import type { PlanSummary } from "./plan-parse.ts";

export interface WorktreeRoot {
  path: string;
  branch?: string;
}

export interface PlanEntry {
  summary: PlanSummary;
  fileName: string;
  mtimeMs: number;
}

export interface ScanCounts {
  active: number;
  done: number;
}

export interface ScanResult {
  plans: PlanEntry[];
  counts: ScanCounts;
}

export interface ScanOptions {
  roots: ReadonlyArray<WorktreeRoot>;
  read: (filePath: string) => string | Promise<string>;
  stat: (filePath: string) => { mtimeMs: number } | Promise<{ mtimeMs: number }>;
}

const PLAN_FILE_PATTERN = /^plan_.*\.md$/;

export async function resolveRoots(cwd: string): Promise<WorktreeRoot[]> {
  try {
    const porcelain = await runGit(cwd, ["worktree", "list", "--porcelain"]);
    return parseWorktreePorcelain(porcelain);
  } catch {
    return [];
  }
}

export async function findPlanFiles(root: string): Promise<string[]> {
  try {
    const names = await readdir(path.join(root, "plans"));
    return names.filter((name) => PLAN_FILE_PATTERN.test(name)).sort();
  } catch {
    return [];
  }
}

export async function scanPlans({ roots, read, stat }: ScanOptions): Promise<ScanResult> {
  const entriesByName = new Map<string, PlanEntry>();

  for (const root of roots) {
    for (const fileName of await findPlanFiles(root.path)) {
      const entry = await readPlanEntry(path.join(root.path, "plans", fileName), fileName, read, stat);
      if (!entry) continue;
      const existing = entriesByName.get(fileName);
      if (existing && existing.mtimeMs >= entry.mtimeMs) continue;
      entriesByName.set(fileName, entry);
    }
  }

  const plans = [...entriesByName.values()].sort((a, b) => {
    const slugA = a.summary.worktree ?? "";
    const slugB = b.summary.worktree ?? "";
    return slugA < slugB ? -1 : slugA > slugB ? 1 : 0;
  });

  const counts: ScanCounts = { active: 0, done: 0 };
  for (const plan of plans) {
    if (plan.summary.phase === "done") counts.done += 1;
    else counts.active += 1;
  }

  return { plans, counts };
}

function runGit(cwd: string, args: string[]): Promise<string> {
  return new Promise((resolve, reject) => {
    execFile("git", args, { cwd }, (error, stdout) => {
      if (error) reject(error);
      else resolve(stdout);
    });
  });
}

function parseWorktreePorcelain(porcelain: string): WorktreeRoot[] {
  const roots: WorktreeRoot[] = [];
  for (const block of porcelain.trim().split(/\r?\n\r?\n/)) {
    const lines = block.split(/\r?\n/);
    const worktreeLine = lines.find((line) => line.startsWith("worktree "));
    if (!worktreeLine) continue;
    const root: WorktreeRoot = { path: worktreeLine.slice("worktree ".length) };
    const branchLine = lines.find((line) => line.startsWith("branch "));
    if (branchLine) {
      root.branch = branchLine.slice("branch ".length).replace(/^refs\/heads\//, "");
    }
    roots.push(root);
  }
  return roots;
}

async function readPlanEntry(
  filePath: string,
  fileName: string,
  read: ScanOptions["read"],
  stat: ScanOptions["stat"],
): Promise<PlanEntry | null> {
  try {
    const [text, stats] = await Promise.all([read(filePath), stat(filePath)]);
    const summary = parsePlanFile(text, fileName);
    if (!summary) return null;
    return { summary, fileName, mtimeMs: stats.mtimeMs };
  } catch {
    return null;
  }
}
