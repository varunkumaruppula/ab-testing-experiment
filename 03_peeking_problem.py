"""
Step 3: The Peeking Problem (the pitfall this project is built around)
------------------------------------------------------------------------
A common mistake: checking a test for statistical significance every day
and stopping as soon as p < 0.05, instead of waiting for the pre-registered
sample size from the power analysis. This inflates the false-positive rate
far above the nominal 5% alpha -- because you're effectively running many
hypothesis tests and taking the best (smallest) p-value across all of them.

This script proves the size of that inflation under the NULL hypothesis
(zero true effect, by construction) so there's no ambiguity about cause:
any "significant" result here is a false positive, by design.

Method: simulate many independent A/A tests (control vs. control, same
true rate) up to the full pre-registered sample size, checking the p-value
at 20 evenly spaced "looks" during accumulation. Compare:
  (a) naive peeking: stop and declare a "win" at the first look where p < 0.05
  (b) fixed-horizon: only test once, at the final pre-registered sample size
"""
import numpy as np
from scipy.stats import norm

np.random.seed(7)

TRUE_RATE = 0.10          # same rate in both arms -- there is NO real effect
N_FINAL_PER_GROUP = 3835  # the pre-registered sample size from step 1
N_LOOKS = 20              # how often a naive analyst checks the dashboard
N_SIMULATIONS = 2000      # number of independent simulated A/A tests
ALPHA = 0.05

look_points = np.linspace(N_FINAL_PER_GROUP / N_LOOKS, N_FINAL_PER_GROUP, N_LOOKS).astype(int)


def two_proportion_p_value(conv_a, n_a, conv_b, n_b):
    p_a, p_b = conv_a / n_a, conv_b / n_b
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    if se == 0:
        return 1.0
    z = (p_a - p_b) / se
    return 2 * (1 - norm.cdf(abs(z)))


naive_false_positives = 0
fixed_horizon_false_positives = 0

for _ in range(N_SIMULATIONS):
    a_outcomes = np.random.rand(N_FINAL_PER_GROUP) < TRUE_RATE
    b_outcomes = np.random.rand(N_FINAL_PER_GROUP) < TRUE_RATE

    # (a) naive peeking: check at every look point, stop at first p < alpha
    stopped_significant = False
    for n in look_points:
        p_val = two_proportion_p_value(a_outcomes[:n].sum(), n, b_outcomes[:n].sum(), n)
        if p_val < ALPHA:
            stopped_significant = True
            break
    if stopped_significant:
        naive_false_positives += 1

    # (b) fixed-horizon: test exactly once, at the pre-registered n
    p_val_final = two_proportion_p_value(
        a_outcomes.sum(), N_FINAL_PER_GROUP, b_outcomes.sum(), N_FINAL_PER_GROUP
    )
    if p_val_final < ALPHA:
        fixed_horizon_false_positives += 1

naive_fpr = naive_false_positives / N_SIMULATIONS
fixed_fpr = fixed_horizon_false_positives / N_SIMULATIONS

print("=== The Peeking Problem ===")
print(f"True effect: NONE (both arms generated from the same {TRUE_RATE:.0%} rate)")
print(f"Nominal false-positive rate (alpha):              {ALPHA:.1%}")
print(f"Naive peeking ({N_LOOKS} looks, stop at first p<0.05): {naive_fpr:.1%} false-positive rate")
print(f"Fixed-horizon (one test, pre-registered n):        {fixed_fpr:.1%} false-positive rate")
print(f"\nInflation factor from peeking: {naive_fpr / ALPHA:.1f}x the nominal rate")

import json
with open("peeking_results.json", "w") as f:
    json.dump({
        "n_looks": N_LOOKS, "n_simulations": N_SIMULATIONS,
        "naive_fpr": naive_fpr, "fixed_horizon_fpr": fixed_fpr, "alpha": ALPHA,
    }, f, indent=2)
