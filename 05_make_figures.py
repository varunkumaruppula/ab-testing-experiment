import json
import numpy as np
import matplotlib.pyplot as plt

# ---- Figure 1: the peeking problem ----
with open("peeking_results.json") as f:
    peek = json.load(f)

fig, ax = plt.subplots(figsize=(6, 4.5))
labels = ["Naive peeking\n(20 looks)", "Fixed-horizon\n(1 look)"]
values = [peek["naive_fpr"] * 100, peek["fixed_horizon_fpr"] * 100]
colors = ["#C0392B", "#1B7A43"]
bars = ax.bar(labels, values, color=colors, width=0.5)
ax.axhline(peek["alpha"] * 100, color="gray", linestyle="--", linewidth=1.2, label="Nominal alpha (5%)")
for bar, v in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, v + 0.8, f"{v:.1f}%", ha="center", fontweight="bold")
ax.set_ylabel("False-positive rate (%)")
ax.set_title("False-Positive Rate Under No True Effect\n(2,000 simulated A/A tests)")
ax.set_ylim(0, max(values) + 8)
ax.legend()
plt.tight_layout()
plt.savefig("figures/peeking_problem.png", dpi=150)
plt.close()

# ---- Figure 2: conversion rates with CI, overall + segments ----
with open("final_analysis_results.json") as f:
    results = json.load(f)

fig, axes = plt.subplots(1, len(results), figsize=(4 * len(results), 4.5), sharey=True)
for ax, r in zip(axes, results):
    cr = [r["control_cr"] * 100, r["treatment_cr"] * 100]
    bars = ax.bar(["Control", "Treatment"], cr, color=["#5B7FA6", "#E07B39"], width=0.55)
    for bar, v in zip(bars, cr):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.3, f"{v:.1f}%", ha="center", fontweight="bold")
    sig = "significant" if r["p_value"] < 0.05 else "not significant"
    ax.set_title(f"{r['label']}\n(p={r['p_value']:.3f}, {sig})", fontsize=10)
    ax.set_ylabel("Conversion rate (%)")
fig.suptitle("Checkout Conversion Rate: Control vs. Treatment", fontweight="bold")
plt.tight_layout()
plt.savefig("figures/conversion_results.png", dpi=150)
plt.close()

print("Saved figures/peeking_problem.png and figures/conversion_results.png")
