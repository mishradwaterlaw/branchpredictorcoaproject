"""
Chart Generation Module.

Generates a publication-ready grouped bar chart comparing 1-bit and 2-bit
branch predictor accuracy across all benchmark patterns, saved as accuracy_comparison.png.
Tailored for embedding into Word reports with a clean 5-inch width presentation.
"""

import os
import tempfile

# Route matplotlib config/cache to a temporary folder to avoid sandbox permission warnings
os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), ".matplotlib"))

import matplotlib.pyplot as plt
import numpy as np
from patterns import PATTERNS, PATTERN_DESCRIPTIONS
from simulator import run_trace


def generate_accuracy_chart(output_path: str = "accuracy_comparison.png") -> str:
    """
    Run all patterns through simulator.run_trace and generate a clean,
    publication-grade grouped bar chart.

    Design Features:
    - 5-inch Word report friendly dimensions (7.2 in x 4.2 in @ 300 DPI)
    - Clear typography, labeled axes, descriptive title, and unambiguous legend
    - Data value labels directly above bars (e.g. 85.7%)
    - Clutter-free aesthetic: subtle horizontal gridlines only, clean top/right spines
    """
    pattern_names = list(PATTERNS.keys())
    display_labels = [
        "Tight Loop\n(5 T + 1 NT)",
        "Nested Loop\n(Outer + Inner)",
        "Alternating\n(T, NT, T, NT)",
        "Realistic Workload\n(~85% Taken)",
    ]

    one_bit_accuracies = []
    two_bit_accuracies = []

    # Run simulations
    for name in pattern_names:
        outcomes = PATTERNS[name]
        _, one_acc, two_acc = run_trace(outcomes)
        one_bit_accuracies.append(one_acc)
        two_bit_accuracies.append(two_acc)

    # Set up matplotlib figure style
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Helvetica", "Arial"]
    plt.rcParams["axes.edgecolor"] = "#CCCCCC"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=300)

    x = np.arange(len(display_labels))
    bar_width = 0.35

    # Premium color palette: Cool Slate/Blue for 1-bit, Emerald/Teal for 2-bit
    color_1bit = "#3B82F6"  # Royal Blue
    color_2bit = "#10B981"  # Emerald Green

    rects1 = ax.bar(
        x - bar_width / 2,
        one_bit_accuracies,
        bar_width,
        label="1-Bit Predictor",
        color=color_1bit,
        edgecolor="#1D4ED8",
        linewidth=0.8,
        zorder=3,
    )
    rects2 = ax.bar(
        x + bar_width / 2,
        two_bit_accuracies,
        bar_width,
        label="2-Bit Saturating Counter",
        color=color_2bit,
        edgecolor="#047857",
        linewidth=0.8,
        zorder=3,
    )

    # Value labels on top of each bar
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(
                f"{height:.1f}%",
                xy=(rect.get_x() + rect.get_width() / 2, height),
                xytext=(0, 4),  # 4 points vertical offset
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
                color="#1F2937",
            )

    autolabel(rects1)
    autolabel(rects2)

    # Title and axis styling
    ax.set_title(
        "Branch Predictor Accuracy: 1-Bit vs 2-Bit Saturating Counter",
        fontsize=12,
        fontweight="bold",
        pad=16,
        color="#111827",
    )
    ax.set_ylabel("Prediction Accuracy (%)", fontsize=10, fontweight="bold", labelpad=8, color="#374151")
    ax.set_xticks(x)
    ax.set_xticklabels(display_labels, fontsize=9.5, color="#1F2937")
    ax.set_ylim(0, 105)

    # Gridlines: subtle horizontal lines only, no vertical clutter
    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.5, color="#9CA3AF", zorder=0)
    ax.set_axisbelow(True)

    # Spines: clean Word report look (remove top and right spines)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#9CA3AF")
    ax.spines["bottom"].set_color("#9CA3AF")

    # Legend styling
    ax.legend(
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#E5E7EB",
        fontsize=9.5,
        loc="upper right",
    )

    # Adjust layout to prevent clipping
    fig.tight_layout()

    # Save high-resolution chart
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    return output_path


if __name__ == "__main__":
    output_file = generate_accuracy_chart()
    print(f"Chart successfully saved to {output_file}")
