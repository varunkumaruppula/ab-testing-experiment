"""
Step 2: Simulate the Experiment
--------------------------------
Generates user-level data for the checkout A/B test at the sample size
determined by the power analysis. The true effect is intentionally
heterogeneous across device type (a common real-world pattern: a UI change
often helps mobile users more than desktop users) so the analysis step has
something genuine to uncover, not just a single overall lift.

This data is synthetic, but the generating process (true effects, segment
mix, noise) is set once here and never peeked at during analysis -- exactly
mirroring how a real experiment's ground truth is unknown to the analyst.
"""
import numpy as np
import pandas as pd

np.random.seed(42)

N_PER_GROUP = 3835  # from 01_power_analysis.py

# Device mix: most checkout traffic is mobile, consistent with most e-commerce
P_MOBILE = 0.65

# True conversion rates by (group, device) -- unknown to the "analyst",
# known only here in the simulation. The treatment effect is real on mobile
# and roughly a no-op on desktop.
TRUE_RATES = {
    ("control", "mobile"):    0.095,
    ("control", "desktop"):   0.115,
    ("treatment", "mobile"):  0.125,   # +3.0pp on mobile
    ("treatment", "desktop"): 0.118,   # +0.3pp on desktop (essentially flat)
}


def simulate_group(group_name: str, n: int) -> pd.DataFrame:
    device = np.where(np.random.rand(n) < P_MOBILE, "mobile", "desktop")
    converted = np.array([
        np.random.rand() < TRUE_RATES[(group_name, d)] for d in device
    ]).astype(int)
    return pd.DataFrame({
        "user_id": [f"{group_name}_{i}" for i in range(n)],
        "group": group_name,
        "device": device,
        "converted": converted,
    })


control = simulate_group("control", N_PER_GROUP)
treatment = simulate_group("treatment", N_PER_GROUP)
experiment = pd.concat([control, treatment], ignore_index=True)
experiment = experiment.sample(frac=1, random_state=42).reset_index(drop=True)  # shuffle, like real arrival order

experiment.to_csv("experiment_data.csv", index=False)

print("=== Experiment Simulated ===")
print(f"Total users: {len(experiment):,}")
print(experiment.groupby(["group", "device"])["converted"].agg(["count", "mean"]))
print("\nSaved to experiment_data.csv")
