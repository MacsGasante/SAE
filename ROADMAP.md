# SAE Roadmap

This document describes the long-term evolution of the project.

---

# Functional Roadmap

## Kernel

- M1.1 Number ✅
- M1.2 Combination ✅
- M1.3 Builders ✅
- M1.4 Domain ✅
- M1.5 Dataset ✅
- M1.6 Analytics ✅

---

## Analytics

- A1 Frequency Engine ✅
- A2 Delay Engine ✅
- A3 Probability Engine ✅

---

## CLI

- C1 Basic Commands ✅
- C2 Import Tools ✅
- C3 Reporting
  - C3.1 Reporting core ✅
  - C3.2 CLI reporting ✅
  - C3.3 JSON and CSV output formats ✅
  - C3.4 End-to-end integration and validation ✅

---

## Research

### R0 — Research Architecture ✅

- Establish Research as an application-level consumer of Kernel/Dataset and Analytics.
- Define module boundaries, experiment reproducibility, and evidence interpretation.
- Keep Research results distinct from Analytics results.

### R1 — Research Core

- R1.1 Experiment identity, immutable configuration, and execution context ✅
- R1.2 Immutable ResearchResult and provenance ✅
- R1.3 ResearchModule protocol and controlled execution ✅

### R2 — First Concrete Research Module

- Seeded Monte Carlo simulation of independent six-number draws ✅
- Explicit configuration, seed handling, immutable result payload, and provenance ✅
- Reproducibility and input/configuration validation tests ✅

### R3 — Research Reporting and CLI ✅

- R3.1 Research reporting model and text/JSON/CSV renderers ✅
- R3.2 Research CLI integration ✅
- R3.3 End-to-end integration, validation, and documentation ✅
  - Verified reproducibility and provenance through the CLI-to-report pipeline.
  - Added end-to-end assertions for result invariants and seed/configuration provenance.
  - Preserved the report title in CSV and aligned project documentation.
- Research reporting remains separate from Analytics reporting.
- `sae research simulate` exposes the seeded Monte Carlo module with explicit seed, configurable draw count, and text/JSON/CSV output.

### R4 — Advanced Research (active)

- **R4.1 — Historical Frequencies vs Theoretical Null Model: complete (implementation, CI, and representative-data performance benchmark).**
  - Compares historical marginal frequencies with independent uniform six-of-90 draws using the pre-specified maximum absolute standardized-deviation statistic.
  - Estimates the null distribution through seeded complete-draw simulations and reports the finite-simulation Monte Carlo p-value.
  - Records the canonical Dataset fingerprint, seed, replicate count, and Research provenance.
  - CLI: `sae research historical-test <csv> --seed <integer> --replicate-count <positive integer> [--format text|json|csv]`.
  - End-to-end benchmark on a 4,314-draw historical Dataset: 2.777 s mean for 100 replicates, 8.740 s mean for 500, 16.673 s mean for 1,000 (three runs each); 85.25 s for 5,000 and 165.87 s for 10,000 (one run each). Maximum RSS remained approximately 26 MB.
  - Benchmark includes CLI startup, CSV import, fingerprinting, simulation, and report generation; it is not an isolated module benchmark. Full details and caveats are in `specifications/research/historical-null-model.md`.
  - The replicate count remains explicit. The benchmark does not define a universal default.
- **R4.2 — Pairwise Number Association: research design approved; implementation not started.**
  - Defines a conditional null model over binary draw-by-number matrices with fixed row sums (six numbers per draw) and fixed column sums (observed marginal frequencies).
  - Proposes a lazy 2×2 switch Markov chain, pairwise co-occurrence statistics across all 4,005 pairs, separate reference and calibration streams, and explicit MCMC convergence/mixing diagnostics.
  - The design is documented in `specifications/research/pairwise-association.md`.
  - Before implementation, resolve the open design questions through focused prototypes: dispersed chain initialization, representative diagnostics, calibration/Type I error validation, tail precision, and feasibility on the representative historical Dataset.
  - No production defaults or inferential claims are approved until the sampling method, diagnostics, and calibration are validated.
- Implementation must not modify Kernel or Analytics contracts.
- Research outputs must not be framed as predictions or betting recommendations.
---

# Engineering Roadmap

## E1

Repository Consolidation

## E2

Development Infrastructure

- GitHub Actions ✅
- Coverage ✅
- Pre-commit ✅
- Release Automation

## E3

Repository Automation

- Metadata generation
- Documentation generation
- Dashboard
- Badges
