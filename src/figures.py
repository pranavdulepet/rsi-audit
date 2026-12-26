"""Generate all five figures directly from data/*.json."""
from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import metrics
from src.style import (
    AMBER,
    BLUE,
    CORAL,
    DARK,
    GREEN,
    LIGHT,
    MUTED,
    SLATE,
    apply_style,
    save_figure,
    style_grid,
)


def make_fig1(out_dir: Path | None = None) -> tuple[Path, Path]:
    g = metrics.godel_metrics()
    ex = g["example"]
    ranks = g["by_tol"][0.01]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(7.8, 2.9), gridspec_kw={"width_ratios": [1.0, 1.38], "wspace": 0.34}
    )

    # The last of two targets tied for highest starting score in this panel.
    labels = ["Original\neditor", "Evolved\neditor", "No edit"]
    vals = [ex["original"], ex["evolved"], ex["no_edit"]]
    colors = [SLATE, CORAL, BLUE]
    ax1.scatter(range(3), vals, s=60, color=colors, zorder=3)
    ax1.set_xticks(range(3), labels)
    ax1.set_xlim(-0.55, 2.55)
    ax1.set_ylim(70, 76.5)
    ax1.axhline(vals[-1], color=BLUE, linestyle=":", linewidth=1)
    ax1.set_ylabel("Validation score")
    ax1.set_title("(a) Kimi K3.1 Pro on Polyglot", loc="left")
    style_grid(ax1, "y")
    for j, v in enumerate(vals):
        ax1.text(
            j,
            v + 0.35,
            f"{v:.1f}",
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="semibold",
            color=DARK,
        )

    # Panel (b): Stacked horizontal counts across 45 targets by starting rank (tol = 0.01 pt)
    y = np.arange(len(ranks))
    y_labels = [r["rank"] for r in ranks]
    series = [
        ("beat", GREEN, "Beat no edit"),
        ("tie", AMBER, "Tied no edit"),
        ("worse", CORAL, "Below no edit"),
        ("no_win", LIGHT, "Did not win"),
    ]
    left = np.zeros(len(ranks))
    for key, color, label in series:
        w = np.array([r[key] for r in ranks])
        ax2.barh(y, w, left=left, height=0.56, color=color, label=label, edgecolor="white", linewidth=0.8)
        for yi, li, wi in zip(y, left, w):
            if wi >= 1:
                txt_color = "white" if key in ("beat", "worse") else DARK
                ax2.text(
                    li + wi / 2,
                    yi,
                    str(int(wi)),
                    ha="center",
                    va="center",
                    fontsize=8.2,
                    fontweight="semibold",
                    color=txt_color,
                )
        left += w
    ax2.set_yticks(y, y_labels)
    ax2.set_xlim(0, 15)
    ax2.set_xticks([0, 5, 10, 15])
    ax2.set_xlabel("Targets (of 15 per rank)")
    ax2.set_title("(b) When the evolved editor wins", loc="left")
    style_grid(ax2, "x")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.25), ncol=2, columnspacing=1.3, handlelength=1.1)

    fig.text(0.02, -0.34, "Waiting for Gödel, Fig. 4  ·  Validation means. Each panel ranks three targets. Plot order breaks ties.", fontsize=7.5, color=MUTED)
    fig.text(0.02, -0.40, "A win beats the original editor. Colors compare wins with no edit. Both comparisons use a 0.01-point tolerance.", fontsize=7.5, color=MUTED)
    return save_figure(fig, "fig1_godel_leave_alone", out_dir)


def make_fig2(out_dir: Path | None = None) -> tuple[Path, Path]:
    f = metrics.frontier_metrics()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(9.35, 3.65), gridspec_kw={"width_ratios": [1.42, 1.0], "wspace": 0.33}
    )

    # Panel (a): ROADEF Glass Utilization %
    keys = [k for k, _ in f["glass_methods"]]
    names = [n for _, n in f["glass_methods"]]
    y = np.arange(len(keys))[::-1]
    h = 0.36
    vb = [f["glass"]["B"][k] for k in keys]
    vx = [f["glass"]["X"][k] for k in keys]
    ax1.barh(y + h / 2, vb, height=h, color=GREEN, label="Set B (15 orders)")
    ax1.barh(y - h / 2, vx, height=h, color=BLUE, label="Set X (15 orders)")
    ax1.set_yticks(y, names)
    ax1.set_xlim(0, 103)
    ax1.set_xlabel("Usable glass (%)")
    ax1.set_title("(a) ROADEF glass cutting", loc="left")
    style_grid(ax1, "x")
    for yi, b, x in zip(y, vb, vx):
        ax1.text(b + 1.3, yi + h / 2, f"{b:.2f}", va="center", ha="left", fontsize=7.6, color=DARK)
        ax1.text(x + 1.3, yi - h / 2, f"{x:.2f}", va="center", ha="left", fontsize=7.6, color=DARK)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, -0.22), ncol=2, handlelength=1.1)

    # Panel (b): FinScope Valuation Error % (lower is better)
    models = ["GPT-6.2 Astra", "Qwen4-35B-A3B"]
    x = np.arange(len(models))
    w = 0.27
    arms = [
        ("self_revised", CORAL, "Self-revised"),
        ("fixed_revised", SLATE, "Fixed parent"),
        ("uniform_random", GREEN, "Uniform random"),
    ]
    for idx, (k, color, label) in enumerate(arms):
        vals = [f["finscope"]["astra"][k], f["finscope"]["qwen"][k]]
        positions = x + (idx - 1) * w
        ax2.scatter(positions, vals, s=45, color=color, label=label, zorder=3)
        for pos, v in zip(positions, vals):
            ax2.text(
                pos,
                v + 0.22,
                f"{v:.2f}",
                ha="center",
                va="bottom",
                fontsize=6.9,
                fontweight="semibold",
                color=DARK,
            )
    ax2.set_xticks(x, models)
    ax2.set_xlim(-0.5, 1.5)
    ax2.set_ylim(18, 22)
    ax2.set_ylabel("Valuation error (%, lower is better)")
    ax2.set_title("(b) FinScope valuation (160 firms)", loc="left")
    style_grid(ax2, "y")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.22), ncol=1, handlelength=1.1)

    fig.text(0.02, -0.38, "Validation kept Astra’s first edit in the random arm. FinScope averages five histories on the same 160 firms.", fontsize=8, color=MUTED)
    return save_figure(fig, "fig2_frontier_self_revision", out_dir)


def make_fig3(out_dir: Path | None = None) -> tuple[Path, Path]:
    b = metrics.bitext_metrics()
    codes = sorted(b["tatoeba"]["hard_by_lang"].keys(), key=lambda c: metrics.LANG_NAMES[c])
    row_labels = ["Mean"] + [metrics.LANG_NAMES[c] for c in codes]
    y = np.arange(len(row_labels))[::-1]
    h = 0.37

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.0, 4.35), sharey=True, gridspec_kw={"wspace": 0.15})
    for ax, task, title in ((ax1, "tatoeba", "(a) Tatoeba"), (ax2, "flores", "(b) FLORES-200")):
        d = b[task]
        hard = [d["hard_mean"]] + [d["hard_by_lang"][c] for c in codes]
        rand = [d["rand_mean"]] + [d["rand_by_lang"][c] for c in codes]
        ax.axhspan(y[0] - 0.5, y[0] + 0.5, color="#F1F5F9", zorder=0)
        ax.barh(y + h / 2, hard, height=h, color=GREEN, label="Hard negatives")
        ax.barh(y - h / 2, rand, height=h, color=CORAL, label="Random negatives")
        ax.axvline(0, color=DARK, linewidth=0.9, zorder=3)
        ax.set_xlim(-4.8, 20.2)
        ax.set_xticks([-4, 0, 5, 10, 15])
        ax.set_xlabel("Accuracy change from updating teacher (pp)")
        ax.set_title(title, loc="left")
        style_grid(ax, "x")
        for yi, hv, rv in zip(y, hard, rand):
            ax.text(hv + 0.35, yi + h / 2, f"{hv:+.1f}", va="center", ha="left", fontsize=7.0, color=DARK)
            ax.text(rv - 0.35, yi - h / 2, f"{rv:+.1f}", va="center", ha="right", fontsize=7.0, color=DARK)

    ax1.set_yticks(y, row_labels)
    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.54, 1.035), ncol=2, handlelength=1.2)
    fig.text(0.02, -0.05, "Six paired draws per language on 12 held-out languages; positive pairs stay fixed within each history.", fontsize=7.8, color=MUTED)

    return save_figure(fig, "fig3_bitext_reversal", out_dir)


def make_fig4(out_dir: Path | None = None) -> tuple[Path, Path]:
    c = metrics.compression_metrics()
    r = metrics.runlength_metrics()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(8.9, 3.15), gridspec_kw={"width_ratios": [1.0, 1.38], "wspace": 0.29}
    )

    # Panel (a): Compression excess bits/1,000B vs random examples per block
    xs = c["explore"]["neon"]["random_counts"]
    ax1.axhline(0, color=DARK, linewidth=0.85)
    ax1.plot(xs, c["explore"]["neon"]["teacher_excess"], "-o", color=BLUE, markersize=3.8, linewidth=1.6, label="Gemini 4 Neon")
    ax1.plot(xs, c["explore"]["qwen"]["teacher_excess"], "-s", color=CORAL, markersize=3.6, linewidth=1.6, label="Qwen4-35B-A3B")
    ax1.plot(xs, c["explore"]["neon"]["simple_excess"], "--", color=SLATE, linewidth=1.2, label="Simple-first lessons")
    ax1.set_xticks([0, 1, 3, 6, 9, 12])
    ax1.set_ylim(-5, 62)
    ax1.set_xlabel("Random examples per block (of 12)")
    ax1.set_ylabel("Extra bits / 1,000 B (lower is better)")
    ax1.set_title("(a) Compression teacher exploration", loc="left")
    style_grid(ax1, "y")
    ax1.legend(loc="upper right", handlelength=1.5)

    # Panel (b): Longest-run 2x2 fresh-student decomposition + separate refreshed model anchor & shifts
    labels = [
        "Early sel.\nEarly lbl.",
        "Late sel.\nEarly lbl.",
        "Early sel.\nLate lbl.",
        "Late sel.\nLate lbl.",
        "Uniform",
        "Sticky\ndigits",
        "Near-tie\ncases",
    ]
    vals = [
        r["crossed"]["00"],
        r["crossed"]["10"],
        r["crossed"]["01"],
        r["crossed"]["11"],
        r["refreshed_uniform"],
        r["refreshed_sticky"],
        r["refreshed_boundary"],
    ]
    colors = [SLATE, AMBER, GREEN, BLUE, GREEN, CORAL, CORAL]
    x = np.arange(len(labels))
    bars = ax2.bar(x, vals, width=0.62, color=colors)
    ax2.axvline(3.5, color="#CBD5E1", linestyle=":", linewidth=1.1)
    ax2.set_xticks(x, labels)
    ax2.tick_params(axis="x", labelsize=7.1)
    ax2.set_ylim(0, 115)
    ax2.set_yticks([0, 20, 40, 60, 80, 100])
    ax2.set_ylabel("Exact match (%)")
    ax2.set_title("(b) Longest-run strings (len 11–83)", loc="left")
    style_grid(ax2, "y")
    for b, v in zip(bars, vals):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            v + 1.8,
            f"{v:.1f}",
            ha="center",
            va="bottom",
            fontsize=7.3,
            fontweight="semibold",
            color=DARK,
        )
    ax2.text(1.5, 111.0, "Fresh-student cross", ha="center", va="top", fontsize=7.4, color=MUTED)
    ax2.text(5.0, 111.0, "Refreshed model", ha="center", va="top", fontsize=7.4, color=MUTED)

    fig.text(0.02, -0.14, "Zero is direct simple-first. The dashed line uses simple-first lessons with the Gemini settings. Right panel averages six seeds.", fontsize=7.8, color=MUTED)
    return save_figure(fig, "fig4_compression_and_labels", out_dir)


def make_fig5(out_dir: Path | None = None) -> tuple[Path, Path]:
    m = metrics.maze_metrics()
    p = m["parity"]
    cov = m["cover"]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(8.0, 3.0), gridspec_kw={"width_ratios": [1.0, 1.12], "wspace": 0.30}
    )

    # Panel (a): Even vs Odd loop (n=384 each)
    p_labels = ["Off-route\nedge", "Shortcut\nedge", "Six added\nedges"]
    x1 = np.arange(len(p_labels))
    w1 = 0.35
    even = [p["off_even"] / p["n"] * 100.0, p["short_even"] / p["n"] * 100.0, p["six_even"] / p["n"] * 100.0]
    odd = [p["off_odd"] / p["n"] * 100.0, p["short_odd"] / p["n"] * 100.0, p["six_odd"] / p["n"] * 100.0]
    b1 = ax1.bar(x1 - w1 / 2, even, width=w1, color=GREEN, label="All loops even")
    b2 = ax1.bar(x1 + w1 / 2, odd, width=w1, color=CORAL, label="Odd loop present")
    for b, cnt in zip(b1, (p["off_even"], p["short_even"], p["six_even"])):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{cnt}", ha="center", va="bottom", fontsize=7.7, fontweight="semibold", color=DARK)
    for b, cnt in zip(b2, (p["off_odd"], p["short_odd"], p["six_odd"])):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{cnt}", ha="center", va="bottom", fontsize=7.7, fontweight="semibold", color=DARK)
    ax1.set_xticks(x1, p_labels)
    ax1.set_ylim(0, 114)
    ax1.set_ylabel("Exact shortest paths (%)")
    ax1.set_title("(a) Adding loops to solved trees (n = 384)", loc="left")
    style_grid(ax1, "y")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, -0.24), ncol=2, handlelength=1.1)

    # Panel (b): Frozen-weight parity-lift recovery
    c_labels = ["30 nodes\ntree + 6", "30 nodes\nring + 5", "60 nodes\ntree + 6"]
    c_keys = ["tree30_plus6", "ring30_plus5", "tree60_plus6"]
    x2 = np.arange(len(c_keys))
    w2 = 0.25
    for idx, (arm, color, label) in enumerate((("original", SLATE, "Original"), ("random", BLUE, "Random lift"), ("parity", GREEN, "Parity lift"))):
        pcts = [cov[k][arm] / cov[k]["n"] * 100.0 for k in c_keys]
        cnts = [cov[k][arm] for k in c_keys]
        bars = ax2.bar(x2 + (idx - 1) * w2, pcts, width=w2 - 0.015, color=color, label=label)
        for b, cnt in zip(bars, cnts):
            ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{cnt}", ha="center", va="bottom", fontsize=7.7, fontweight="semibold", color=DARK)
    ax2.set_xticks(x2, c_labels)
    ax2.set_ylim(0, 114)
    ax2.set_title("(b) Repair with frozen weights", loc="left")
    style_grid(ax2, "y")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.24), ncol=3, columnspacing=1.0, handlelength=1.1)
    fig.text(0.02, -0.34, "Left: 384 paired graphs per bar. Right: frozen ensemble on 256, 128 and 128 graphs, two calls each.", fontsize=7.8, color=MUTED)

    return save_figure(fig, "fig5_maze_parity_cliff", out_dir)


BUILDERS = [
    ("fig1_godel_leave_alone", make_fig1),
    ("fig2_frontier_self_revision", make_fig2),
    ("fig3_bitext_reversal", make_fig3),
    ("fig4_compression_and_labels", make_fig4),
    ("fig5_maze_parity_cliff", make_fig5),
]


def build_all(out_dir: Path | None = None) -> list[tuple[Path, Path]]:
    apply_style()
    return [fn(out_dir) for _, fn in BUILDERS]


if __name__ == "__main__":
    for png, pdf in build_all():
        print(f"wrote {png.name}, {pdf.name}")
