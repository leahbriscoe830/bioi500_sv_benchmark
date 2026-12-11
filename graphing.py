import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import os

# Read results
df = pd.read_csv("benchmark_complexity.csv")

# Extract dataset names
df["dataset_size"] = df["input"].str.extract(r"_(\d+)pct").astype(int)

# Tool order
tools = ["delly", "tiddit", "manta", "lumpy"]

# Dataset sizes
dataset_sizes = sorted(df["dataset_size"].unique())

# Set bar positions
x = np.arange(len(dataset_sizes))
width = 0.2

# Organize data
def get_values(metric, tool):
    values = []

    for size in dataset_sizes:
        result = df[
            (df["tool"].str.lower() == tool) &
            (df["dataset_size"] == size)
        ][metric]

        # Average if multiple runs exist
        values.append(result.mean() if not result.empty else np.nan)

    return values


# GRAPH 1: RUNTIME 

fig, ax = plt.subplots(figsize=(10, 6))

for i, tool in enumerate(tools):
    values = get_values("runtime_seconds", tool)

    values = [value/60 for value in values] #convert to minutes for plotting clarity

    bar = ax.bar(
        # Spaces for visual clarity
        x + (i - 1.5) * width,
        values,
        width,
        label=tool.capitalize()
    )

    ax.bar_label(bar, fmt="%.1f", padding=3)

ax.set_xlabel("BAM Subsample Size (%)")
ax.set_ylabel("Runtime (minutes)")
ax.set_title("SV Caller Runtime Comparison")
ax.set_xticks(x)
ax.set_xticklabels([f"{size}%" for size in dataset_sizes])

ax.set_yscale("linear")
ax.legend(title="SV Caller")
ax.grid(axis="y", linestyle="--", alpha=0.4)

plt.tight_layout()
#save to results
plt.savefig("results/runtime_comparison.png", dpi=300)
plt.show()


# GRAPH 2: PEAK MEMORY 

fig, ax = plt.subplots(figsize=(10, 6))

for i, tool in enumerate(tools):
    values = get_values("peak_memory_mb", tool)

    bar = ax.bar(
        x + (i - 1.5) * width,
        values,
        width,
        label=tool.capitalize()
    )

    ax.bar_label(bar, fmt="%.1f", padding=3)

ax.set_xlabel("BAM Subsample Size (%)")
ax.set_ylabel("Peak Memory (MB)")
ax.set_title("SV Caller Peak Memory Comparison")
ax.set_xticks(x)
ax.set_xticklabels([f"{size}%" for size in dataset_sizes])

ax.set_yscale("linear")
ax.legend(title="SV Caller")
ax.grid(axis="y", linestyle="--", alpha=0.4)

plt.tight_layout()
#save to results
plt.savefig("results/memory_comparison.png", dpi=300)
plt.show()


# GRAPH 3-5: COMPARING PRECISION, RECALL, AND F1

# Read results for truvari
df1 = pd.read_csv("benchmark_accuracy.csv")

df1[['Tool', 'Percentage']] = df1['input'].str.split('_', expand = True)

# Set ordering
percentages = ["25pct", "50pct", "75pct", "100pct"]
tools = ["delly", "lumpy", "manta", "tiddit"]

# Metrics to plot
metrics = ["precision", "recall", "f1"]

colors = ["tab:blue", "tab:red", "tab:green", "tab:orange"]

# Create one 2x2 figure for each metric
for metric in metrics:
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    axes = axes.flatten()
    # Use the same y-axis scale across all four subplots
    ymax = df1[metric].max() * 1.15

    for i, percentage in enumerate(percentages):
        ax = axes[i]
        subset = df1[df1["Percentage"] == percentage]
        values = [
            subset[subset["Tool"] == tool][metric].values[0]
            for tool in tools]
        bars = ax.bar(tools, values, color=colors)
        ax.set_title(f"{percentage}")
        ax.set_ylabel(metric)
        ax.set_ylim(0, ymax)
        ax.bar_label(bars, fmt="%.3f", padding=3)
        ax.grid(axis="y", linestyle="--", alpha=0.4)

    fig.suptitle(f"{metric.capitalize()} Comparison Across SV Callers",fontsize=16)

    plt.tight_layout()
    plt.show()
    plt.savefig(os.path.join("results",f"{metric}.png"), dpi=300)


# GRAPH 6: INDEL PRECISION, RECALL, AND F1

df2 = pd.read_csv("benchmark_indel.csv")

tools = ["delly", "lumpy", "manta", "tiddit"]
metrics = ["precision", "recall", "f1"]

colors = ["steelblue", "darkorange"]

fig, axes = plt.subplots(3, 1, figsize=(11, 12))#, layout="constrained")

for i, metric in enumerate(metrics):

    ax = axes[i]

    for j, variant in enumerate(["DEL", "INS"]):

        values = []

        for tool in tools:
            subset = df2[
                (df2["tool"].str.startswith(tool)) &
                (df2["variant"] == variant)
            ]

            values.append(subset[metric].iloc[0])

        positions = [
            x + (j - 0.5) * 0.35
            for x in range(len(tools))
        ]

        bars = ax.bar(
            positions,
            values,
            width=0.35,
            color=colors[j]
        )

        ax.bar_label(bars, fmt="%.3f", padding=3)

    ax.set_title(metric.capitalize())
    ax.set_ylabel("Score")
    ax.set_xticks(range(len(tools)))
    ax.set_xticklabels([t.upper() for t in tools])
    ax.set_ylim(0, 1)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

fig.legend(
    title="Variant",
    handles=[
        Patch(color="steelblue", label="Deletion (DEL)"),
        Patch(color="darkorange", label="Insertion (INS)")
    ],
    loc="upper right",
    bbox_to_anchor=(0.66, 0.95),
    ncol=2
)

fig.suptitle(
    "Structural Variant Caller Performance: DEL vs. INS",
    fontsize=16
)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.show()
plt.savefig("results/indel_comparison.png", dpi=300)
