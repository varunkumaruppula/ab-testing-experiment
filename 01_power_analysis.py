"""
Step 1: Power Analysis
-----------------------
Before running any experiment, determine the sample size required to reliably
detect the smallest effect size worth caring about (the Minimum Detectable
Effect, or MDE). Running an underpowered test and reading too much into a
non-significant result is one of the most common mistakes in experimentation.

Scenario: an e-commerce checkout team wants to test a streamlined one-click
checkout (Treatment) against the existing multi-step checkout (Control).
"""
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

# --- Assumptions, stated up front (this is what "pre-registration" means) ---
BASELINE_CR = 0.10      # current checkout conversion rate (control)
MDE_ABS = 0.02          # smallest absolute lift worth shipping for: +2pp (10% -> 12%)
ALPHA = 0.05            # false-positive rate we're willing to accept
POWER = 0.80            # probability of detecting the effect if it's real

treatment_cr = BASELINE_CR + MDE_ABS
effect_size = proportion_effectsize(BASELINE_CR, treatment_cr)

analysis = NormalIndPower()
n_per_group = analysis.solve_power(
    effect_size=effect_size,
    alpha=ALPHA,
    power=POWER,
    ratio=1.0,
    alternative="two-sided",
)

n_per_group = int(round(n_per_group))

print("=== Power Analysis ===")
print(f"Baseline conversion rate (control):      {BASELINE_CR:.1%}")
print(f"Target conversion rate (treatment):      {treatment_cr:.1%}")
print(f"Minimum detectable effect (absolute):    {MDE_ABS:+.1%}")
print(f"Minimum detectable effect (relative):    {MDE_ABS / BASELINE_CR:+.1%}")
print(f"Significance level (alpha):              {ALPHA}")
print(f"Power (1 - beta):                        {POWER}")
print(f"Cohen's h (effect size):                 {effect_size:.4f}")
print(f"Required sample size PER GROUP:          {n_per_group:,}")
print(f"Required sample size TOTAL:               {2 * n_per_group:,}")
