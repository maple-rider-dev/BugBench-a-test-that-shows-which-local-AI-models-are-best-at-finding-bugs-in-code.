"""Draw the result charts as SVG, once for light and once for dark pages."""

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

THEMES = {
    "light": {"surface": "#ffffff", "ink": "#191919", "muted": "#666666",
              "colors": ["#257de0", "#f47230", "#00b894", "#f2a600"]},
    "dark": {"surface": "#191919", "ink": "#efefef", "muted": "#9c9c9c",
             "colors": ["#338ced", "#e76624", "#00a888", "#d28e05"]},
}
GROUPS = ["Correct", "Wrong line or false alarm", "Missed bug", "Invalid or timeout"]
GROUP_OF = {"caught": 0, "passed": 0, "wrong_location": 1, "false_alarm": 1,
            "missed": 2, "invalid": 3, "timeout": 3}
SYMBOLS = ["✓", "✗", "–", "!"]
LABEL_INK = ["#ffffff", "#ffffff", "#ffffff", "#0b0b0b"]

plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "svg.hashsalt": "bugbench"})


def group_counts(outcomes, samples):
    counts = [0] * len(GROUPS)
    for sample in samples:
        counts[GROUP_OF[outcomes[sample]]] += 1
    return counts


def legend(figure, theme):
    handles = [Patch(color=color, label=f"{symbol}  {name}")
               for color, name, symbol in zip(theme["colors"], GROUPS, SYMBOLS)]
    figure.legend(handles=handles, loc="lower center", ncols=4, frameon=False,
                  labelcolor=theme["muted"], fontsize=10, handlelength=1, handleheight=1)


def save(figure, theme, path):
    figure.savefig(path, facecolor=theme["surface"], metadata={"Date": None})
    plt.close(figure)


def draw_outcomes(models, answers, theme, path):
    """Stacked bars: outcomes on buggy samples and on clean samples."""
    panels = [("buggy samples", [s for s in answers if answers[s]["has_bug"]]),
              ("clean samples", [s for s in answers if not answers[s]["has_bug"]])]
    figure, axes = plt.subplots(1, 2, sharey=True, figsize=(10, 1.7 + 0.5 * len(models)),
                                width_ratios=[2, 1])
    for axis, (title, samples) in zip(axes, panels):
        for row, model in enumerate(models):
            left = 0
            for index, count in enumerate(group_counts(model["outcomes"], samples)):
                if count:
                    axis.barh(row, count, left=left, height=0.5, color=theme["colors"][index],
                              edgecolor=theme["surface"], linewidth=2)
                    axis.text(left + count / 2, row, str(count), ha="center", va="center",
                              color=LABEL_INK[index], fontsize=10, fontweight="bold")
                left += count
        axis.set_title(f"{len(samples)} {title}", loc="left", color=theme["ink"], fontsize=12)
        axis.set_xlim(0, len(samples))
        axis.set_xticks([])
        axis.spines[:].set_visible(False)
        axis.set_facecolor(theme["surface"])
        axis.tick_params(length=0, labelcolor=theme["ink"], labelsize=11)
    axes[0].set_yticks(range(len(models)), [m["model"] for m in models])
    axes[0].invert_yaxis()
    legend(figure, theme)
    figure.tight_layout(rect=(0, 0.1, 1, 1))
    save(figure, theme, path)


def draw_grid(models, answers, theme, path):
    """One cell per model and sample, buggy samples first."""
    samples = sorted(answers, key=lambda s: (not answers[s]["has_bug"], s))
    buggy = sum(answers[s]["has_bug"] for s in samples)
    gap = 0.6
    places = [i + (gap if i >= buggy else 0) for i in range(len(samples))]
    figure, axis = plt.subplots(figsize=(10, 1.7 + 0.36 * len(models)))
    for row, model in enumerate(models):
        for x, sample in zip(places, samples):
            index = GROUP_OF[model["outcomes"][sample]]
            axis.add_patch(Rectangle((x + 0.04, row + 0.04), 0.92, 0.92, linewidth=0,
                                     color=theme["colors"][index]))
            axis.text(x + 0.5, row + 0.5, SYMBOLS[index], ha="center", va="center",
                      color=LABEL_INK[index], fontsize=9, fontfamily="DejaVu Sans")
    axis.set_xlim(0, len(samples) + gap)
    axis.set_ylim(len(models), 0)
    axis.set_yticks([r + 0.5 for r in range(len(models))], [m["model"] for m in models])
    axis.set_xticks([x + 0.5 for x in places], [s[1:] for s in samples])
    axis.text(0, -0.25, "Buggy samples", color=theme["ink"], fontsize=11)
    axis.text(buggy + gap, -0.25, "Clean samples", color=theme["ink"], fontsize=11)
    axis.tick_params(length=0, labelcolor=theme["muted"], labelsize=9)
    axis.tick_params(axis="y", labelcolor=theme["ink"], labelsize=10)
    axis.spines[:].set_visible(False)
    axis.set_facecolor(theme["surface"])
    legend(figure, theme)
    figure.tight_layout(rect=(0, 0.1, 1, 0.97))
    save(figure, theme, path)


def draw_all(models, answers, folder):
    for name, theme in THEMES.items():
        draw_outcomes(models, answers, theme, folder / f"outcomes-{name}.svg")
        draw_grid(models, answers, theme, folder / f"grid-{name}.svg")
