import { readFile, stat } from "node:fs/promises";
import { For, Show, createMemo, createRoot, createSignal } from "solid-js";
import { Plugin, usePlugin } from "@opencode/plugin/tui";
import { resolveRoots, scanPlans } from "./plan-scan.ts";
import type { PlanSummary } from "./plan-parse.ts";
import type { PlanEntry, ScanResult } from "./plan-scan.ts";

type Theme = ReturnType<typeof usePlugin>["theme"];
type ThemeColour = Theme["text"]["base"];
type HueScale = Theme["categorical"][number];

const SCAN_INTERVAL_MS = 10_000;
const PANEL_NAME = "worktree-overview.panel";
const EMPTY_SCAN: ScanResult = { plans: [], counts: { active: 0, done: 0 } };
const STEP_CANDIDATES = [200, 300, 400, 500, 600, 700, 800] as const;
const LUMINANCE_FLOOR = 0.25;
const LEGEND_SPACING_LINES = 1.5;
const COLUMN_GAP = "  ";
const PHASE_LABELS: Record<string, string> = {
  planning: "Plan",
  building: "Build",
  reviewing: "Review",
  verifying: "Verify",
  done: "Done",
};
const PHASE_LEGEND = [
  { label: "Plan", meaning: " — draft the plan" },
  { label: "Build", meaning: " — code + test" },
  { label: "Review", meaning: " — code review" },
  { label: "Verify", meaning: " — match intent" },
  { label: "Done", meaning: " — ready to merge" },
] as const;
const COLUMN_WIDTH = {
  worktree: 24,
  branch: 24,
  phase: 12,
  units: 7,
  verification: 12,
  grillOutcome: 40,
} as const;
const HEADER_ROW = [
  truncate("Worktree", COLUMN_WIDTH.worktree),
  truncate("Branch", COLUMN_WIDTH.branch),
  truncate("Phase", COLUMN_WIDTH.phase),
  truncate("Units", COLUMN_WIDTH.units),
  truncate("Verification", COLUMN_WIDTH.verification),
  truncate("Grill outcome", COLUMN_WIDTH.grillOutcome),
].join(COLUMN_GAP);

const textEncoder = new TextEncoder();

function fnv1a(value: string): number {
  let hash = 0x811c9dc5;
  for (const byte of textEncoder.encode(value)) {
    hash = Math.imul(hash ^ byte, 0x01000193) >>> 0;
  }
  return hash;
}

function luminance(colour: { readonly r: number; readonly g: number; readonly b: number }): number {
  return 0.2126 * colour.r + 0.7152 * colour.g + 0.0722 * colour.b;
}

function chroma(colour: { readonly r: number; readonly g: number; readonly b: number }): number {
  return Math.max(colour.r, colour.g, colour.b) - Math.min(colour.r, colour.g, colour.b);
}

function selectContrastStep(scale: HueScale, bgLum: number): number {
  let eligibleStep: number | undefined;
  let eligibleChroma = -1;
  let eligibleDistance = -1;
  for (const step of STEP_CANDIDATES) {
    const colour = scale[step];
    const distance = Math.abs(luminance(colour) - bgLum);
    if (distance < LUMINANCE_FLOOR) continue;
    const saturation = chroma(colour);
    if (saturation > eligibleChroma || (saturation === eligibleChroma && distance > eligibleDistance)) {
      eligibleStep = step;
      eligibleChroma = saturation;
      eligibleDistance = distance;
    }
  }
  if (eligibleStep !== undefined) return eligibleStep;

  let bestStep: number = STEP_CANDIDATES[0];
  let bestDistance = -1;
  let bestChroma = -1;
  for (const step of STEP_CANDIDATES) {
    const colour = scale[step];
    const distance = Math.abs(luminance(colour) - bgLum);
    const saturation = chroma(colour);
    if (distance > bestDistance || (distance === bestDistance && saturation > bestChroma)) {
      bestStep = step;
      bestDistance = distance;
      bestChroma = saturation;
    }
  }
  return bestStep;
}

function claimWorktreeSlots(plans: ReadonlyArray<PlanEntry>, size: number): ReadonlyArray<number | undefined> {
  if (size === 0) return plans.map(() => undefined);
  const claimed = new Set<number>();
  return plans.map((plan) => {
    const slug = plan.summary.worktree;
    if (slug === undefined) return undefined;
    const start = fnv1a(slug) % size;
    let slot = start;
    for (let offset = 0; offset < size; offset += 1) {
      const candidate = (start + offset) % size;
      if (!claimed.has(candidate)) {
        slot = candidate;
        break;
      }
    }
    claimed.add(slot);
    return slot;
  });
}

function assignWorktreeColours(
  plans: ReadonlyArray<PlanEntry>,
  colours: ReadonlyArray<ThemeColour>,
): ReadonlyArray<ThemeColour | undefined> {
  return claimWorktreeSlots(plans, colours.length).map((slot) =>
    slot === undefined ? undefined : colours[slot],
  );
}

function truncate(value: string, width: number): string {
  if (value.length <= width) return value.padEnd(width);
  return `${value.slice(0, width - 1)}…`;
}

function cell(value: string | undefined, width: number): string {
  return truncate(value ?? "—", width);
}

function formatUnits(summary: PlanSummary): string {
  if (summary.unitsDone === undefined || summary.unitsTotal === undefined) return "—";
  return `${summary.unitsDone}/${summary.unitsTotal}`;
}

function formatDeltaSuffix(summary: PlanSummary): string {
  return summary.deltas !== undefined && summary.deltas > 0 ? ` (+${summary.deltas})` : "";
}

function formatPhase(phase: string | undefined): string {
  if (phase === undefined) return "—";
  return PHASE_LABELS[phase] ?? phase;
}

function formatPlanTail(summary: PlanSummary): string {
  return [
    cell(summary.branch, COLUMN_WIDTH.branch),
    cell(summary.phase, COLUMN_WIDTH.phase),
    cell(formatUnits(summary), COLUMN_WIDTH.units),
    cell(summary.verification, COLUMN_WIDTH.verification),
    cell(summary.grillOutcome, COLUMN_WIDTH.grillOutcome),
  ].join(COLUMN_GAP) + formatDeltaSuffix(summary);
}

function PlanPanel(props: {
  result: () => ScanResult;
  colours: () => ReadonlyArray<ThemeColour | undefined>;
}) {
  const context = usePlugin();
  return (
    <box flexDirection="column">
      <Show
        when={props.result().plans.length > 0}
        fallback={
          <text fg={context.theme.text.muted}>
            No plan files found in {context.location?.directory ?? "—"} worktree plans/ archives
          </text>
        }
      >
        <text fg={context.theme.text.muted}>{HEADER_ROW}</text>
        <For each={props.result().plans}>
          {(plan, index) => (
            <box flexDirection="row"><text fg={plan.summary.worktree === undefined ? context.theme.text.base : props.colours()[index()]}>{cell(plan.summary.worktree, COLUMN_WIDTH.worktree)}</text><text fg={context.theme.text.base}>{COLUMN_GAP + formatPlanTail(plan.summary)}</text></box>
          )}
        </For>
      </Show>
    </box>
  );
}

export default Plugin.define({
  id: "worktree-overview.tui",
  setup(context) {
    const directory = (context.location ?? context.data.location.default()).directory;
    const palette =
      (context.theme.categorical?.length ?? 0) > 0
        ? context.theme.categorical
        : [context.theme.hue.accent, context.theme.hue.interactive, context.theme.hue.neutral];
    const bgLum = luminance(context.theme.background.base);
    const paletteSteps = palette.map((scale) => selectContrastStep(scale, bgLum));
    const paletteColours = palette.map((scale, index) => scale[paletteSteps[index]]);

    // A8: slot render bodies run untracked at v2.0.27; reactive reads must sit inside tracked JSX.
    let disposeScanRoot: () => void = () => {};
    const { scan, scanColours, setScan } = createRoot((dispose) => {
      disposeScanRoot = dispose;
      const [scanSignal, setScanSignal] = createSignal<ScanResult>(EMPTY_SCAN);
      const colours = createMemo(() => assignWorktreeColours(scanSignal().plans, paletteColours));
      return { scan: scanSignal, scanColours: colours, setScan: setScanSignal };
    });

    const refresh = async () => {
      const roots = await resolveRoots(directory);
      const result = await scanPlans({
        roots,
        read: (filePath) => readFile(filePath, "utf8"),
        stat: (filePath) => stat(filePath),
      });
      setScan(result);
    };

    context.ui.slot({
      append: "sidebar.content",
      render: () => (
        <box flexDirection="column">
          <text fg={context.theme.text.muted}>Worktrees</text>
          <Show
            when={scan().plans.length > 0}
            fallback={<text fg={context.theme.text.muted}>- No plan files yet (plans/plan_*.md)</text>}
          >
            <For each={scan().plans}>
              {(plan, index) => (
                <box flexDirection="row"><text fg={plan.summary.worktree === undefined ? context.theme.text.base : scanColours()[index()]}>{`- ${plan.summary.worktree ?? "—"}`}</text><text fg={context.theme.text.base}>{` - ${formatPhase(plan.summary.phase)} - ${formatUnits(plan.summary)}${formatDeltaSuffix(plan.summary)}`}</text></box>
              )}
            </For>
          </Show>
          <box flexDirection="column" marginTop={LEGEND_SPACING_LINES}>
            <For each={PHASE_LEGEND}>
              {(entry) => (
                <box flexDirection="row"><text fg={context.theme.text.base}>{entry.label}</text><text fg={context.theme.text.muted}>{entry.meaning}</text></box>
              )}
            </For>
          </box>
        </box>
      ),
    });

    context.ui.slot({
      append: "session.panel",
      render: (panel) => (
        <Show when={panel.name === PANEL_NAME}>
          <PlanPanel result={scan} colours={scanColours} />
        </Show>
      ),
    });

    context.ui.slot({
      append: "app",
      render: () => {
        context.keymap.layer(() => ({
          mode: "global",
          commands: [
            {
              id: "worktree-overview.open",
              title: "Worktree plans",
              group: "Plans",
              bind: "ctrl+g",
              palette: true,
              slash: { name: "plans" },
              run: async () => {
                await refresh();
                const opened = await context.ui.panel.open(PANEL_NAME);
                if (!opened) context.ui.toast.show({ message: "Open a session first" });
              },
            },
          ],
          bindings: ["worktree-overview.open"],
        }));
        return null;
      },
    });

    void refresh();
    const timer = setInterval(() => {
      void refresh();
    }, SCAN_INTERVAL_MS);

    return () => {
      clearInterval(timer);
      disposeScanRoot();
    };
  },
});
