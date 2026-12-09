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
- checks of symmetry, stochastic row sums, positive self-loops, and connectivity.

The exhaustive enumerator and transition-matrix builder are for tiny test matrices only.
Their combinatorial cost makes them unsuitable for the historical Dataset.

## Run

From the repository root:

```bash
pytest research/prototypes/r4_2_switch_chain/test_switch_chain.py -q
```

No new runtime dependency is introduced. This prototype does not implement burn-in,
multiple-chain initialization, convergence diagnostics, pairwise statistics, or p-values.
Passing its tests validates only the finite-state transition mechanics on the tested
toy spaces; it does not establish mixing on the historical Dataset.
