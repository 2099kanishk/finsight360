"""
FinSight360 - SHAP Waterfall Visualization Engine
Generates high-resolution explainability plots with minimal warm beige/brown/black aesthetic.
Author: FinSight360 Team (GL Bajaj IT / AKTU)
"""

import os
mpl_dir = os.path.abspath("finsight360/static/.matplotlib")
os.makedirs(mpl_dir, exist_ok=True)
os.environ["MPLCONFIGDIR"] = mpl_dir

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from typing import List, Dict, Any

class ExplainabilityVisualizer:
    def __init__(self, output_dir: str = "finsight360/static"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_shap_waterfall_chart(self, case_id: str, base_score: float, final_score: float, shap_factors: List[Dict[str, Any]]) -> str:
        """
        Creates an elegant, publication-grade horizontal waterfall plot showing feature attribution.
        Uses warm beige/cream background, rich espresso text, warm brown for positive and muted terracotta for negative.
        """
        fig_path = os.path.join(self.output_dir, f"{case_id}_shap_waterfall.png")

        # Color Palette - Strict Editorial Minimalist Warm Neutral
        bg_color = "#FAF8F5"       # Warm ivory / cream
        card_bg = "#F3EFE6"        # Sand / soft beige
        text_primary = "#231F1C"   # Deep espresso black
        text_muted = "#6B655E"     # Warm taupe grey
        border_color = "#DDD5C7"   # Warm bone border
        pos_bar_color = "#8A542C"  # Rich warm cognac brown
        neg_bar_color = "#9E382F"  # Muted terracotta brick
        total_bar_color = "#2A1D16"# Dark walnut espresso

        # Prepare data in reverse order for horizontal top-down display
        labels = [f["feature"] for f in reversed(shap_factors)]
        values = [f["contribution"] for f in reversed(shap_factors)]
        types = [f["type"] for f in reversed(shap_factors)]

        fig, ax = plt.subplots(figsize=(10, 5.5), facecolor=bg_color)
        ax.set_facecolor(card_bg)

        y_positions = list(range(len(labels)))
        bar_colors = [pos_bar_color if val >= 0 else neg_bar_color for val in values]

        bars = ax.barh(y_positions, values, color=bar_colors, height=0.55, edgecolor=border_color, linewidth=0.8)

        # Draw central baseline line
        ax.axvline(0, color=text_primary, linewidth=1.2, linestyle="-", alpha=0.8)

        # Value annotations
        for bar, val in zip(bars, values):
            width = bar.get_width()
            y_pos = bar.get_y() + bar.get_height() / 2.0
            sign = "+" if val > 0 else ""
            txt_label = f" {sign}{val:.1f} pts "

            if val >= 0:
                ax.text(width + 0.3, y_pos, txt_label, va="center", ha="left",
                        fontsize=9.5, fontweight="semibold", color=text_primary)
            else:
                ax.text(width - 0.3, y_pos, txt_label, va="center", ha="right",
                        fontsize=9.5, fontweight="semibold", color=text_primary)

        # Styling
        ax.set_yticks(y_positions)
        ax.set_yticklabels(labels, fontsize=10, fontweight="medium", color=text_primary)
        ax.set_xlabel("SHAP Contribution Points (Deviation from Base Risk Score = 52.0)",
                      fontsize=10, fontweight="medium", color=text_muted, labelpad=10)

        # Titles
        fig.suptitle("FinSight360 - SHAP Explainability Waterfall",
                     fontsize=13, fontweight="bold", color=text_primary, y=0.98)
        ax.set_title(f"Baseline Score: {base_score:.1f}  →  Final Calculated Score: {final_score:.1f} / 100",
                     fontsize=10.5, fontstyle="italic", color=text_muted, pad=10)

        # Spines & Grid
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color(border_color)
        ax.spines['bottom'].set_color(border_color)
        ax.grid(axis='x', color=border_color, linestyle='--', linewidth=0.6, alpha=0.7)

        # Adjust limits
        min_val = min(values) if values else -10
        max_val = max(values) if values else 10
        ax.set_xlim(min(min_val * 1.3, -5), max(max_val * 1.3, 5))

        plt.tight_layout()
        plt.savefig(fig_path, dpi=200, facecolor=bg_color, edgecolor="none", bbox_inches="tight")
        plt.close()

        return fig_path
