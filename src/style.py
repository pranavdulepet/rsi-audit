"""Shared figure style for rsi-audit."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

BLUE = "#2563EB"
GREEN = "#10B981"
CORAL = "#EF4444"
AMBER = "#F59E0B"
VIOLET = "#7C3AED"
SLATE = "#94A3B8"
LIGHT = "#E2E8F0"
DARK = "#0F172A"
MUTED = "#475569"

FIGURES_DIR = Path(__file__).resolve().parents[1] / "figures"


def apply_style() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Geist", "Inter", "Avenir Next", "Helvetica Neue", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "axes.unicode_minus": True,
        "font.size": 9.3,
        "axes.titlesize": 10.4,
        "axes.titleweight": "semibold",
        "axes.titlepad": 9,
        "axes.titlecolor": DARK,
        "axes.labelsize": 9.0,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.85,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": DARK,
        "ytick.color": DARK,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "xtick.labelsize": 8.4,
        "ytick.labelsize": 8.4,
        "legend.frameon": False,
        "legend.fontsize": 8.3,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.65,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def style_grid(ax: plt.Axes, axis: str = "y") -> None:
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color="#E2E8F0", linestyle="--", linewidth=0.65)


def save_figure(fig: plt.Figure, name: str, out_dir: Path | None = None) -> tuple[Path, Path]:
    target = Path(out_dir) if out_dir is not None else FIGURES_DIR
    target.mkdir(parents=True, exist_ok=True)
    png_path = target / f"{name}.png"
    pdf_path = target / f"{name}.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.09)
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.09, metadata={"CreationDate": None})
    plt.close(fig)
    return png_path, pdf_path
