"""Tests for exact and empirical finite-state mixing experiments."""

from __future__ import annotations

import pytest
from mixing_experiments import (
    empirical_state_distribution,
    empirical_tv_from_uniform,
    exact_initialization_sensitivity,
    run_chain,
    total_variation_between,
)
from switch_chain import (
    enumerate_fixed_margin_states,
    exact_transition_matrix,
    margins,
)


@pytest.fixture
def toy_space() -> tuple[tuple[tuple[int, ...], ...], ...]:
    return enumerate_fixed_margin_states(3, 3, 2, (2, 2, 2))


def test_chain_run_is_reproducible_and_accounts_for_transitions(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
) -> None:
    first = run_chain(
        toy_space[0], seed=20261209, sample_count=100, burn_in=50, thinning=2
    )
    repeated = run_chain(
        toy_space[0], seed=20261209, sample_count=100, burn_in=50, thinning=2
    )

    assert first == repeated
    assert len(first.samples) == 100
    assert first.transition_count == 250
    assert (
        first.lazy_holds
        + first.rejected_proposals
        + first.accepted_switches
        == first.transition_count
    )
    assert first.non_lazy_proposals == (
        first.rejected_proposals + first.accepted_switches
    )
    assert 0 <= first.proposal_acceptance_rate <= 1
    assert 0 <= first.switch_transition_rate <= 1
    assert first.proposal_acceptance_rate == pytest.approx(
        first.accepted_switches / first.non_lazy_proposals
    )
    assert all(margins(sample) == margins(toy_space[0]) for sample in first.samples)


def test_empirical_distribution_uses_state_space_order(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
) -> None:
    samples = (toy_space[0], toy_space[1], toy_space[0], toy_space[2])

    distribution = empirical_state_distribution(samples, toy_space)

    assert distribution == pytest.approx((0.5, 0.25, 0.25, 0, 0, 0))
    assert sum(distribution) == pytest.approx(1.0)


def test_empirical_uniform_distance_is_bounded(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
) -> None:
    samples = (toy_space[0], toy_space[1], toy_space[0], toy_space[2])

    distance = empirical_tv_from_uniform(samples, toy_space)

    assert 0 <= distance <= 1


def test_exact_initialization_sensitivity_decreases_on_toy_chain(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
) -> None:
    transition = exact_transition_matrix(toy_space)
    starts = (0, 1, 2, 3, 4, 5)

    initial_sensitivity = exact_initialization_sensitivity(
        transition, initial_indices=starts, steps=0
    )
    later_sensitivity = exact_initialization_sensitivity(
        transition, initial_indices=starts, steps=30
    )

    assert initial_sensitivity == pytest.approx(1.0)
    assert later_sensitivity < initial_sensitivity


def test_exact_initialization_sensitivity_is_zero_for_one_start(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
) -> None:
    transition = exact_transition_matrix(toy_space)

    assert (
        exact_initialization_sensitivity(transition, initial_indices=(0,), steps=10)
        == 0.0
    )


def test_distribution_distance_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="equal length"):
        total_variation_between((1.0,), (0.5, 0.5))

    with pytest.raises(ValueError, match="sum to one"):
        total_variation_between((0.2, 0.2), (0.5, 0.5))


def test_empirical_distribution_rejects_samples_outside_state_space(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
) -> None:
    with pytest.raises(ValueError, match="belong to state_space"):
        empirical_state_distribution(
            (((1, 1, 1), (0, 0, 0), (1, 1, 0)),),
            toy_space,
        )


@pytest.mark.parametrize(
    ("sample_count", "burn_in", "thinning", "message"),
    [
        (0, 0, 1, "sample_count"),
        (1, -1, 1, "burn_in"),
        (1, 0, 0, "thinning"),
    ],
)
def test_chain_run_rejects_invalid_sampling_parameters(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
    sample_count: int,
    burn_in: int,
    thinning: int,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        run_chain(
            toy_space[0],
            seed=1,
            sample_count=sample_count,
            burn_in=burn_in,
            thinning=thinning,
        )



def test_chain_runner_classifies_all_transition_outcomes(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
) -> None:
    result = run_chain(
        toy_space[0],
        seed=41027,
        sample_count=500,
        burn_in=100,
        thinning=1,
    )

    assert result.transition_count == 600
    assert (
        result.lazy_holds
        + result.rejected_proposals
        + result.accepted_switches
        == 600
    )
    assert result.lazy_holds > 0
    assert result.accepted_switches > 0



@pytest.mark.parametrize(
    ("initial_index", "seed"),
    [(0, 41027), (-1, 41028)],
)
def test_empirical_chain_distribution_is_close_to_exact_uniform(
    toy_space: tuple[tuple[tuple[int, ...], ...], ...],
    initial_index: int,
    seed: int,
) -> None:
    result = run_chain(
        toy_space[initial_index],
        seed=seed,
        burn_in=2_000,
        sample_count=30_000,
        thinning=2,
    )

    distance = empirical_tv_from_uniform(result.samples, toy_space)

    assert 0 <= distance < 0.08
