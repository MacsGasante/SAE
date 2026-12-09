# R4.2 — Pairwise Number Association

Version: 0.1

Status: Proposed research design; not implemented

---

## Research question

Conditional on the observed marginal frequency of each main number, are pairwise co-occurrence counts in the supplied historical Dataset compatible with a uniform random assignment of numbers to draws subject to the observed margins?

The study concerns association beyond marginal frequencies. It does not identify causal relationships, predict future draws, or recommend bets.

## Scope

- Include all six main numbers in every included draw.
- Exclude Jolly and Superstar.
- Initially use the complete supplied Dataset; any future date-window selection must be explicit and recorded.
- Analyze all unordered pairs from 1 through 90: C(90, 2) = 4,005.
- Do not select pairs after inspecting their observed co-occurrence counts.

## Conditional null model

Represent the Dataset as a binary matrix X with N rows and 90 columns:

X[r, i] = 1 when number i occurs in draw r, and 0 otherwise.

The admissible state space consists of all binary N × 90 matrices satisfying:

1. Every row sum is exactly 6.
2. Every column sum equals the corresponding observed historical marginal frequency.
3. All entries are binary.

The null distribution is uniform over this finite set of labeled binary matrices with the specified row and column margins. Draw rows remain labeled by their Dataset positions. Under independent uniform six-of-ninety draws, conditional on the column totals, all such matrices have equal probability.

This conditional model isolates pairwise structure from the observed marginal frequencies. It does not test whether those marginal frequencies themselves are compatible with the uniform six-of-ninety model; that is the distinct R4.1 question.

## Markov-chain randomization

Use a binary 2×2 switch (also called a bipartite-graph edge swap).

For each proposal:

1. Select two distinct rows uniformly from the N rows.
2. Select two distinct columns uniformly from the 90 number columns.
3. Inspect the resulting 2×2 submatrix.
4. If it is one of the checkerboard patterns [[1, 0], [0, 1]] or [[0, 1], [1, 0]], replace it with the other checkerboard pattern.
5. Otherwise leave the state unchanged.

Use a lazy transition kernel: with probability 1/2 retain the current state; otherwise perform the proposal above. This explicit self-loop makes the chain aperiodic. The proposal and its reverse have equal probability, so the transition kernel is symmetric and the uniform distribution on the connected state space is stationary.

The 2-switch chain on binary matrices with fixed row and column sums is connected; the implementation must nevertheless include focused tests and a documented reference for this property. The implementation must not claim that a finite run has mixed merely because the stationary distribution is known.

Every accepted switch preserves both selected row sums and selected column sums. All other margins are unchanged. Invalid proposals are self-transitions.

### Chain initialization and sampling

- The observed incidence matrix is a valid initial state.
- Run multiple chains with independently derived deterministic seeds.
- Use distinct, valid initial states where practical; document how they are obtained and avoid presenting a long run from the observed state as proof of over-dispersion.
- Make burn-in, retained-sample count, thinning interval, number of chains, and seed explicit configuration.
- Record attempted proposals, accepted switches, acceptance rate, chain identity, and sampling configuration.
- Do not treat thinned observations as independent. Thinning is a storage/diagnostic choice, not a substitute for mixing assessment.
- Do not define operational defaults until pilot experiments establish feasible and defensible settings.

The exact random-number generator and deterministic seed-derivation scheme must be specified in the implementation design before coding. Reproducibility is required within the declared software/runtime contract; bit-for-bit reproducibility across arbitrary Python versions is not assumed unless explicitly guaranteed.

## Pairwise statistics

For each unordered pair (i, j), calculate the observed co-occurrence count:

C[i,j] = sum over rows r of X[r,i] * X[r,j].

There are 4,005 pair counts.

Use a reference sample from the conditional null chain(s) to estimate each pair's null mean mu[i,j] and standard deviation sigma[i,j]. For non-degenerate pairs:

Z[i,j] = (C_observed[i,j] - mu[i,j]) / sigma[i,j].

If sigma[i,j] is zero in the reference sample, the pair is not standardizable from that sample. It must not be silently assigned a finite Z score. The implementation must distinguish structurally invariant pairs from pairs whose variance estimate is unresolved due to insufficient sampling. Unresolved pairs block an inferential result until addressed.

The pre-specified global statistic is:

T_observed = max over all non-degenerate pairs (i,j) of abs(Z[i,j]).

No post-hoc pair selection is permitted. The report may list the most extreme pairs descriptively, but must clearly distinguish descriptive rankings from individually calibrated tests. This design does not provide pair-specific adjusted p-values.

## Separation of estimation and calibration

Use separate MCMC sample streams for:

1. Reference estimation of pairwise null means and standard deviations.
2. Calibration of the global maximum statistic.

Freeze the reference estimates before evaluating calibration samples. For each calibration state, compute all pairwise Z scores using those frozen estimates and then compute T_simulated with the same definition used for T_observed.

For B calibration samples and R values satisfying T_simulated >= T_observed, report:

p_hat = (R + 1) / (B + 1).

Equality counts as an exceedance. Report B, R, the seed, reference-sample configuration, calibration-sample configuration, and p_hat. Describe p_hat as an approximate MCMC Monte Carlo estimate, not an exact probability.

Because MCMC samples are serially dependent and the observed matrix is not automatically exchangeable with a finite collection of post-burn-in chain states, the expression above must not be described as an exact finite-simulation randomization test. Its inferential interpretation is conditional on adequate convergence and mixing. The implementation design must explain how multiple chains, diagnostics, and calibration uncertainty are handled. If the diagnostics fail, no inferential p-value is to be presented as reliable.

## Convergence and mixing assessment

Marginal invariants and stationarity are necessary but not sufficient for trustworthy inference.

The implementation must retain chain-level diagnostic traces for at least:

- the global maximum statistic T;
- selected pre-specified pairwise co-occurrence counts, including low-, middle-, and high-frequency marginal strata where feasible;
- acceptance rate and switch count;
- additional summaries justified during implementation review.

Use multiple-chain diagnostics, including rank-normalized split R-hat and effective sample size (ESS), where applicable. Initial quantitative acceptance targets are:

- rank-normalized split R-hat <= 1.01 for the global statistic and every pre-specified diagnostic summary;
- bulk ESS >= 400 and tail ESS >= 400 for those summaries;
- no unresolved trend or material chain separation in trace/rank plots;
- stability of the observed global statistic's calibrated tail probability under longer runs and alternative valid initial states.

These are operational diagnostics, not mathematical proof of convergence. They do not establish that every one of the 4,005 pair-count coordinates has mixed. The implementation review must assess whether the diagnostic set is sufficiently representative; if it is not, expand it. If a target is not met, increase sampling or report the analysis as inconclusive. Do not silently relax thresholds to obtain a result.

The reference and calibration streams must each pass the applicable diagnostics. The calibration stream must also have enough effective tail information to support the reported precision. The nominal number of retained states must not be presented as the effective number of independent samples.

A sensitivity study must compare results across:
- longer burn-in and longer retained runs;
- more than one valid initial state per chain set;
- alternative deterministic seeds;
- reasonable thinning choices, without treating thinning as a convergence fix.

A failed or unavailable diagnostic blocks a reliable inferential conclusion. Reports may provide descriptive observed counts, but must label inferential output unavailable or inconclusive.

## Validation requirements

### Matrix and transition invariants

- Input Dataset is non-empty and every draw has exactly six distinct main numbers in 1..90.
- Incidence matrix dimensions are N × 90 and entries are only 0 or 1.
- Every initial and generated state has row sums exactly 6.
- Every generated state has column sums exactly equal to the observed marginal frequencies.
- A valid switch changes exactly four cells and preserves all margins.
- An invalid proposal and lazy step leave the state unchanged.
- The transition probability is symmetric; focused tests cover forward/reverse proposals.
- Tiny state spaces with known admissible matrices are used to test reachability and transition behavior.

### Statistical and simulation validation

- Pair counts cover exactly the 4,005 unordered pairs.
- Pair-count matrix is symmetric, with a zero diagonal.
- The sum of all pairwise co-occurrence counts equals N * C(6,2) = 15N.
- Reference estimates and standardization handle zero-variance and unresolved pairs explicitly.
- The global statistic uses the same frozen reference estimates for observed and calibration states.
- The p-value calculation follows the stated +1 formula and counts ties as exceedances.
- Identical Dataset, software version, configuration, and seed reproduce semantic results.
- Synthetic conditional-null datasets are used to assess calibration and empirical Type I error over repeated experiments; acceptance tolerances and simulation counts must be justified and documented before implementation is certified.
- Tests cover invalid types and configurations; booleans are not accepted as integers.
- No result is labeled reliable when convergence diagnostics fail.

## Configuration and provenance

All stochastic and sampling controls must be explicit and validated, including:

- random seed;
- number of chains;
- burn-in proposals per chain;
- reference retained-sample count;
- calibration retained-sample count;
- thinning interval;
- diagnostic sampling/summary configuration.

No universal defaults are defined in this design. Configuration names and whether counts refer to proposals, retained states, or effective samples must be unambiguous.

Provenance must include:
- module ID and version;
- canonical Dataset fingerprint using the established R4.1 fingerprint contract;
- all configuration values;
- seed and deterministic chain seed derivation;
- per-chain attempted/accepted switch counts and acceptance rates;
- reference and calibration sample counts;
- convergence diagnostics and their thresholds;
- unresolved/degenerate pair counts;
- observed global statistic, exceedance count, and approximate p-value when diagnostics pass.

## Reporting and interpretation

The module is a Research-layer experiment. It may consume Kernel Dataset APIs and public Analytics APIs where appropriate, but must not modify Kernel or Analytics contracts.

Output must distinguish:
- observed pairwise counts;
- null reference estimates;
- global test statistic;
- MCMC diagnostics;
- inferential status (reliable under stated diagnostics, or inconclusive);
- limitations.

A small approximate p-value is evidence of pairwise structure inconsistent with the specified conditional null model, subject to MCMC validity. It is not proof of manipulation, a causal explanation, or evidence that any pair is more likely in a future draw. A non-small p-value is not proof that the null model is true.

The implementation must use the existing Research result, provenance, and reporting boundaries. The CLI interface is proposed as:

`sae research pairwise-test <csv> --seed <integer> ... [--format text|json|csv]`

The complete option names and output schema must be fixed in the implementation design after pilot benchmarking. The existing R4.1 module and CLI contract remain unchanged.

## Performance and feasibility

The 4,005 pair coordinates and potentially long MCMC runs make performance a first-class design constraint.

Before committing to production defaults or implementation acceptance:
- benchmark switch proposals per second on small and representative matrices;
- benchmark pairwise-statistic computation separately from chain execution;
- measure memory and end-to-end CLI runtime;
- assess scaling with Dataset size and chain/sample configuration;
- record diagnostic overhead;
- benchmark on the representative historical Dataset used for R4.1.

Do not infer an appropriate chain length from R4.1 timings: R4.1 uses independent complete-draw simulation and is not an MCMC benchmark.

## Acceptance criteria

1. The conditional state space and null hypothesis are precisely defined.
2. The switch kernel preserves all row and column margins and has a justified uniform stationary distribution.
3. Connectivity, aperiodicity, and symmetry are documented and tested at the appropriate level.
4. Chain diagnostics and quantitative acceptance targets are implemented; failed diagnostics block reliable inference.
5. Reference estimation and calibration use separate sample streams and frozen standardization parameters.
6. Synthetic conditional-null experiments assess calibration and empirical Type I error.
7. Reproducibility, invariants, provenance, and invalid-configuration behavior are covered by tests.
8. Reporting clearly separates descriptive observations from conditional inferential claims.
9. Runtime and memory are benchmarked on representative data.
10. Kernel and Analytics contracts remain unchanged; R4.1 behavior remains unchanged.

## Open design questions before implementation

- Which validated method will produce sufficiently dispersed initial states without assuming convergence?
- Which pre-specified pairwise summaries best diagnose mixing across the 4,005 coordinates?
- What minimum effective tail information is needed for the intended p-value precision?
- What synthetic calibration experiment and acceptance tolerance are computationally feasible?
- Does the proposed MCMC approach remain feasible for the representative Dataset, or is an alternative exact/approximate conditional sampler needed?

These questions must be resolved through focused prototypes and review before the module is treated as statistically reliable.
