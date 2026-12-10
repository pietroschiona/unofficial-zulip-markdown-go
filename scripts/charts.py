#!/usr/bin/env python3
"""Generate the two benchmark SVGs from the recorded evidence.

No hand-written numbers reach the SVG: every plotted value, count and label
comes from bench/evidence/results.json (cross-checked with bench/PUBLIC.json).
Run from any directory; paths are relative to the repository root.
"""
import argparse
import json
import math
import statistics
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "bench" / "evidence" / "results.json"
PUBLIC = ROOT / "bench" / "PUBLIC.json"
OUT_DIR = ROOT / "docs" / "img"

FONT = "-apple-system, &quot;Segoe UI&quot;, Roboto, Helvetica, Arial, sans-serif"
WHITE = "#ffffff"
INK = "#191919"
MUTED = "#666666"
GRID = "#e8e8e8"
BLUE = "#257de0"
ORANGE = "#f47230"
REFERENCE = "#6b7280"

WIDTH = 720
PAD = 24
LABEL_W = 168
AXIS_X = PAD + LABEL_W
ROW = 56
SPEED_HEADER = 118
LATENCY_HEADER = 132
FOOTER_GAP = 40
VALUE_SIZE = 11.0
TEXT_UNIT = 0.6  # estimated width per character, in font-size units


class EvidenceError(Exception):
    pass


def die(message, code=2):
    print(message, file=sys.stderr)
    raise SystemExit(code)


def load_json(path):
    try:
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        raise EvidenceError(f"charts: cannot read {path.name}: {exc}") from exc


def field(obj, name, kind, where):
    if not isinstance(obj, dict) or name not in obj:
        raise EvidenceError(f"charts: missing {where}.{name}")
    value = obj[name]
    valid = isinstance(value, bool) if kind is bool else isinstance(value, kind) and not isinstance(value, bool)
    if not valid:
        raise EvidenceError(f"charts: invalid {where}.{name}")
    return value


def read_evidence():
    data = load_json(EVIDENCE)
    if field(data, "ok", bool, "results") is not True:
        raise EvidenceError("charts: results.ok is not true")
    cases = field(data, "results", list, "results")
    if not cases:
        raise EvidenceError("charts: results.results is empty")
    runs = field(data, "runs", int, "results")
    warmup = field(data, "warmup", int, "results")
    floor = field(data, "minimum_speedup", (int, float), "results")
    metric = field(data, "metric", str, "results")
    if runs <= 0 or warmup < 0 or floor <= 0:
        raise EvidenceError("charts: runs, warmup or minimum_speedup out of range")
    if metric not in ("wall", "loop_ns"):
        raise EvidenceError(f"charts: unsupported metric {metric!r}")

    rows = []
    for index, case in enumerate(cases):
        prefix = f"results.results[{index}]"
        if not isinstance(case, dict):
            raise EvidenceError(f"charts: {prefix} is not an object")
        name = field(case, "case", str, prefix)
        speedup = field(case, "speedup", (int, float), prefix)
        source = field(case, "source_median_s", (int, float), prefix)
        target = field(case, "target_median_s", (int, float), prefix)
        if speedup <= 0 or source <= 0 or target <= 0:
            raise EvidenceError(f"charts: non-positive measurement in {prefix}")
        rows.append((name, speedup, source, target))

    public = load_json(PUBLIC)
    for name in ("claim", "date", "host"):
        field(public, name, str, "PUBLIC")
    if field(public, "metric", str, "PUBLIC") != metric or field(public, "runs", int, "PUBLIC") != runs:
        raise EvidenceError("charts: PUBLIC disagrees with results on metric or runs")
    published_median = field(public, "median", (int, float), "PUBLIC")
    if not math.isclose(published_median, round(statistics.median(row[1] for row in rows), 2), abs_tol=0.005):
        raise EvidenceError("charts: PUBLIC disagrees with results on median")
    return rows, runs, warmup, floor, metric


def fmt(value):
    return f"{value:.1f}"


def esc(value):
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def text_tag(x, y, value, size=VALUE_SIZE, fill=INK, anchor="start", weight=None):
    attrs = [f'x="{fmt(x)}"', f'y="{fmt(y)}"', f'font-family="{FONT}"', f'font-size="{fmt(size)}"']
    if weight is not None:
        attrs.append(f'font-weight="{weight}"')
    attrs += [f'fill="{fill}"', f'text-anchor="{anchor}"']
    return f"  <text {' '.join(attrs)}>{esc(value)}</text>"


def nice_ticks(limit):
    steps = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]
    ticks = [step for step in steps if step <= limit]
    return ticks[-4:] if len(ticks) > 4 else ticks


def bar_path(left, top, right, height, radius=4):
    if right <= left + radius:
        right = left + radius
    return (
        f"M {fmt(left)},{fmt(top)} H {fmt(right - radius)} "
        f"Q {fmt(right)},{fmt(top)} {fmt(right)},{fmt(top + radius)} "
        f"V {fmt(top + height - radius)} "
        f"Q {fmt(right)},{fmt(top + height)} {fmt(right - radius)},{fmt(top + height)} "
        f"H {fmt(left)} Z"
    )


def method_label(metric):
    if metric == "wall":
        return "wall clock per process run, startup included"
    return "in-process loop, nanoseconds per iteration"


def value_label(text, bar_end, center_y, color, allow_inside):
    outside_x = bar_end + 8
    width = TEXT_UNIT * VALUE_SIZE * len(text)
    if outside_x + width <= WIDTH - PAD or not allow_inside:
        return text_tag(outside_x, center_y, text)
    return text_tag(bar_end - 8, center_y, text, fill=WHITE, anchor="end")


def svg_frame(uid, title, desc, height):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="{uid}-title {uid}-desc">',
        f'  <title id="{uid}-title">{esc(title)}</title>',
        f'  <desc id="{uid}-desc">{esc(desc)}</desc>',
        f'  <rect width="{WIDTH}" height="{height}" fill="{WHITE}"/>',
        text_tag(PAD, 32, title, size=18, weight=600),
    ]


def footer(out, height, runs, warmup):
    label = f"Median of {runs} runs after {warmup} warmup runs · source: bench/evidence/results.json"
    out.append(text_tag(PAD, height - 18, label, size=10.5, fill=MUTED))


def grid(out, ticks, limit, axis_x, right, grid_top, grid_bottom, unit):
    for tick in ticks:
        x = axis_x + tick / limit * (right - axis_x)
        crisp = math.floor(x) + 0.5
        out.append(
            f'  <line x1="{fmt(crisp)}" y1="{fmt(grid_top)}" x2="{fmt(crisp)}" '
            f'y2="{fmt(grid_bottom)}" stroke="{GRID}" stroke-width="1"/>'
        )
        out.append(text_tag(x, grid_top - 10, fmt(tick) + unit, fill=MUTED, anchor="middle"))


def speedup_svg(rows, runs, warmup, floor, metric):
    height = SPEED_HEADER + ROW * len(rows) + FOOTER_GAP
    values = [row[1] for row in rows]
    limit = max(math.ceil(max(values) * 1.15), math.ceil(floor * 1.25))
    ticks = nice_ticks(limit)
    longest = max(len(fmt(value)) + 1 for value in values)
    right = WIDTH - PAD - math.ceil(TEXT_UNIT * VALUE_SIZE * longest) - 8
    desc = (
        f"Horizontal bar chart of {len(rows)} case{'s' if len(rows) != 1 else ''} measured in {metric}. "
        f"Speedup ranges from {fmt(min(values))}× to {fmt(max(values))}×; "
        f"acceptance floor {fmt(floor)}×. Median of {runs} runs after {warmup} warmup runs; "
        "source: bench/evidence/results.json."
    )
    out = svg_frame("speedup", "Measured speedup over upstream", desc, height)
    out.append(text_tag(PAD, 54, f"{method_label(metric)}; median of {runs} runs", fill=MUTED))
    grid_bottom = SPEED_HEADER + ROW * len(rows) - 16
    grid(out, ticks, limit, AXIS_X, right, 88, grid_bottom, "×")
    floor_x = AXIS_X + floor / limit * (right - AXIS_X)
    out.append(
        f'  <line x1="{fmt(floor_x)}" y1="88" x2="{fmt(floor_x)}" y2="{fmt(grid_bottom)}" '
        f'stroke="{REFERENCE}" stroke-width="1"/>'
    )
    out.append(text_tag(floor_x + 6, grid_bottom + 16, f"acceptance floor {fmt(floor)}×", fill=REFERENCE))
    for index, (name, speedup, _source, _target) in enumerate(rows):
        top = SPEED_HEADER + index * ROW + 12
        end = AXIS_X + speedup / limit * (right - AXIS_X)
        out.append(f'  <path d="{bar_path(AXIS_X, top, end, 20)}" fill="{BLUE}"/>')
        out.append(text_tag(PAD, top + 14, name, anchor="end"))
        out.append(value_label(fmt(speedup) + "×", end, top + 14, BLUE, True))
    footer(out, height, runs, warmup)
    return "\n".join(out) + "\n"


def latency_svg(rows, runs, warmup, metric):
    height = LATENCY_HEADER + ROW * len(rows) + FOOTER_GAP
    sources = [row[2] * 1000 for row in rows]
    targets = [row[3] * 1000 for row in rows]
    limit = math.ceil(max(sources) * 1.15)
    if limit <= 0:
        raise EvidenceError("charts: latency axis is not positive")
    ticks = nice_ticks(limit)
    longest = max(len(fmt(value)) + 3 for value in sources + targets)
    right = WIDTH - PAD - math.ceil(TEXT_UNIT * VALUE_SIZE * longest) - 8
    desc = (
        f"Grouped horizontal bar chart of {len(rows)} cases: upstream median latency from "
        f"{fmt(min(sources))} to {fmt(max(sources))} ms, Go port from {fmt(min(targets))} to "
        f"{fmt(max(targets))} ms; lower is better. Median of {runs} runs after {warmup} warmup runs; "
        "source: bench/evidence/results.json."
    )
    out = svg_frame("latency", "Latency per case: upstream vs Go port", desc, height)
    out.append(
        text_tag(
            PAD,
            54,
            f"{method_label(metric)}; median of {runs} runs after {warmup} warmup; lower is better",
            fill=MUTED,
        )
    )
    out.append(f'  <rect x="{PAD}" y="70" width="10" height="10" fill="{ORANGE}"/>')
    out.append(text_tag(PAD + 16, 79, "upstream"))
    out.append(f'  <rect x="{PAD + 92}" y="70" width="10" height="10" fill="{BLUE}"/>')
    out.append(text_tag(PAD + 108, 79, "Go port"))
    grid_bottom = LATENCY_HEADER + ROW * len(rows) - 4
    grid(out, ticks, limit, AXIS_X, right, 114, grid_bottom, " ms")
    for index, (name, _speedup, source, target) in enumerate(rows):
        top = LATENCY_HEADER + index * ROW + 12
        source_end = AXIS_X + source * 1000 / limit * (right - AXIS_X)
        target_end = AXIS_X + target * 1000 / limit * (right - AXIS_X)
        out.append(f'  <path d="{bar_path(AXIS_X, top, source_end, 12)}" fill="{ORANGE}"/>')
        out.append(f'  <path d="{bar_path(AXIS_X, top + 14, target_end, 12)}" fill="{BLUE}"/>')
        out.append(text_tag(PAD, top + 18, name, anchor="end"))
        out.append(value_label(fmt(source * 1000) + " ms", source_end, top + 10, ORANGE, False))
        out.append(value_label(fmt(target * 1000) + " ms", target_end, top + 24, BLUE, True))
    footer(out, height, runs, warmup)
    return "\n".join(out) + "\n"


def render(directory):
    rows, runs, warmup, floor, metric = read_evidence()
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in (
        ("speedup.svg", speedup_svg(rows, runs, warmup, floor, metric)),
        ("latency.svg", latency_svg(rows, runs, warmup, metric)),
    ):
        (directory / name).write_text(content, encoding="utf-8", newline="\n")


def check():
    with tempfile.TemporaryDirectory() as temp:
        generated = Path(temp)
        render(generated)
        for name in ("speedup.svg", "latency.svg"):
            expected = OUT_DIR / name
            if not expected.is_file() or expected.read_bytes() != (generated / name).read_bytes():
                die(f"charts: FAIL docs/img/{name} (run: python3 scripts/charts.py)", 3)
    print("charts: ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify committed SVGs without writing them")
    args = parser.parse_args()
    try:
        if args.check:
            check()
        else:
            render(OUT_DIR)
    except EvidenceError as exc:
        die(str(exc), 2)


if __name__ == "__main__":
    main()
