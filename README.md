# Checkout Conversion A/B Test: Power Analysis, Peeking Bias, and Segment Effects

A self-contained experimentation project demonstrating end-to-end A/B test
design and analysis: power analysis to size the experiment, simulation of
realistic experiment data with a heterogeneous treatment effect, a
quantified demonstration of why naive "peeking" inflates false positives,
and a final, correctly-run analysis with confidence intervals and segment
breakdown.

## Scenario

An e-commerce checkout team wants to test a streamlined one-click checkout
(**Treatment**) against the existing multi-step checkout (**Control**).

## Pipeline

| Stage | Script | What it does |
|---|---|---|
| 1 | `01_power_analysis.py` | Computes required sample size for a +2pp MDE (10% → 12%), alpha=0.05, power=0.80 → **3,835 users/group** |
| 2 | `02_simulate_experiment.py` | Simulates user-level outcomes at that sample size, with a true effect concentrated in mobile traffic |
| 3 | `03_peeking_problem.py` | Simulates 2,000 A/A tests (zero true effect) to quantify the false-positive inflation from checking significance daily instead of waiting for the pre-registered sample size |
| 4 | `04_final_analysis.py` | The one correct, pre-registered analysis: overall lift + per-device segment breakdown, with confidence intervals |
| 5 | `05_make_figures.py` | Generates the two summary charts below |

## Key Finding #1 — The Peeking Problem

Checking a test for significance every day and stopping at the first
`p < 0.05` is one of the most common mistakes in experimentation. Simulating
2,000 **A/A tests** (both arms generated from the *same* true rate, so any
"win" is by definition a false positive) shows the size of the problem:

| Method | False-positive rate (should be 5%) |
|---|---|
| Naive peeking (20 looks, stop at first significant result) | **25.9%** |
| Fixed-horizon (one test, at the pre-registered sample size) | **5.1%** |

**Peeking inflated the false-positive rate to ~5x the nominal level.** This
is why the final analysis (stage 4) is run exactly once, at the sample size
fixed in stage 1 — not as a running daily check.

![Peeking problem](figures/peeking_problem.png)

## Key Finding #2 — The Real Effect, and Where It Lives

Running the correct, single, pre-registered analysis on the full sample:

| Segment | Control CR | Treatment CR | Absolute lift (95% CI) | Relative lift | p-value |
|---|---|---|---|---|---|
| **Overall** | 10.51% | 12.78% | +2.27pp [+0.83, +3.70] | +21.6% | 0.0020 |
| Mobile | 10.13% | 12.66% | +2.53pp [+0.77, +4.29] | +25.0% | 0.0048 |
| Desktop | 11.21% | 13.01% | +1.80pp [-0.69, +4.28] | +16.0% | 0.1558 |

![Conversion results](figures/conversion_results.png)

The overall effect is real and statistically significant. The segment
breakdown matters: the effect is clearly significant on mobile (where most
checkout traffic happens) but **not** statistically significant on desktop
on its own — the desktop confidence interval crosses zero. This doesn't mean
there's no effect on desktop; it means the desktop segment alone doesn't have
enough sample size to distinguish a real +1.8pp effect from noise. That's an
honest, common outcome in segment-level analysis, and exactly the kind of
distinction that matters before a team decides whether to ship a change
platform-wide vs. mobile-only.

## Why this project exists

Most "A/B testing" portfolio pieces show a single t-test on a clean dataset.
The two failure modes that actually matter in practice — running an
underpowered test, and peeking until you see what you want — are usually
left out. This project builds the whole pipeline (size it → run it → analyze
it once, correctly) and quantifies the cost of skipping the first and last
steps.

## Stack

Python, NumPy, pandas, SciPy (hypothesis testing), statsmodels (power
analysis), Matplotlib.
