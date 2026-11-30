"""Render a process-diagram JSON spec to PNG. Offline. Windows-friendly.

Priority: Graphviz (clusters, forks) -> matplotlib/networkx fallback.
Routes to matplotlib when phase bands are present (Graphviz cannot draw them).
Synthesizes layout-only anchors for dataflow specs with no [*] start/end.

Fixed 8.0-in canvas — bbox_inches="tight" at save time crops narrow content,
so fixed width yields slim PNGs for slim charts without sacrificing rail
clearance for wide boxes (the failure mode of an adaptive fig_w).
"""
import json
import shutil
import sys
from pathlib import Path

# (fc, ec) per optional state kind; unknown/absent kind falls back to "function".
KIND_STYLES = {"function": ("#eef4ff", "#3b6fd4"), "config": ("#fff3cd", "#b8860b"), "data": ("#e2efda", "#548235"), "failed": ("#f8d7da", "#c0392b")}


def _kind_colors(kind):
    return KIND_STYLES.get(kind, KIND_STYLES["function"])


def _resolve(node_id, states_by_id):
    parts = [node_id]
    parent = states_by_id.get(node_id, {}).get("parent")
    seen = {node_id}
    while parent and parent not in seen:
        parts.insert(0, parent)
        seen.add(parent)
        parent = states_by_id.get(parent, {}).get("parent")
    return "_".join(parts)


def _label_for(s):
    parts = [s.get("label", s["id"])]
    if s.get("entry"):
        parts.append(f"entry / {s['entry']}")
    return "\n".join(parts)


def _graphviz(spec, out):
    try:
        from graphviz import Digraph
    except ImportError:
        return False
    if not shutil.which("dot"):
        return False

    if spec.get("regions"):
        print("error: parallel regions require mmdc; offline fallback refuses",
              file=sys.stderr)
        return False

    if any(s.get("phase") for s in spec.get("states", [])):
        print("note: phase bands require matplotlib; using fallback",
              file=sys.stderr)
        return False

    g = Digraph("chart", format="png")
    default_fc, default_ec = KIND_STYLES["function"]
    g.attr(rankdir="TB", nodesep="0.5", ranksep="0.7", fontname="Segoe UI")
    g.attr("node", shape="box", style="rounded,filled",
           fillcolor=default_fc, color=default_ec,
           fontname="Segoe UI", fontsize="11", margin="0.2,0.1")
    g.attr("edge", fontname="Segoe UI", fontsize="10", color="#444444")

    states = [s for s in spec.get("states", []) if s["id"] != "[*]"]
    by_id = {s["id"]: s for s in states}
    children = {}
    for s in states:
        children.setdefault(s.get("parent"), []).append(s)

    def draw(nodes, graph, prefix=""):
        for s in nodes:
            fc, ec = _kind_colors(s.get("kind"))
            graph.node(prefix + s["id"], label=_label_for(s),
                       style="rounded,filled", fillcolor=fc, color=ec)
        for s in nodes:
            subs = children.get(s["id"], [])
            if subs:
                with graph.subgraph(name=f"cluster_{prefix}{s['id']}") as c:
                    c.attr(label=s.get("label", s["id"]),
                           fontname="Segoe UI", fontsize="11",
                           style="rounded,dashed", color="#7a9bd9")
                    draw(subs, c, prefix=f"{s['id']}_")

    draw(children.get(None, []), g)

    for i, t in enumerate(spec.get("transitions", [])):
        src, dst = t["from"], t["to"]
        lbl = t.get("label", "") or ""
        if t.get("guard"):
            lbl = (lbl + f" [{t['guard']}]") if lbl else f"[{t['guard']}]"
        if src == "[*]":
            nid = f"__start_{i}"
            g.node(nid, label="", shape="circle", width="0.18",
                   style="filled", fillcolor="black", color="black")
            g.edge(nid, _resolve(dst, by_id), label=lbl)
        elif dst == "[*]":
            nid = f"__end_{i}"
            g.node(nid, label="", shape="doublecircle", width="0.18",
                   style="filled", fillcolor="black", color="black")
            g.edge(_resolve(src, by_id), nid, label=lbl)
        elif t.get("type") in ("fork", "join"):
            nid = f"__{t['type']}_{i}"
            g.node(nid, label="", shape="box", width="0.25", height="0.06",
                   style="filled", fillcolor="black", color="black")
            g.edge(_resolve(src, by_id), nid)
            g.edge(nid, _resolve(dst, by_id))
        else:
            g.edge(_resolve(src, by_id), _resolve(dst, by_id), label=lbl)

    stem = str(Path(out).with_suffix(""))
    g.render(outfile=stem, cleanup=True)
    produced = Path(stem + ".png")
    if produced.resolve() != Path(out).resolve():
        produced.replace(out)
    return True


def _matplotlib(spec):
    """Deterministic spine-and-rails portrait layout (data units).

    Spine (longest source -> sink path) runs vertically at x=0; external
    inputs sit on the left rail, terminal sinks on the right, sibling forks
    flank the spine. Dataflow specs with no [*] get synthesized layout-only
    anchors so the pipeline still gets a proper vertical spine — no phantom
    dots are drawn. No seeds, no stochastic layout.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Patch
        import networkx  # noqa: F401  (dependency gate for the CLI message)
    except ImportError:
        return None

    if any(s.get("parent") for s in spec.get("states", [])):
        print("warning: composites flattened — install graphviz for clusters",
              file=sys.stderr)

    states = [s for s in spec.get("states", []) if s["id"] != "[*]"]
    order = {s["id"]: i for i, s in enumerate(states)}
    by_id = {s["id"]: s for s in states}

    S, E = "__start__", "__end__"
    edges = []           # (src, dst, label), [*] resolved to S/E
    inb, outb = {}, {}   # state<->state neighbors
    for s in states:
        inb[s["id"]], outb[s["id"]] = [], []
    for t in spec.get("transitions", []):
        src, dst = t["from"], t["to"]
        lbl = t.get("label", "") or ""
        if t.get("guard"):
            lbl = (lbl + f" [{t['guard']}]") if lbl else f"[{t['guard']}]"
        if src == "[*]":
            edges.append((S, dst, lbl))
        elif dst == "[*]":
            edges.append((src, E, lbl))
        else:
            edges.append((src, dst, lbl))
            inb[dst].append(src)
            outb[src].append(dst)

    has_start = any(src == S for src, _, _ in edges)
    has_end = any(dst == E for _, dst, _ in edges)

    # layout_edges = edges + synthesized S/E anchors for dataflow.
    # These anchors are NOT drawn — they only feed the spine DFS.
    layout_edges = list(edges)
    if not has_start:
        for s in states:
            if not inb[s["id"]]:
                layout_edges.append((S, s["id"], ""))
    if not has_end:
        for s in states:
            if not outb[s["id"]]:
                layout_edges.append((s["id"], E, ""))

    # --- spine: longest simple path S->E by node count ---
    # ties broken deterministically: earlier in the spec's states array wins
    adj = {n: [] for n in [S, E] + [s["id"] for s in states]}
    for src, dst, _ in layout_edges:
        adj[src].append(dst)

    def path_key(p):
        return (-len(p), [order.get(n, 0) for n in p])

    best = []

    def dfs(node, path, onpath):
        nonlocal best
        for nxt in adj[node]:
            if nxt in onpath:
                continue
            if nxt == E:
                if not best or path_key(path + [nxt]) < path_key(best):
                    best = path + [nxt]
            else:
                dfs(nxt, path + [nxt], onpath | {nxt})

    dfs(S, [S], {S})
    spine = best if best and best[-1] == E else [S, E]
    spine_row = {n: i for i, n in enumerate(spine)}
    n_spine = len(spine) - 2

    pos = {n: (0.0, float(spine_row[n])) for n in spine}

    # sibling forks: single in-neighbor on the spine, only out-neighbor the
    # end (explicit or synthesized sink) -> flank the spine one row below
    # the shared parent, spec order left-to-right. Pair spacing matches the
    # approved baseline; tighter for wider fan-outs to stay inside the canvas.
    fork_pos = {}
    to_end = {src for src, dst, _ in edges if dst == E}
    to_end |= {s["id"] for s in states if not outb[s["id"]]}
    groups = {}
    for s in states:
        nid = s["id"]
        if len(inb[nid]) == 1 and not outb[nid] and nid in to_end \
                and inb[nid][0] in spine_row:
            groups.setdefault(inb[nid][0], []).append(nid)
    for parent, members in groups.items():
        if len(members) >= 2:
            k = len(members)
            spacing = min(2.4, 4.5 / max(1, k - 1))
            for i, nid in enumerate(members):
                fork_pos[nid] = ((i - (k - 1) / 2) * spacing,
                                 float(spine_row[parent] + 1))
    pos.update(fork_pos)

    # rails: external inputs left, terminal sinks / side nodes right
    # (2.4 from the approved baseline; wide entry boxes need this clearance)
    RAIL_X = 2.4
    occ = {"L": set(), "R": set()}

    def median(xs):
        xs = sorted(xs)
        return xs[(len(xs) - 1) // 2]

    def nearest_free(r, used):
        d = 0
        while True:
            for c in ((r,) if d == 0 else (r - d, r + d)):
                if c not in used:
                    return c
            d += 1

    for s in states:
        nid = s["id"]
        if nid in pos:
            continue
        ins, outs = inb[nid], outb[nid]
        if not ins and len(outs) == 1:
            rail, rows = "L", [pos[o][1] for o in outs if o in pos]
        elif not outs:
            rail, rows = "R", [pos[i][1] for i in ins if i in pos]
        else:
            rail, rows = "R", [pos[i][1] for i in ins + outs if i in pos]
        row = nearest_free(median(rows) if rows else 1, occ[rail])
        occ[rail].add(row)
        pos[nid] = (-RAIL_X if rail == "L" else RAIL_X, float(row))

    if has_end:
        e_in = [pos[src][1] for src, dst, _ in edges if dst == E and src in pos]
        pos[E] = (0.0, max(e_in) + 1.0 if e_in else float(n_spine + 1))

    # phase bands: group spine rows by phase, first-occurrence order
    bands = {}
    for n in spine:
        if n in (S, E):
            continue
        ph = by_id[n].get("phase")
        if ph is None:
            continue
        lo, hi = bands.get(ph, (spine_row[n], spine_row[n]))
        bands[ph] = (min(lo, spine_row[n]), max(hi, spine_row[n]))

    # Fixed baseline dimensions. The approved 8.0-in canvas + 2.4 rails is
    # the configuration that clears 5-in-wide entry boxes; adaptive fig_w
    # shrinks physical scale and pushes boxes into the rail gap. bbox_inches
    # ="tight" at save time crops narrow content, so fixed 8.0 still yields
    # slim PNGs for slim charts.
    BASE_FIG_W = 8.0
    BASE_XLIM = 2.9

    maxrow = max(r for _, r in pos.values())
    rows_total = int(maxrow) + 1
    fig = plt.figure(figsize=(BASE_FIG_W, 0.95 * rows_total + 1.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-BASE_XLIM, BASE_XLIM)
    ax.set_ylim(maxrow + 0.6, -0.6)  # inverted: row 0 on top
    ax.set_facecolor("white")
    ax.axis("off")
    for ph, (lo, hi) in bands.items():
        ax.axhspan(lo - 0.5, hi + 0.5, color="#f2f5f9", zorder=0)
        ax.plot((-BASE_XLIM, BASE_XLIM), (hi + 0.5, hi + 0.5),
                color="#c9d4e3", lw=0.8, zorder=1)
        # Phase label above the first box row in the band, inside the band
        # background, clip_on=False so long names never truncate at the axis.
        ax.text(-BASE_XLIM + 0.2, lo - 0.25, ph, fontsize=8,
                color="#5b6b7f", ha="left", va="bottom", zorder=2,
                clip_on=False)

    # nodes (one text each) and hubs (filled dots, only if declared or
    # reached through a real edge — synthesized anchors are invisible)
    node_txt = {}
    for s in states:
        nid = s["id"]
        x, r = pos[nid]
        fc, ec = _kind_colors(s.get("kind"))
        node_txt[nid] = ax.text(
            x, r, _label_for(s), ha="center", va="center",
            fontsize=9, zorder=3,
            bbox=dict(boxstyle="round,pad=0.45", fc=fc,
                      ec=ec, lw=1.2))
    if has_start:
        x, r = pos[S]
        ax.plot(x, r, marker="o", ms=7, color="black", ls="none", zorder=3)
    if has_end:
        x, r = pos[E]
        ax.plot(x, r, marker="o", ms=7, color="black", ls="none", zorder=3)

    # edges: orthogonal elbows + arrowhead; labels on the longest segment,
    # shifted off the line only when they would cover a node box
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    pxu_x = abs(ax.transData.transform((1, 0))[0]
                - ax.transData.transform((0, 0))[0])
    pxu_y = abs(ax.transData.transform((0, 1))[1]
                - ax.transData.transform((0, 0))[1])

    def rect_disp(x0, y0, x1, y1):
        (dx0, dy0), (dx1, dy1) = inv.transform([(x0, y0), (x1, y1)])
        return (min(dx0, dx1), max(dx0, dx1), min(dy0, dy1), max(dy0, dy1))

    def node_rect(nid):
        if nid in (S, E):
            x, r = pos[nid]
            px, py = ax.transData.transform((x, r))
            d = 3.5 * fig.dpi / 72.0
            return rect_disp(px - d, py - d, px + d, py + d)
        bb = node_txt[nid].get_window_extent(renderer)
        return rect_disp(bb.x0, bb.y0, bb.x1, bb.y1)

    def overlap(a, b):
        w = min(a[1], b[1]) - max(a[0], b[0])
        h = min(a[3], b[3]) - max(a[2], b[2])
        return w * h if w > 0 and h > 0 else 0.0

    drawn = list(node_txt.keys())
    if has_start:
        drawn.append(S)
    if has_end:
        drawn.append(E)
    all_rects = [node_rect(n) for n in drawn]
    label_rects = []
    for src, dst, lbl in edges:
        bs, bd = node_rect(src), node_rect(dst)
        sx, sr = pos[src]
        dx, dr = pos[dst]
        if sx == dx:
            pts = [(sx, bs[3]), (dx, bd[2])] if sr < dr \
                else [(sx, bs[2]), (dx, bd[3])]
        elif sr == dr:
            pts = [(bs[1], sr), (bd[0], dr)] if sx < dx \
                else [(bs[0], sr), (bd[1], dr)]
        elif sr < dr and (dx == 0.0 or dst in fork_pos):
            y1 = bs[3] + 0.15
            pts = [(sx, bs[3]), (sx, y1), (dx, y1), (dx, bd[2])]
        else:
            # NOTE: gutter at target x. Fine for adjacent-row returns;
            # long-distance right-rail -> spine returns can cross spine boxes.
            if sx < dx:
                pts = [(bs[1], sr), (dx, sr), (dx, dr), (bd[0], dr)]
            else:
                pts = [(bs[0], sr), (dx, sr), (dx, dr), (bd[1], dr)]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#444",
                lw=1.2, solid_capstyle="butt", zorder=2)
        (ax0, ay0), (ax1, ay1) = ax.transData.transform((pts[-2], pts[-1]))
        L = ((ax1 - ax0) ** 2 + (ay1 - ay0) ** 2) ** 0.5
        if L > 1:
            cut = min(10.0, L - 1.0)
            fx = ax1 - (ax1 - ax0) / L * cut
            fy = ay1 - (ay1 - ay0) / L * cut
            ax.annotate("", xy=pts[-1], xytext=inv.transform((fx, fy)),
                        arrowprops=dict(arrowstyle="-|>", color="#444",
                                        lw=1.2, mutation_scale=12),
                        zorder=2)
        if lbl:
            tmp = ax.text(0, 0, lbl, fontsize=8, color="#333", ha="center",
                          va="center", zorder=5,
                          bbox=dict(fc="white", ec="none", pad=1.2))
            tw = tmp.get_window_extent(renderer)
            tmp.remove()
            wu, hu = tw.width / pxu_x, tw.height / pxu_y
            best_seg, best_len = 0, -1.0
            for i in range(len(pts) - 1):
                (bx0, by0), (bx1, by1) = ax.transData.transform(
                    (pts[i], pts[i + 1]))
                bl = ((bx1 - bx0) ** 2 + (by1 - by0) ** 2) ** 0.5
                if bl > best_len:
                    best_seg, best_len = i, bl
            mx = (pts[best_seg][0] + pts[best_seg + 1][0]) / 2
            my = (pts[best_seg][1] + pts[best_seg + 1][1]) / 2
            horizontal = abs(pts[best_seg][1] - pts[best_seg + 1][1]) < 1e-9
            # Wider candidate list — includes off-axis offsets so adjacent
            # fork labels on the same horizontal run have room to separate.
            if horizontal:
                cands = ((0, 0), (0, -0.24), (0, 0.24),
                         (0.5, -0.24), (-0.5, -0.24), (0.5, 0.24), (-0.5, 0.24),
                         (0, -0.48), (0, 0.48),
                         (0.8, -0.36), (-0.8, -0.36), (0.8, 0.36), (-0.8, 0.36),
                         (0, -0.72), (0, 0.72))
            else:
                cands = ((0, 0), (-0.24, 0), (0.24, 0),
                         (-0.24, 0.5), (-0.24, -0.5), (0.24, 0.5), (0.24, -0.5),
                         (-0.48, 0), (0.48, 0),
                         (-0.36, 0.8), (-0.36, -0.8), (0.36, 0.8), (0.36, -0.8),
                         (-0.72, 0), (0.72, 0))
            cx, cy = mx, my
            placed = False
            for ox, oy in cands:
                cx, cy = mx + ox, my + oy
                rect = (cx - wu / 2, cx + wu / 2, cy - hu / 2, cy + hu / 2)
                if all(overlap(rect, r) <= 0 for r in all_rects) \
                        and all(overlap(rect, r) <= 0 for r in label_rects):
                    placed = True
                    break
            if not placed:
                # Fall back to the deepest offset rather than reverting to
                # (0, 0), which guarantees re-collision with the prior label.
                cx, cy = mx + cands[-1][0], my + cands[-1][1]
            ax.text(cx, cy, lbl, fontsize=8, color="#333", ha="center",
                    va="center", zorder=5,
                    bbox=dict(fc="white", ec="none", pad=1.2))
            label_rects.append((cx - wu / 2, cx + wu / 2,
                                cy - hu / 2, cy + hu / 2))

    # legend: only when non-default kinds are present, so kind-less specs
    # render byte-identical to the pre-kind baseline
    extra_kinds = {s.get("kind") for s in states
                   if s.get("kind") not in (None, "function")}
    if extra_kinds:
        legend_kinds = [k for k in KIND_STYLES
                        if k == "function" or k in extra_kinds]
        handles = [Patch(facecolor=_kind_colors(k)[0],
                         edgecolor=_kind_colors(k)[1], label=k)
                   for k in legend_kinds]
        ax.legend(handles=handles, loc="upper right", fontsize=8)

    return fig, pos


def main():
    if len(sys.argv) < 3:
        print("usage: render_diagram.py spec.json out.png", file=sys.stderr)
        return 2
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = sys.argv[2]
    if _graphviz(spec, out):
        print(f"rendered with graphviz -> {out}")
        return 0
    mp = _matplotlib(spec)
    if mp is not None:
        fig, _pos = mp
        fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
        print(f"rendered with matplotlib/networkx -> {out}")
        return 0
    print("error: no local renderer available. Need one of:\n"
          "  - graphviz Python package + dot.exe on PATH\n"
          "  - matplotlib + networkx\n"
          "The inline mermaid block is still valid.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())