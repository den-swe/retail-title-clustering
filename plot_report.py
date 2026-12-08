"""Render the README overview from saved clustering results."""
import json
from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
report = json.loads((root / "reports/report.json").read_text())
groups = sorted(report["groups"].items(), key=lambda item: int(item[0]))
fig, ax = plt.subplots(figsize=(10.8, 5.3), facecolor="#f5f8fc")
fig.subplots_adjust(left=.17, right=.49, top=.71, bottom=.20)
ink, muted = "#152840", "#48627b"
fig.text(.075, .89, "Product title clusters", fontsize=24, weight="bold", color=ink)
fig.text(.075, .82, f'UCI Online Retail  /  {report["titles"]} titles, {len(groups)} groups',
         fontsize=11, color=muted)
counts = [len(titles) for _, titles in groups]
y = list(range(len(groups)))
ax.barh(y, counts, color="#b68027", height=.5)
ax.set(yticks=y, yticklabels=[f"Cluster {int(group) + 1}" for group, _ in groups],
       xlabel="Number of titles", xlim=(0, max(counts) * 1.20))
ax.invert_yaxis()
ax.set_facecolor("#f5f8fc")
ax.set_axisbelow(True)
ax.grid(axis="x", color="#dce6f1")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="both", colors=muted, length=0)
fig.text(.55, .74, "Example title from each cluster", fontsize=11, weight="bold", color=ink)
for i, ((_, titles), count) in enumerate(zip(groups, counts)):
    ax.text(count + max(counts) * .023, i, str(count), va="center", color=ink, weight="bold")
    example = sorted(titles)[len(titles) // 2]
    _, vertical = fig.transFigure.inverted().transform(ax.transData.transform((0, i)))
    fig.text(.55, vertical, textwrap.shorten(example, width=52, placeholder="…"),
             va="center", fontsize=10, color=ink)
fig.text(.075, .075, "The low silhouette score indicates weak separation. See the CSV for all cluster members.",
         fontsize=10, color=muted)
fig.savefig(root / "reports/overview.png", dpi=150)
