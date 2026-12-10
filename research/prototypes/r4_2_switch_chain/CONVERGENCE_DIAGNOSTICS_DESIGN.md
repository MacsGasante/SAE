# R4.2 convergence diagnostics — implementation design

**Status:** Prototype design; not production code.  
**Scope:** Standalone diagnostics for scalar time series extracted from one or more fixed-margin switch chains.

## 1. Goals and non-goals

This design specifies diagnostics for assessing whether multiple switch-chain runs provide sufficiently consistent exploration for the R4.2 pairwise-association experiment.

The diagnostics are evidence about sampled chains, not a proof that a Markov chain has reached stationarity. Passing thresholds must never be reported as proof of convergence.

The implementation remains under `research/prototypes/r4_2_switch_chain/`. It must not be imported by `src/sae`, and it must not introduce a runtime dependency into SAE.

## 2. Input contract

A diagnostic input is a rectangular collection:

- at least four chains;
- equal retained draw count in every chain;
- finite real-valued scalar draws only;
- at least four draws per original chain;
- no implicit truncation, burn-in removal, or thinning inside diagnostic functions.

Each chain is split into its first and last halves. If its length is odd, the central draw is discarded. The resulting split chains are treated as separate chains for the split diagnostics.

Input validation rejects booleans, non-numeric values, NaN, infinity, ragged chains, too few chains, and insufficient draws. A constant pooled series is not assigned a passing diagnostic: the result is undefined and must be represented explicitly as such by the caller.

## 3. Rank-normalized split R-hat

For the split chains:

1. Pool all draws and assign average ranks to ties.
2. Transform ranks to normal scores using Blom's offset:
   `Phi^-1((rank - 3/8) / (S - 1/4))`.
3. Compute classical split R-hat on those rank-normalized values.
4. Compute the pooled median of the original split draws; fold each draw as its absolute deviation from that median.
5. Rank-normalize the folded values with the same procedure and compute folded split R-hat.
6. Report the maximum of rank-normalized and folded split R-hat.

The implementation must not silently return 1.0 for a constant input. Undefined zero-within-chain-variance cases must be distinguished from finite estimates.

Initial operational threshold remains **R-hat <= 1.01**. This is a screening threshold, not a convergence guarantee.

## 4. Bulk and tail ESS

### Bulk ESS

Bulk ESS is computed from the rank-normalized split draws. It is not the ESS of the raw arithmetic mean; it is a rank-based measure of central exploration.

### Tail ESS

Tail ESS is the minimum of two ESS estimates:

- ESS of the indicator for draws at or below the pooled 5th percentile;
- ESS of the indicator for draws at or above the pooled 95th percentile.

Quantile ties are retained according to the indicator definition; no random tie-breaking is allowed.

### Autocorrelation estimator

Use the multi-chain variance decomposition and Geyer's initial-positive / initial-monotone sequence approach to estimate integrated autocorrelation time. The implementation must document the exact autocovariance normalization, lag-pair construction, truncation rule, and any finite-sample upper bound.

Do not substitute a single-chain ESS formula or simply multiply sample count by an acceptance rate.

Initial operational threshold remains **bulk ESS >= 400** and **tail ESS >= 400**, applied to each pre-specified diagnostic series. These are operational thresholds, not guarantees of convergence.

## 5. R4.2 diagnostic series

The pre-specified series are:

1. each of the 4,005 unordered pairwise co-occurrence counts;
2. the global maximum standardized statistic T, where applicable to the calibration stream.

Acceptance rate, switch-transition rate, and transition outcome counts are operational sampler diagnostics. They are reported per chain but are not substitutes for R-hat or ESS on the scientific summaries.

Reference and calibration streams are assessed separately. Reference estimates must be frozen before calibration results are evaluated.

## 6. Constant and unresolved series

A zero empirical variance is not sufficient evidence that a pair is structurally invariant.

The caller must distinguish:

- **structurally invariant:** invariance established from the fixed-margin state space or a valid mathematical constraint;
- **empirically constant:** no variation observed in the retained samples;
- **unresolved:** the available run cannot establish whether variation exists or estimate it reliably.

Empirically constant and unresolved pair series must not be treated as successfully diagnosed. Unless structural invariance is established independently, they block inferential readiness.

## 7. Performance and memory

The historical experiment has 4,005 pair series. The implementation must not retain duplicate copies of all raw and transformed series unnecessarily.

Before selecting an autocovariance implementation, benchmark the cost for representative chain and draw counts. A straightforward quadratic autocovariance loop is acceptable only for tiny correctness fixtures; it must not be assumed suitable for the historical workload.

No third-party package is added to SAE's runtime dependencies. Any optional numerical acceleration must be isolated behind a clearly documented research-only extra or adapter and must have parity tests against a simple reference implementation on small inputs.

## 8. Validation strategy

Tests must cover:

- rank normalization with ties and monotone-transform invariance;
- split behavior for even and odd chain lengths;
- R-hat near one for compatible independent stationary chains;
- elevated R-hat for shifted chains, within-chain trends, and scale differences;
- rejection of malformed, non-finite, boolean, too-short, and constant inputs;
- ESS reduction under positive autocorrelation;
- tail ESS sensitivity to poor exploration of either tail;
- deterministic outputs;
- parity against independently generated reference values from a trusted implementation or published worked examples;
- numerical edge cases and explicit undefined-result handling.

Toy finite-state switch-chain experiments should be used to test diagnostic behavior. They do not establish that the 4,314-draw historical chain mixes adequately.

## 9. Implementation sequence

1. Implement validation, splitting, average ranks, and rank normalization.
2. Implement split R-hat and folded rank-normalized split R-hat.
3. Implement and independently validate the multi-chain ESS estimator.
4. Add bulk and tail ESS.
5. Add multi-chain orchestration and diagnostic result models.
6. Integrate the 4,005 pair summaries and global T only after the scalar diagnostics pass their validation suite.

## 10. Method references

- Vehtari, Gelman, Simpson, Carpenter, and Bürkner (2021), *Rank-normalization, folding, and localization: An improved R-hat for assessing convergence of MCMC*, Bayesian Analysis 16(2), 667–718. https://doi.org/10.1214/20-BA1221
- Stan Reference Manual, section on posterior analysis and convergence diagnostics: https://mc-stan.org/docs/reference-manual/analysis.html

