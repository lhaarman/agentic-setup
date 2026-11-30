"""One-call verifier for a rendered state chart.

Usage:
    python chart_check.py <spec.json> <png> [--repo-root DIR]

Read-only; this script writes nothing. It verifies:
  (a) anchors - every `source` field ("path:line", states + transitions):
      the file exists and the line is in range; all distinct anchors are
      printed as "file:line: content" (sorted by file, then line);
  (b) layout - the spec's deterministic matplotlib layout (render_diagram
      .py): portrait orientation, and no overlap between visible Text
      bboxes (Annotations and empty text skipped).

Default repo root: two levels above the spec's directory (specs live at
<root>/docs/diagrammen/x.json).

Exit codes: 0 pass · 1 hard fail (missing file, out-of-range line,
overlaps > 0, landscape) · 2 usage/parse error.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_renderer():
    """Importeer render_diagram.py uit deze skill-dir (read-only hergebruik)."""
    mod_spec = importlib.util.spec_from_file_location(
        "render_diagram", HERE / "render_diagram.py")
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    return mod


def check_anchors(spec, repo_root):
    """(a) Verify en print alle distinct source-anchors."""
    issues = []
    printed = []
    sources = [s.get("source") for s in spec.get("states", [])]
    sources += [t.get("source") for t in spec.get("transitions", [])]
    distinct = {src for src in sources if src}
    good = []
    for src in sorted(distinct):
        path, sep, num = src.rpartition(":")
        if sep and path and num.isdigit():
            good.append((path, int(num), src))
        else:
            issues.append(f"bad source format: {src}")
    good.sort(key=lambda t: (t[0], t[1]))
    cache = {}
    for path, num, src in good:
        if path not in cache:
            p = repo_root / path
            if not p.is_file():
                issues.append(f"missing file: {path}")
                printed.append(f"{src}: <missing file>")
                continue
            cache[path] = p.read_text(encoding="utf-8").splitlines()
        lines = cache[path]
        if num < 1 or num > len(lines):
            issues.append(f"out of range: {src} (file has {len(lines)} lines)")
            printed.append(f"{src}: <out of range>")
        else:
            printed.append(f"{src}: {lines[num - 1].strip()}")
    return len(good), printed, issues


def check_layout(spec, renderer):
    """(b) Portrait + zero visible-text overlaps (deterministische herrender)."""
    issues = []
    result = renderer._matplotlib(spec)
    if result is None:
        raise RuntimeError("matplotlib/networkx not available in this python")
    fig, _pos = result
    w, h = fig.get_figwidth(), fig.get_figheight()
    portrait = h > w
    if not portrait:
        issues.append("landscape")
    import matplotlib.text as mtext
    ax = fig.axes[0]
    rend = fig.canvas.get_renderer()
    rects = []
    for t in ax.texts:
        if isinstance(t, mtext.Annotation):
            continue
        txt = t.get_text()
        if not txt.strip():
            continue
        bb = t.get_window_extent(rend)
        rects.append((bb.x0, bb.y0, bb.x1, bb.y1))
    n_overlap = 0
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            if min(a[2], b[2]) - max(a[0], b[0]) > 0 \
                    and min(a[3], b[3]) - max(a[1], b[1]) > 0:
                n_overlap += 1
    if n_overlap:
        issues.append(f"{n_overlap} visible-text overlap(s)")
    return w, h, portrait, n_overlap, issues


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="One-call verifier for a rendered state chart (read-only).")
    ap.add_argument("spec", help="chart spec JSON")
    ap.add_argument("png", help="rendered PNG (existence check)")
    ap.add_argument("--repo-root",
                    help="repo root for anchor paths (default: two levels "
                         "above the spec's directory)")
    args = ap.parse_args(argv)

    spec_path = Path(args.spec)
    if not spec_path.is_file():
        print(f"error: spec not found: {spec_path}", file=sys.stderr)
        return 2
    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"error: cannot parse spec: {e}", file=sys.stderr)
        return 2
    if not isinstance(spec, dict) or "states" not in spec:
        print("error: spec has no 'states' array", file=sys.stderr)
        return 2

    repo_root = Path(args.repo_root) if args.repo_root \
        else spec_path.resolve().parent.parent.parent

    issues = []
    if not Path(args.png).is_file():
        issues.append(f"missing png: {args.png}")

    n_anchors, printed, anchor_issues = check_anchors(spec, repo_root)
    issues += anchor_issues

    try:
        renderer = load_renderer()
    except ImportError as e:
        print(f"error: renderer unavailable: {e}", file=sys.stderr)
        return 2
    try:
        w, h, portrait, n_overlap, layout_issues = check_layout(spec, renderer)
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    issues += layout_issues

    print(f"anchors: {n_anchors} distinct")
    print("\n".join(printed) if printed else "<none>")
    print(f"fig: {w:.2f}x{h:.2f} in, {'portrait' if portrait else 'landscape'}")
    print(f"overlaps: {n_overlap}")
    if issues:
        print("FAIL: " + "; ".join(issues))
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
