# Analysis of issue #39 (no hardware): per-move overshoot, settling time and
# steady-state error at normal speed (X 4.5 mm/s, Z 10 mm/s), from the frame
# logs (jsonl "act" = target sent, "obs" = position read) of three stages of
# the track code, plotted with matplotlib. Lifetime: until #39 is merged.
#
# Usage: python claude_test/aic_oht_step_metrics_plot.py
import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

here = Path(__file__).parent
# Settled = within this band of the target until the hold ends. 0.1 mm is
# 2.5 pulses at 25 pulses/mm.
settle_band_mm = 0.1
min_hold_frames = 10

stages = [
    (
        "1 Before",
        [("aic_oht_replay_xz_20261222_diag2.jsonl", "xz")],
    ),
    (
        "2 Middle",
        [("aic_oht_replay_xz_20261222_track_a.jsonl", "xz")]
        + [(f"aic_oht_home_replay_20261222_exdiag{n}.jsonl", "z") for n in (1, 2, 3)]
        + [("aic_oht_home_replay_20261222_track2_rep03.jsonl", "z")],
    ),
    (
        "3 Lead 10",
        [
            (f"aic_oht_replay_xz5_20261222_x1_rep{n:02d}.jsonl", "xz")
            for n in range(1, 11)
        ]
        + [("aic_oht_home_replay_20261222_track3_rep06.jsonl", "z")]
        + [
            (f"aic_oht_home_replay_20261222_track4_rep{n:02d}.jsonl", "z")
            for n in range(1, 9)
        ],
    ),
    (
        "4 After",
        [
            (f"aic_oht_replay_xz5_20261222_lead0x1_rep{n:02d}.jsonl", "xz")
            for n in range(1, 11)
        ],
    ),
]

# Runs with only a text log: the Z peak of the 45 mm up move (1.5 s holds),
# so overshoot = peak - 45 for that move alone. Stage index, log names.
peak_logs = [
    (
        0,
        ["aic_oht_home_replay_20261222_run3.log"]
        + [f"aic_oht_home_replay_20261222_rep{n:02d}.log" for n in range(1, 11)],
    ),
    (
        1,
        [f"aic_oht_home_replay_20261222_track_rep{n:02d}.log" for n in range(1, 8)]
        + [f"aic_oht_home_replay_20261222_track2_rep{n:02d}.log" for n in (1, 2)],
    ),
]
peak_target_mm = 45.0

# One sentence per stage, printed under the figure.
stage_notes = [
    "speed chosen per move, stop and restart, decel 4000 pps^2",
    "position override only, decel 4000 pps^2, lead 20 pulses",
    "position override only, decel 1000 pps^2, lead 10 pulses",
    "position override only, decel 1000 pps^2, no lead",
]
# Every text in the figures is at least 18 pt (user request).
text_pt = 18
title_pt = 22
headline_pt = 26
plt.rcParams.update({"font.size": text_pt})

# Default categorical slots 1 and 2 (dataviz reference palette, light mode).
axis_colors = {"x": "#257de0", "z": "#f47230"}
ink = "#1f1f1f"
ink_secondary = "#5f6368"
grid_color = "#e6e6e6"


def load(name):
    rows = [json.loads(line) for line in (here / name).read_text().splitlines()]
    acts = [(r[1], r[2]) for r in rows if r[0] == "act"]
    obs = [(r[1], r[2]) for r in rows if r[0] == "obs"]
    return acts, obs


def moves(acts, obs, axis):
    """One dict per move: overshoot, settling time, steady-state error."""
    key = f"{axis}.pos"
    # The replay reads observation k after it sent action k - 1, so
    # observation k shows where action k - 1 left the axis.
    count = min(len(obs), len(acts) + 1)
    target = [acts[k - 1][1][key] for k in range(1, count)]
    act_time = [acts[k - 1][0] for k in range(1, count)]
    position = [obs[k][1][key] for k in range(1, count)]
    obs_time = [obs[k][0] for k in range(1, count)]
    results = []
    start = 0
    hold_end = None
    while start < len(target):
        end = start
        while end + 1 < len(target) and target[end + 1] == target[start]:
            end += 1
        if start > 0 and end - start + 1 >= min_hold_frames:
            direction = 1 if target[start] > target[start - 1] else -1
            error = [p - target[start] for p in position[start : end + 1]]
            overshoot = max(0.0, max(direction * e for e in error))
            settled_at = None
            for j in range(len(error)):
                if all(abs(e) <= settle_band_mm for e in error[j:]):
                    settled_at = j
                    break
            settling = (
                obs_time[start + settled_at] - act_time[start]
                if settled_at is not None
                else None
            )
            ramp = range((hold_end or 0) + 1, start)
            lag = max((abs(position[k] - target[k]) for k in ramp), default=0.0)
            results.append(
                {
                    "overshoot": overshoot,
                    "settling": settling,
                    "hold_s": obs_time[end] - act_time[start],
                    "steady": abs(error[-1]),
                    "lag": lag,
                }
            )
        if end - start + 1 >= min_hold_frames:
            hold_end = end
        start = end + 1
    return results


def text_peaks():
    """Overshoot of the Z up move per text-only run, by stage index."""
    import re

    found = {}
    for index, names in peak_logs:
        values = []
        for name in names:
            text = (here / name).read_text(encoding="utf-8")
            peak = float(re.search(r"Z peak ([0-9.]+) mm", text).group(1))
            values.append(max(0.0, peak - peak_target_mm))
        found[index] = values
    return found


def collect():
    table = []
    for label, runs in stages:
        per_axis = {"x": [], "z": []}
        for name, axes in runs:
            acts, obs = load(name)
            for axis in axes:
                per_axis[axis] += moves(acts, obs, axis)
        table.append((label, len(runs), per_axis))
    return table


def style(ax, title, unit):
    ax.set_title(title, loc="left", fontsize=title_pt, color=ink, pad=14)
    ax.set_ylabel(unit, color=ink_secondary, fontsize=text_pt)
    ax.grid(axis="y", color=grid_color, linewidth=1.0)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#bdbdbd")
    ax.tick_params(colors=ink_secondary, labelsize=text_pt)


def plot_metrics(table, path):
    measures = [
        ("overshoot", "Overshoot", "mm past the target"),
        ("settling", f"Settling time to ±{settle_band_mm} mm", "s"),
        ("steady", "Steady-state error after the 1.5 s hold", "mm"),
        ("lag", "Largest tracking error while moving", "mm behind"),
    ]
    peaks = text_peaks()
    fig, axes = plt.subplots(2, 2, figsize=(22, 17))
    offsets = {"x": -0.17, "z": 0.17}
    for ax, (field, title, unit) in zip(axes.flat, measures):
        top = 0.0
        for index, (_, _, per_axis) in enumerate(table):
            for axis, values in per_axis.items():
                if not values:
                    continue
                numbers = [m[field] for m in values if m[field] is not None]
                missing = [m for m in values if m[field] is None]
                spread = [(i % 7 - 3) * 0.02 for i in range(len(numbers))]
                xs = [index + offsets[axis] + s for s in spread]
                ax.scatter(
                    xs,
                    numbers,
                    s=90,
                    color=axis_colors[axis],
                    edgecolors="white",
                    linewidths=1.0,
                    alpha=0.9,
                    zorder=3,
                )
                if numbers:
                    median = statistics.median(numbers)
                    centre = index + offsets[axis]
                    ax.hlines(
                        median,
                        centre - 0.13,
                        centre + 0.13,
                        color=ink,
                        linewidth=3,
                        zorder=4,
                    )
                    top = max(top, max(numbers))
                if missing:
                    # Not settled before the hold ended: drawn hollow at
                    # the hold length.
                    holds = [m["hold_s"] for m in missing]
                    ax.scatter(
                        [index + offsets[axis]] * len(holds),
                        holds,
                        s=120,
                        facecolors="none",
                        edgecolors=axis_colors[axis],
                        linewidths=2,
                        zorder=3,
                    )
                    ax.annotate(
                        f"{len(missing)} not settled",
                        (index + offsets[axis], max(holds)),
                        textcoords="offset points",
                        xytext=(10, -6),
                        fontsize=text_pt,
                        color=ink_secondary,
                    )
                    top = max(top, max(holds))
        if field == "overshoot":
            for index, values in peaks.items():
                spread = [(i % 7 - 3) * 0.02 for i in range(len(values))]
                ax.scatter(
                    [index + 0.4 + s for s in spread],
                    values,
                    s=110,
                    marker="^",
                    color=axis_colors["z"],
                    edgecolors="white",
                    linewidths=1.0,
                    zorder=3,
                )
                top = max(top, max(values))
        ax.set_xticks(range(len(table)))
        ax.set_xticklabels([label for label, _, _ in table])
        ax.set_xlim(-0.6, len(table) - 0.3)
        ax.set_ylim(0, top * 1.15 if top else 1)
        style(ax, title, unit)
    handles = [
        plt.Line2D(
            [],
            [],
            marker="o",
            markersize=12,
            linestyle="",
            color=axis_colors[a],
            label=n,
        )
        for a, n in (("x", "X (motor 1)"), ("z", "Z (motor 2)"))
    ] + [
        plt.Line2D(
            [],
            [],
            marker="^",
            markersize=12,
            linestyle="",
            color=axis_colors["z"],
            label="Z up move, text log",
        ),
        plt.Line2D([], [], color=ink, linewidth=3, label="median"),
    ]
    fig.suptitle(
        "Track mode at normal speed (X 4.5 mm/s, Z 10 mm/s), one dot per move",
        x=0.01,
        y=0.985,
        ha="left",
        fontsize=headline_pt,
        color=ink,
    )
    fig.legend(
        handles=handles,
        loc="upper left",
        ncol=4,
        frameon=False,
        fontsize=text_pt,
        bbox_to_anchor=(0.005, 0.955),
    )
    notes = []
    for (label, runs, per_axis), note in zip(table, stage_notes):
        run_word = "run" if runs == 1 else "runs"
        notes.append(
            f"{label}: {note}; {runs} {run_word}, "
            f"{len(per_axis['x'])} X and {len(per_axis['z'])} Z moves."
        )
    notes.append(
        f"Triangles: Z up-move overshoot from {len(peaks[0])} (stage 1) and "
        f"{len(peaks[1])} (stage 2) runs with only a text log."
    )
    notes.append("Bench runs of 2026-12-22, motors 1 and 2 on the sLAN_all boxes.")
    for line, note in enumerate(notes):
        fig.text(
            0.01,
            0.012 + (len(notes) - 1 - line) * 0.024,
            note,
            fontsize=text_pt,
            color=ink_secondary,
        )
    fig.tight_layout(rect=(0, 0.035 + 0.024 * len(notes), 1, 0.92))
    fig.subplots_adjust(hspace=0.32)
    fig.savefig(path, dpi=110, facecolor="white")


def plot_trace(path):
    """Z error around the stop at 45 mm, one run per stage."""
    examples = [
        ("1 Before", "aic_oht_replay_xz_20261222_diag2.jsonl", "#257de0"),
        ("2 Middle", "aic_oht_replay_xz_20261222_track_a.jsonl", "#f47230"),
        ("4 After", "aic_oht_replay_xz5_20261222_lead0x1_rep01.jsonl", "#00b894"),
    ]
    window = (-1.5, 1.45)
    fig, ax = plt.subplots(figsize=(17, 9.5))
    for label, name, color in examples:
        acts, obs = load(name)
        target = [a["z.pos"] for _, a in acts]
        # First frame where the target reaches 45 mm.
        stop = next(i for i, v in enumerate(target) if v >= 45.0)
        t0 = acts[stop][0]
        times, errors = [], []
        for k in range(1, min(len(obs), len(acts) + 1)):
            t = obs[k][0] - t0
            if window[0] <= t <= window[1]:
                times.append(t)
                errors.append(obs[k][1]["z.pos"] - target[k - 1])
        ax.plot(times, errors, color=color, linewidth=3, label=label)
    ax.axhspan(-settle_band_mm, settle_band_mm, color="#ececec", zorder=0)
    ax.axhline(0, color="#bdbdbd", linewidth=1.0)
    ax.axvline(0, color="#9e9e9e", linewidth=1.2, linestyle="--")
    ax.annotate(
        "target stops",
        (0, ax.get_ylim()[0]),
        textcoords="offset points",
        xytext=(8, 10),
        fontsize=text_pt,
        color=ink_secondary,
    )
    ax.set_xlim(*window)
    ax.set_xlabel(
        "s from the moment the target stops at 45 mm",
        color=ink_secondary,
        fontsize=text_pt,
    )
    style(ax, "Z position minus target around the stop at 45 mm", "mm")
    ax.legend(frameon=False, fontsize=text_pt, loc="lower right")
    fig.text(
        0.01,
        0.015,
        f"Grey band ±{settle_band_mm} mm; below 0 is behind the target, "
        "above 0 is past it.",
        fontsize=text_pt,
        color=ink_secondary,
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=110, facecolor="white")


def plot_single(table, field, title, unit, path):
    """One measure, stage 1 (before) against stage 3 (after) only."""
    shown = [0, 3]
    peaks = text_peaks() if field == "overshoot" else {}
    fig, ax = plt.subplots(figsize=(15, 10))
    offsets = {"x": -0.17, "z": 0.17}
    top = 0.0
    for slot, index in enumerate(shown):
        _, _, per_axis = table[index]
        for axis, values in per_axis.items():
            numbers = [m[field] for m in values if m[field] is not None]
            if not numbers:
                continue
            spread = [(i % 7 - 3) * 0.02 for i in range(len(numbers))]
            ax.scatter(
                [slot + offsets[axis] + s for s in spread],
                numbers,
                s=120,
                color=axis_colors[axis],
                edgecolors="white",
                linewidths=1.0,
                alpha=0.9,
                zorder=3,
            )
            centre = slot + offsets[axis]
            ax.hlines(
                statistics.median(numbers),
                centre - 0.13,
                centre + 0.13,
                color=ink,
                linewidth=3,
                zorder=4,
            )
            top = max(top, max(numbers))
        if index in peaks:
            values = peaks[index]
            spread = [(i % 7 - 3) * 0.02 for i in range(len(values))]
            ax.scatter(
                [slot + 0.4 + s for s in spread],
                values,
                s=140,
                marker="^",
                color=axis_colors["z"],
                edgecolors="white",
                linewidths=1.0,
                zorder=3,
            )
            top = max(top, max(values))
    ax.set_xticks(range(len(shown)))
    ax.set_xticklabels(["Before", "After"])
    ax.set_xlim(-0.6, len(shown) - 0.3)
    ax.set_ylim(0, top * 1.15 if top else 1)
    style(ax, title, unit)
    handles = [
        plt.Line2D(
            [],
            [],
            marker="o",
            markersize=13,
            linestyle="",
            color=axis_colors[a],
            label=n,
        )
        for a, n in (("x", "X (motor 1)"), ("z", "Z (motor 2)"))
    ]
    if peaks:
        handles.append(
            plt.Line2D(
                [],
                [],
                marker="^",
                markersize=13,
                linestyle="",
                color=axis_colors["z"],
                label="Z up move, text log",
            )
        )
    handles.append(plt.Line2D([], [], color=ink, linewidth=3, label="median"))
    ax.legend(handles=handles, frameon=False, fontsize=text_pt, loc="upper right")
    notes = []
    for index, name in ((0, "Before"), (3, "After")):
        _, runs, per_axis = table[index]
        run_word = "run" if runs == 1 else "runs"
        notes.append(
            f"{name}: {stage_notes[index]}; {runs} {run_word}, "
            f"{len(per_axis['x'])} X and {len(per_axis['z'])} Z moves."
        )
    if peaks:
        notes.append(
            f"Triangles: Z up-move overshoot of {len(peaks[0])} more Before "
            "runs with only a text log (one at decel 1000)."
        )
    notes.append("Normal speed (X 4.5 mm/s, Z 10 mm/s), bench 2026-12-22.")
    for line, note in enumerate(notes):
        fig.text(
            0.01,
            0.015 + (len(notes) - 1 - line) * 0.04,
            note,
            fontsize=text_pt,
            color=ink_secondary,
        )
    fig.tight_layout(rect=(0, 0.03 + 0.04 * len(notes), 1, 1))
    fig.savefig(path, dpi=110, facecolor="white")


table = collect()
for label, runs, per_axis in table:
    for axis, values in per_axis.items():
        if not values:
            continue
        settled = [m["settling"] for m in values if m["settling"] is not None]
        print(
            f"{label:9} {axis}: {len(values):3} moves, "
            f"overshoot median {statistics.median(m['overshoot'] for m in values):.2f}"
            f" max {max(m['overshoot'] for m in values):.2f} mm; settling "
            f"median {statistics.median(settled) if settled else float('nan'):.2f}"
            f" max {max(settled) if settled else float('nan'):.2f} s "
            f"({len(values) - len(settled)} not settled); steady median "
            f"{statistics.median(m['steady'] for m in values):.2f} max "
            f"{max(m['steady'] for m in values):.2f} mm; lag median "
            f"{statistics.median(m['lag'] for m in values):.2f} max "
            f"{max(m['lag'] for m in values):.2f} mm"
        )
peaks = text_peaks()
for index, values in peaks.items():
    print(f"stage {index + 1} text peaks, Z up overshoot: {values}")
plot_metrics(table, here / "aic_oht_step_metrics_20261222.png")
plot_trace(here / "aic_oht_step_trace_20261222.png")
plot_single(
    table,
    "overshoot",
    "Overshoot per move, before and after the track fix",
    "mm past the target",
    here / "aic_oht_overshoot_20261222.png",
)
plot_single(
    table,
    "settling",
    f"Settling time to ±{settle_band_mm} mm, before and after",
    "s after the target stops",
    here / "aic_oht_settling_20261222.png",
)
print("saved plots")
