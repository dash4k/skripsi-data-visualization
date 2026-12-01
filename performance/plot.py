import os
import glob
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from utils.path import PERFORMANCE, PERFORMANCE_OUTPUTS


def compute_metrics(df):
    tp, fp, tn, fn = df["tp"], df["fp"], df["tn"], df["fn"]
    out = pd.DataFrame({"scheme": df["scheme"]})
    out["precision"] = tp / (tp + fp).replace(0, np.nan)
    out["recall"] = tp / (tp + fn).replace(0, np.nan)
    out["accuracy"] = (tp + tn) / (tp + fp + tn + fn)
    out["f1"] = 2 * out["precision"] * out["recall"] / (out["precision"] + out["recall"])
    return out.fillna(0)


def draw_confusion_matrix(ax, tp, fp, tn, fn, title):
    cm = np.array([[tn, fp],
                   [fn, tp]])
    total = cm.sum()
    labels = np.array([[f"{int(v)}\n({v / total:.0%})" for v in row] for row in cm])

    sns.heatmap(cm, annot=labels, fmt="", cmap="Blues", cbar=True,
                xticklabels=["Verified Neg", "Verified Pos"],
                yticklabels=["Actual Neg", "Actual Pos"],
                ax=ax)
    ax.set_title(title)
    ax.set_ylabel("Actual")
    ax.set_xlabel("Verified")


def draw_metrics(ax, metrics):
    metric_names = ["precision", "recall", "accuracy", "f1"]
    labels = ["Precision", "Recall", "Accuracy", "F1 Score"]
    schemes = metrics["scheme"].tolist()

    x = np.arange(len(schemes))
    width = 0.2

    for i, (m, label) in enumerate(zip(metric_names, labels)):
        offset = (i - 1.5) * width
        bars = ax.bar(x + offset, metrics[m], width, label=label)
        ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=8)

    ax.set_xticks(x)
    ax.set_xticklabels(schemes)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Score")
    ax.legend(loc="lower left")
    ax.grid(axis="y", alpha=0.3)


csv_files = glob.glob(str(PERFORMANCE))
if not csv_files:
    raise FileNotFoundError("No results_*.csv file found")
csv_path = max(csv_files, key=os.path.getmtime)
print(f"Loading {csv_path}")

df = pd.read_csv(csv_path)
os.makedirs(str(PERFORMANCE_OUTPUTS), exist_ok=True)

metrics = compute_metrics(df)
print(metrics.round(4).to_string(index=False))

n = len(df)

fig_cm, axes = plt.subplots(1, n, figsize=(5 * n, 4), squeeze=False)
for ax, (_, row) in zip(axes[0], df.iterrows()):
    draw_confusion_matrix(ax, row["tp"], row["fp"], row["tn"], row["fn"],
                          row["scheme"])
fig_cm.tight_layout()
fig_cm.savefig(f"{PERFORMANCE_OUTPUTS}/confusion_matrix_all.png", dpi=300)

fig_m, ax_m = plt.subplots(figsize=(max(8, 2.5 * n), 5))
draw_metrics(ax_m, metrics)
fig_m.tight_layout()
fig_m.savefig(f"{PERFORMANCE_OUTPUTS}/metrics_all.png", dpi=300)

plt.show()