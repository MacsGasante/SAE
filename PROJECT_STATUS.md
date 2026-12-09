# SAE Project Status

**Repository:** SAE — SuperEnalotto Analytics Engine

Current Version:

> v0.1.0-alpha1

---

# Overall Status

| Area       | Status |
| ---------- | ------ |
| Repository | 🟡 Engineering |
| Kernel     | 🟢 Frozen |
| Analytics  | 🟢 Implemented |
| CLI        | 🟢 Implemented |
| Research   | 🟢 R4.1 implemented and benchmarked; R4.2 research design approved |

---

# Functional Milestones

| Milestone          | Status |
| ------------------ | ------ |
| M0                 | ✅ Frozen |
| M1.1 — Number      | ✅ Frozen |
| M1.2 — Combination | ✅ Frozen |
| M1.3 — Builders    | ✅ Frozen |
| M1.4 — Domain      | ✅ Frozen |
| M1.5 — Dataset     | ✅ Verified |
| M1.6 — Analytics   | ✅ Implemented |

---

# Analytics Components

| Component          | Status |
| ------------------ | ------ |
| A1 — Frequency     | ✅ Implemented |
| A2 — Delay          | ✅ Implemented |
| A3 — Probability    | ✅ Implemented |

---

# CLI Milestones

| Milestone                     | Status |
| ----------------------------- | ------ |
| C1 — Basic Commands           | ✅ Implemented |
| C2 — Import Tools             | ✅ Implemented |
| C3.1 — Reporting core         | ✅ Complete |
| C3.2 — CLI reporting          | ✅ Complete |
| C3.3 — JSON and CSV formats   | ✅ Complete |
| C3.4 — End-to-end integration | ✅ Complete |

---

# Research Milestones

| Milestone | Status |
| --------- | ------ |
| R0 — Research architecture | ✅ Complete |
| R1.1 — Experiment and execution context | ✅ Complete |
| R1.2 — Research result and provenance | ✅ Complete |
| R1.3 — Module contract and controlled execution | ✅ Complete |
| R2 — First concrete research module | ✅ Implemented |
| R3.1 — Research reporting core | ✅ Complete |
| R3.2 — Research CLI integration | ✅ Complete |
| R3.3 — End-to-end integration and validation | ✅ Complete |
| R4.1 — Historical frequencies vs null model | 🟢 Implemented; CI green; historical-data benchmark complete |
| R4.2 — Pairwise number association | 🟡 Research design approved; implementation not started |

R2 provides `MonteCarloDrawSimulation`, a seeded simulation of independent six-number draws. It requires an explicit random seed, validates its draw-count configuration, and returns an immutable result with provenance. It does not consume historical Dataset data, predict official draws, or recommend bets.

R3.1 adds a dedicated Research reporting model and text, JSON, and CSV renderers. R3.2 exposes the simulation through `sae research simulate`, with an explicit seed, configurable draw count, and the same three output formats. Research reporting remains separate from the Analytics reporting API.

R3.3 is complete: the end-to-end CLI-to-module-to-result-to-report path is covered by integration tests for reproducibility, seed/configuration provenance, frequency invariants, and CSV title preservation. The PR and post-merge CI passed.

R4.1 includes `HistoricalFrequencyNullModel`, a seeded Monte Carlo test comparing historical marginal frequencies against independent uniform six-of-90 draws. It reports the maximum absolute standardized deviation, exceedance count, finite-simulation p-value, observed frequencies, canonical Dataset fingerprint, seed, replicate count, and provenance. The CLI supports text, JSON, and CSV. The replicate count remains explicit; no default is defined.

A representative end-to-end CLI benchmark was completed on the user's historical CSV Dataset (4,314 draws), with seed 1729 and JSON output. Mean elapsed times were 2.777 s for 100 replicates, 8.740 s for 500, and 16.673 s for 1,000 (three runs each); single runs took 85.25 s for 5,000 and 165.87 s for 10,000. Maximum RSS remained between 26,328 and 26,528 KB. These measurements include startup, CSV import, fingerprinting, simulation, and report generation; they are not isolated module timings. Full conditions and caveats are documented in `specifications/research/historical-null-model.md`. PR #31 is merged and post-merge CI passed.

R4.2 is a proposed Research module for conditional pairwise number association. Its approved version 0.1 research design is in `specifications/research/pairwise-association.md` and PR #35 is merged; post-merge CI passed. The design conditions on the observed marginal frequencies, proposes a lazy 2×2 switch chain, analyzes all 4,005 unordered pairs, and requires separate reference/calibration streams plus explicit convergence and mixing diagnostics. It remains a design only: no implementation, CLI command, production sampling defaults, or inferential result exists yet. The open methodological questions must be resolved and validated before implementation is certified.

---

# Engineering Milestones

| Milestone                       | Status |
| ------------------------------- | ------ |
| E1 — Repository Consolidation   | 🟡 In Progress |
| E2 — Development Infrastructure | 🟡 In Progress |

---

# Kernel Components

| Component   | Status |
| ----------- | ------ |
| Foundation  | ✅ Frozen |
| Collections | ✅ Frozen |
| Builders    | ✅ Frozen |
| Domain      | ✅ Frozen |
| Dataset     | ✅ Verified |

---

# Quality Gates

| Gate                   | Status |
| ----------------------- | ------ |
| Ruff                   | ✅     |
| MyPy                   | ✅     |
| Pytest                 | ✅     |
| Overall Coverage ≥ 97% | ✅     |
| Kernel Coverage = 100% | ✅     |
| GitHub Actions         | ✅     |
| Documentation          | 🟢 R4.2 research design approved and R4.1 benchmark documented |

---

# Current Focus

R4.1 implementation is merged into `main`, its post-merge CI is green, and its end-to-end performance benchmark has been completed on a representative 4,314-draw historical Dataset. The measured runtime scales approximately linearly across the tested replicate counts, while maximum RSS remained around 26 MB in the observed runs. The benchmark does not justify a universal default replicate count: the CLI continues to require an explicit seed and replicate count. Kernel and Analytics contracts remain unchanged.

R4.2 research design version 0.1 is approved and merged. The next work is not immediate production implementation: first resolve the open design questions in `specifications/research/pairwise-association.md` with focused methodological prototypes and review. In particular, validate chain initialization, diagnostic coverage, conditional-null calibration, and representative-data feasibility. Until those points are addressed, the module must remain unimplemented and no inferential result may be described as reliable.

The R4.1 benchmark command output was redirected to `/dev/null`; that exercise measured execution time and memory, not the statistical result for the historical Dataset. No inference about the historical draw process is made here.

The full quality pipeline is run through `make check`. Local checks are not claimed unless actually executed.

Last update:

R4.2 — Pairwise Number Association — research design approved and merged (PR #35); implementation has not started. R4.1 implementation, CI verification, and representative historical-data performance benchmark remain complete. No universal R4.1 replicate count or R4.2 MCMC defaults have been introduced.
