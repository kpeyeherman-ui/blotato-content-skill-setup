from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLORS = ["#2563eb", "#ea580c", "#6b7280"]


def new(title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.25)
    return fig, ax


def save(fig, module_file):
    fig.tight_layout()
    fig.savefig(Path(module_file).parent / "chart.png", dpi=130)
    plt.close(fig)
