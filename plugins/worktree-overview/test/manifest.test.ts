import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";

const PACKAGE_DIR = path.join(import.meta.dirname, "..");
const manifest = JSON.parse(readFileSync(path.join(PACKAGE_DIR, "package.json"), "utf8")) as {
  name: string;
  type: string;
  exports: Record<string, string>;
  dependencies: Record<string, string>;
  peerDependencies: Record<string, string>;
};

test("package manifest declares a module plugin package", () => {
  assert.equal(manifest.type, "module");
  assert.equal(manifest.name, "opencode-worktree-overview");
});

test("package manifest exports server and tui entry files that exist", () => {
  assert.equal(manifest.exports["."], "./src/index.ts");
  assert.equal(manifest.exports["./tui"], "./src/tui.tsx");
  assert.ok(existsSync(path.join(PACKAGE_DIR, manifest.exports["."])));
  assert.ok(existsSync(path.join(PACKAGE_DIR, manifest.exports["./tui"])));
});

test("package manifest declares plugin dependency and peer ranges", () => {
  assert.equal(manifest.dependencies["@opencode/plugin"], "latest");
  assert.equal(manifest.peerDependencies["@opentui/core"], ">=0.8.0");
  assert.equal(manifest.peerDependencies["@opentui/solid"], ">=0.8.0");
  assert.equal(manifest.peerDependencies["solid-js"], ">=1.9.0");
});
