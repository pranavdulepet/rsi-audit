"""Shared academic figure style for rsi-audit."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

NAVY = "#1F3A5F"
TEAL = "#2A7B76"
BRICK = "#B84A39"
GOLD = "#C89B3C"
SLATE = "#8C96A0"
LIGHT = "#E6EAEF"
DARK = "#1E242B"

FIGURES_DIR = Path(__file__).resolve().parents[1] / "figures"


def apply_style() -> None:
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "axes.unicode_minus": True,
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "normal",
        "axes.titlepad": 8,
        "axes.labelsize": 9.5,
        "axes.labelcolor": DARK,
        "axes.edgecolor": "#4A5560",
        "axes.linewidth": 0.75,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": DARK,
        "ytick.color": DARK,
        "xtick.major.width": 0.75,
        "ytick.major.width": 0.75,
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.frameon": False,
        "legend.fontsize": 8.3,
        "grid.color": "#D4DCE3",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def style_grid(ax: plt.Axes, axis: str = "y") -> None:
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color="#D4DCE3", linestyle="--", linewidth=0.6)


def save_figure(fig: plt.Figure, name: str, out_dir: Path | None = None) -> tuple[Path, Path]:
    target = Path(out_dir) if out_dir is not None else FIGURES_DIR
    target.mkdir(parents=True, exist_ok=True)
    png_path = target / f"{name}.png"
    pdf_path = target / f"{name}.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.08)
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.08, metadata={"CreationDate": None})
    plt.close(fig)
    return png_path, pdf_path
