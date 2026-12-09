# R4.2 switch-chain prototype

This directory contains an **exploratory, standalone prototype** for validating the
2×2 switch kernel described in
`specifications/research/pairwise-association.md`.

It is deliberately outside `src/sae`: it is not production code and is not imported
by the SAE package.

## Scope

- immutable tuple-based binary matrices;
- deterministic single-step randomization using an injected `random.Random`;
- explicit classification of lazy holds, rejected proposals, and accepted switches;
- exact enumeration of tiny fixed-margin state spaces;
- exact transition-matrix construction for tiny spaces;
- checks of symmetry, stochastic row sums, positive self-loops, and connectivity;
- reproducible perturbations from a base matrix using explicit seeds;
- Hamming distance and pairwise co-occurrence profile distances;
- generation of dispersed initial states with an explicit minimum-distance rule.

The exhaustive enumerator and transition-matrix builder are for tiny test matrices only.
Their combinatorial cost makes them unsuitable for the historical Dataset.

## Run

From the repository root:

```bash
pytest research/prototypes/r4_2_switch_chain/test_switch_chain.py -q
```

No new runtime dependency is introduced. The initial-state generator replays each seed independently from the same base matrix.
It verifies a requested Hamming-distance floor between the base and generated states
and between generated states. These are deterministic perturbations, not independent
samples from the uniform fixed-margin distribution and not evidence of stationarity.

Pairwise co-occurrence counts are returned in lexicographic unordered-column-pair order.
The L1 profile distance is descriptive and is only compared when both row and column
margins match.

For tiny enumerated spaces, the exact transition matrix can propagate a point-mass
initial distribution. Total-variation distance from the exact uniform stationary
distribution provides a finite-state mixing diagnostic without Monte Carlo noise.
This calculation is intentionally limited to toy spaces.

The chain runner reports lazy holds, rejected proposals, and accepted switches
separately. Its proposal acceptance rate excludes lazy holds; its switch transition
rate uses all transitions as the denominator.

This prototype still does not implement burn-in selection, convergence diagnostics,
effective sample size, reference/calibration streams, or p-values. Passing its tests
validates only the tested mechanics on toy spaces; it does not establish mixing on the
historical Dataset.


## Empirical toy-chain experiments

The prototype exposes one reproducible single-chain runner in
`mixing_experiments.py`, with explicit burn-in proposal count, retained sample
count, thinning interval, and seed. It returns retained matrices and separate
counts for lazy holds, rejected proposals, and accepted switches. The proposal
acceptance rate excludes lazy holds; the switch transition rate includes them
in its denominator.

For enumerated toy spaces, retained samples can be mapped to an empirical
state distribution and compared with the exact uniform stationary distribution
using total-variation distance. Tests exercise reproducibility, margin
preservation, two different starting states, and a coarse fixed-seed
distributional tolerance.

These toy experiments are implementation checks, not a general convergence
guarantee. Their sample-size and distance thresholds are test fixtures, not
recommended production settings. They say nothing conclusive about mixing on
the 4,314-draw historical matrix or whether diagnostics cover all 4,005 pairs.
