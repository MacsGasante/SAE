# R4.2 switch-chain prototype

This directory contains an **exploratory, standalone prototype** for validating the
2×2 switch kernel described in
`specifications/research/pairwise-association.md`.

It is deliberately outside `src/sae`: it is not production code and is not imported
by the SAE package.

## Scope

- immutable tuple-based binary matrices;
- deterministic single-step randomization using an injected `random.Random`;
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
The L1 profile distance is descriptive and is only compared when column margins match.

This prototype still does not implement burn-in selection, convergence diagnostics,
effective sample size, reference/calibration streams, or p-values. Passing its tests
validates only the tested mechanics on toy spaces; it does not establish mixing on the
historical Dataset.

## Finite-state mixing experiments

The mixing_experiments.py module adds deterministic chain runs for tiny
enumerated spaces. It records a fixed number of post-burn-in samples, with an
explicit thinning interval, and reports the fraction of all transitions that
changed the state. The denominator includes lazy holds and rejected proposals.

The module also compares empirical state occupancy with the exact uniform law
and measures the maximum pairwise total-variation distance between exact chain
distributions started from different states. The latter is a deterministic
sensitivity diagnostic for a finite toy kernel.

These quantities answer different questions:

- exact convergence describes the transition kernel without Monte Carlo noise;
- empirical occupancy includes finite-run error and autocorrelation;
- agreement on a tiny space does not establish adequate mixing on the historical
  fixed-margin space.

Run both prototype test modules from the repository root:

```bash
pytest research/prototypes/r4_2_switch_chain -q
```
