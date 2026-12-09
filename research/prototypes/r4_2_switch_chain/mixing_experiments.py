"""Finite-state mixing experiments for the standalone R4.2 prototype.

These helpers are intended for tiny enumerated spaces. They are not suitable
for the historical Dataset's state space.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from switch_chain import (
    BinaryMatrix,
    TransitionOutcome,
    distribution_after_steps,
    margins,
    random_step_with_outcome,
    total_variation_from_uniform,
    validate_matrix,
)


@dataclass(frozen=True, slots=True)
class ChainRun:
    """Reproducible chain output and basic transition accounting."""

    samples: tuple[BinaryMatrix, ...]
    transition_count: int
    lazy_holds: int
    rejected_proposals: int
    accepted_switches: int

    @property
    def non_lazy_proposals(self) -> int:
        """Number of proposals that reached the switch validity check."""
        return self.rejected_proposals + self.accepted_switches

    @property
    def proposal_acceptance_rate(self) -> float:
        """Accepted switches divided by non-lazy proposals."""
        if self.non_lazy_proposals == 0:
            return 0.0
        return self.accepted_switches / self.non_lazy_proposals

    @property
    def switch_transition_rate(self) -> float:
        """Fraction of all transitions that changed the state by a switch."""
        if self.transition_count == 0:
            return 0.0
        return self.accepted_switches / self.transition_count


def run_chain(
    initial_state: BinaryMatrix,
    *,
    seed: int,
    sample_count: int,
    burn_in: int,
    thinning: int,
) -> ChainRun:
    """Run a seeded chain and retain post-burn-in samples at a fixed interval.

    Each retained sample is recorded after exactly thinning transitions.
    The proposal acceptance rate excludes lazy holds and uses only proposals
    checked against the 2×2 switch condition. The switch transition rate uses
    all transitions, including lazy holds, as its denominator.
    """
    validate_matrix(initial_state)
    if type(seed) is not int:
        raise ValueError("seed must be an integer.")
    if type(sample_count) is not int or sample_count < 1:
        raise ValueError("sample_count must be a positive integer.")
    if type(burn_in) is not int or burn_in < 0:
        raise ValueError("burn_in must be a non-negative integer.")
    if type(thinning) is not int or thinning < 1:
        raise ValueError("thinning must be a positive integer.")

    generator = random.Random(seed)
    state = initial_state
    lazy_holds = 0
    rejected_proposals = 0
    accepted_switches = 0
    samples: list[BinaryMatrix] = []

    for _ in range(burn_in):
        state, outcome = random_step_with_outcome(state, generator)
        lazy_holds += outcome is TransitionOutcome.LAZY_HOLD
        rejected_proposals += outcome is TransitionOutcome.REJECTED_PROPOSAL
        accepted_switches += outcome is TransitionOutcome.ACCEPTED_SWITCH

    for _ in range(sample_count):
        for _ in range(thinning):
            state, outcome = random_step_with_outcome(state, generator)
            lazy_holds += outcome is TransitionOutcome.LAZY_HOLD
            rejected_proposals += outcome is TransitionOutcome.REJECTED_PROPOSAL
            accepted_switches += outcome is TransitionOutcome.ACCEPTED_SWITCH
        samples.append(state)

    transition_count = burn_in + sample_count * thinning
    if lazy_holds + rejected_proposals + accepted_switches != transition_count:
        raise AssertionError("transition accounting is inconsistent.")
    if margins(state) != margins(initial_state):
        raise AssertionError("chain changed fixed margins.")

    return ChainRun(
        samples=tuple(samples),
        transition_count=transition_count,
        lazy_holds=lazy_holds,
        rejected_proposals=rejected_proposals,
        accepted_switches=accepted_switches,
    )


def empirical_state_distribution(
    samples: tuple[BinaryMatrix, ...],
    state_space: tuple[BinaryMatrix, ...],
) -> tuple[float, ...]:
    """Estimate state probabilities in the exact state's supplied order."""
    if not samples:
        raise ValueError("samples must not be empty.")
    if not state_space or len(set(state_space)) != len(state_space):
        raise ValueError("state_space must be non-empty and contain unique states.")

    expected_shape = validate_matrix(state_space[0])
    expected_margins = margins(state_space[0])
    if any(
        validate_matrix(state) != expected_shape or margins(state) != expected_margins
        for state in state_space
    ):
        raise ValueError(
            "state_space must contain states with identical shape and margins."
        )

    state_indices = {state: index for index, state in enumerate(state_space)}
    counts = [0] * len(state_space)
    for sample in samples:
        if sample not in state_indices:
            raise ValueError("every sample must belong to state_space.")
        counts[state_indices[sample]] += 1

    sample_total = len(samples)
    return tuple(count / sample_total for count in counts)


def total_variation_between(
    left: tuple[float, ...],
    right: tuple[float, ...],
) -> float:
    """Return total-variation distance between two discrete distributions."""
    if not left or len(left) != len(right):
        raise ValueError("distributions must be non-empty and have equal length.")
    for distribution in (left, right):
        if any(value < 0 for value in distribution):
            raise ValueError("probabilities must be non-negative.")
        if abs(sum(distribution) - 1.0) > 1e-12:
            raise ValueError("probabilities must sum to one.")
    return 0.5 * sum(abs(a - b) for a, b in zip(left, right, strict=True))


def empirical_tv_from_uniform(
    samples: tuple[BinaryMatrix, ...],
    state_space: tuple[BinaryMatrix, ...],
) -> float:
    """Compare empirical occupancy with the uniform law on a tiny state space."""
    distribution = empirical_state_distribution(samples, state_space)
    return total_variation_from_uniform(distribution)


def exact_initialization_sensitivity(
    transition: tuple[tuple[float, ...], ...],
    *,
    initial_indices: tuple[int, ...],
    steps: int,
) -> float:
    """Return the largest exact TV distance between chains from given starts."""
    if not initial_indices:
        raise ValueError("initial_indices must not be empty.")
    if len(set(initial_indices)) != len(initial_indices):
        raise ValueError("initial_indices must be distinct.")

    distributions = tuple(
        distribution_after_steps(
            transition,
            initial_index=initial_index,
            steps=steps,
        )
        for initial_index in initial_indices
    )
    return max(
        (
            total_variation_between(distributions[left], distributions[right])
            for left in range(len(distributions))
            for right in range(left + 1, len(distributions))
        ),
        default=0.0,
    )


__all__ = [
    "ChainRun",
    "empirical_state_distribution",
    "empirical_tv_from_uniform",
    "exact_initialization_sensitivity",
    "run_chain",
    "total_variation_between",
]
