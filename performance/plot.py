import os
import glob
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from utils.path import PERFORMANCE, PERFORMANCE_OUTPUTS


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


csv_files = glob.glob(str(PERFORMANCE))
if not csv_files:
    raise FileNotFoundError("No results_*.csv file found")
csv_path = max(csv_files, key=os.path.getmtime)
print(f"Loading {csv_path}")

df = pd.read_csv(csv_path)
os.makedirs(str(PERFORMANCE_OUTPUTS), exist_ok=True)

for _, row in df.iterrows():
    scenario = row["scenario"]
    fig, ax = plt.subplots(figsize=(5, 4))
    draw_confusion_matrix(ax, row["tp"], row["fp"], row["tn"], row["fn"],
                          f"Confusion Matrix - {scenario}")
    fig.tight_layout()
    fig.savefig(f"{PERFORMANCE_OUTPUTS}/confusion_matrix_{scenario}.png", dpi=300)
    plt.close(fig)

n = len(df)
fig, axes = plt.subplots(1, n, figsize=(5 * n, 4), squeeze=False)
for ax, (_, row) in zip(axes[0], df.iterrows()):
    draw_confusion_matrix(ax, row["tp"], row["fp"], row["tn"], row["fn"],
                          row["scenario"])
fig.suptitle("Confusion Matrices by Scenario")
fig.tight_layout()
fig.savefig(f"{PERFORMANCE_OUTPUTS}/confusion_matrix_all.png", dpi=300)
plt.show()