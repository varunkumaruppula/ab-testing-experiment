"""
Step 4: Final Analysis (run once, at the pre-registered sample size)
-----------------------------------------------------------------------
This is the analysis that should actually inform the ship/no-ship decision:
one test, run at the sample size determined in step 1 -- not a string of
daily peeks. Reports the overall effect, a confidence interval on both the
absolute and relative lift, and a segment breakdown to check whether the
effect is consistent across device types or concentrated in one of them.
"""
import numpy as np
import pandas as pd
from scipy.stats import norm

df = pd.read_csv("experiment_data.csv")


def analyze(sub: pd.DataFrame, label: str, alpha: float = 0.05):
    control = sub[sub.group == "control"]
    treatment = sub[sub.group == "treatment"]

    n_c, n_t = len(control), len(treatment)
    x_c, x_t = control.converted.sum(), treatment.converted.sum()
    p_c, p_t = x_c / n_c, x_t / n_t

    diff = p_t - p_c
    se_diff = np.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    z_crit = norm.ppf(1 - alpha / 2)
    ci_low, ci_high = diff - z_crit * se_diff, diff + z_crit * se_diff

    p_pool = (x_c + x_t) / (n_c + n_t)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1 / n_c + 1 / n_t))
    z = diff / se_pool
    p_value = 2 * (1 - norm.cdf(abs(z)))

    relative_lift = diff / p_c
    rel_se = se_diff / p_c  # delta-method approximation, fine for this lift size
    rel_ci_low, rel_ci_high = relative_lift - z_crit * rel_se, relative_lift + z_crit * rel_se

    print(f"\n--- {label} (n_control={n_c:,}, n_treatment={n_t:,}) ---")
    print(f"Control conversion:   {p_c:.2%}")
    print(f"Treatment conversion: {p_t:.2%}")
    print(f"Absolute lift:        {diff:+.2%}  (95% CI: [{ci_low:+.2%}, {ci_high:+.2%}])")
    print(f"Relative lift:        {relative_lift:+.1%}  (95% CI: [{rel_ci_low:+.1%}, {rel_ci_high:+.1%}])")
    print(f"p-value:               {p_value:.4f}  {'(significant at alpha=0.05)' if p_value < alpha else '(not significant)'}")
    return {"label": label, "n_control": n_c, "n_treatment": n_t, "control_cr": p_c,
            "treatment_cr": p_t, "abs_lift": diff, "abs_ci": [ci_low, ci_high],
            "rel_lift": relative_lift, "p_value": p_value}


results = []
results.append(analyze(df, "Overall"))
for device in ["mobile", "desktop"]:
    results.append(analyze(df[df.device == device], f"Segment: {device}"))

import json
with open("final_analysis_results.json", "w") as f:
    json.dump(results, f, indent=2)
