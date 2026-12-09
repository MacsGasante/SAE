"""Tests for the standalone R4.2 switch-chain prototype."""

from __future__ import annotations

import random

import pytest
from switch_chain import (
    enumerate_fixed_margin_states,
    exact_transition_matrix,
    margins,
    random_step,
    switch_at,
    transition_diagnostics,
)


@pytest.fixture
def checkerboard_matrix() -> tuple[tuple[int, ...], ...]:
    return (
        (1, 0, 0, 1),
        (0, 1, 1, 0),
        (1, 0, 1, 0),
        (0, 1, 0, 1),
    )


def test_valid_switch_changes_four_cells_and_preserves_margins(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    switched, accepted = switch_at(checkerboard_matrix, 0, 1, 0, 1)

    assert accepted is True
    assert switched != checkerboard_matrix
    assert margins(switched) == margins(checkerboard_matrix)
    assert (
        sum(
            left != right
            for old_row, new_row in zip(checkerboard_matrix, switched, strict=True)
            for left, right in zip(old_row, new_row, strict=True)
        )
        == 4
    )


def test_reverse_switch_restores_original_matrix(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    switched, accepted = switch_at(checkerboard_matrix, 0, 1, 0, 1)
    restored, reverse_accepted = switch_at(switched, 0, 1, 0, 1)

    assert accepted is True
    assert reverse_accepted is True
    assert restored == checkerboard_matrix


def test_non_checkerboard_proposal_is_self_transition(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    unchanged, accepted = switch_at(checkerboard_matrix, 0, 2, 0, 1)

    assert accepted is False
    assert unchanged is checkerboard_matrix


def test_random_steps_preserve_all_margins(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    generator = random.Random(1729)
    expected_margins = margins(checkerboard_matrix)
    state = checkerboard_matrix

    for _ in range(10_000):
        state, _ = random_step(state, generator)
        assert margins(state) == expected_margins


@pytest.mark.parametrize(
    ("row_count", "column_count", "row_sum", "column_sums", "expected_count"),
    [
        (3, 3, 2, (2, 2, 2), 6),
        (4, 4, 2, (2, 2, 2, 2), 90),
        (3, 4, 2, (2, 1, 2, 1), 15),
        (4, 3, 1, (2, 1, 1), 12),
    ],
)
def test_exact_toy_state_spaces_are_connected_and_have_symmetric_kernels(
    row_count: int,
    column_count: int,
    row_sum: int,
    column_sums: tuple[int, ...],
    expected_count: int,
) -> None:
    states = enumerate_fixed_margin_states(
        row_count, column_count, row_sum, column_sums
    )
    transition = exact_transition_matrix(states)
    diagnostics = transition_diagnostics(transition)

    assert len(states) == expected_count
    assert diagnostics["row_sum_error"] < 1e-12
    assert diagnostics["symmetry_error"] < 1e-12
    assert diagnostics["minimum_diagonal"] > 0
    assert diagnostics["connected"] is True


def test_enumerator_rejects_incompatible_margins() -> None:
    with pytest.raises(ValueError, match="incompatible"):
        enumerate_fixed_margin_states(3, 3, 2, (1, 1, 1))


def test_matrix_rejects_boolean_entries() -> None:
    with pytest.raises(ValueError, match="integer 0 or 1"):
        margins(((True, 0), (0, 1)))  # type: ignore[arg-type]


def test_hamming_distance_counts_cell_differences() -> None:
    left = ((1, 0), (0, 1))
    right = ((0, 1), (1, 0))

    from switch_chain import hamming_distance

    assert hamming_distance(left, right) == 4


def test_pairwise_cooccurrence_counts_have_expected_order() -> None:
    from switch_chain import pairwise_cooccurrence_counts

    matrix = ((1, 1, 0), (1, 0, 1), (0, 1, 1))
    assert pairwise_cooccurrence_counts(matrix) == (1, 1, 1)


def test_pairwise_profile_distance_compares_matrices_with_same_margins() -> None:
    from switch_chain import pairwise_cooccurrence_l1_distance

    left = (
        (1, 1, 0, 0),
        (0, 0, 1, 1),
        (1, 0, 1, 0),
        (0, 1, 0, 1),
    )
    right = (
        (1, 1, 0, 0),
        (1, 1, 0, 0),
        (0, 0, 1, 1),
        (0, 0, 1, 1),
    )

    assert margins(left) == margins(right)
    assert pairwise_cooccurrence_l1_distance(left, right) == 4


def test_perturbation_is_reproducible_and_preserves_margins(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    from switch_chain import perturb_state

    first, first_accepted = perturb_state(
        checkerboard_matrix, seed=20261209, proposal_count=500
    )
    second, second_accepted = perturb_state(
        checkerboard_matrix, seed=20261209, proposal_count=500
    )

    assert first == second
    assert first_accepted == second_accepted
    assert margins(first) == margins(checkerboard_matrix)


def test_initial_state_generation_is_reproducible_and_dispersion_checked(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    from switch_chain import generate_initial_states, hamming_distance

    states = generate_initial_states(
        checkerboard_matrix,
        seeds=(11,),
        proposal_count=500,
        minimum_hamming_fraction=0.05,
    )
    repeated = generate_initial_states(
        checkerboard_matrix,
        seeds=(11,),
        proposal_count=500,
        minimum_hamming_fraction=0.05,
    )

    assert states == repeated
    assert len(states) == 1
    assert hamming_distance(checkerboard_matrix, states[0]) >= 1
    assert margins(states[0]) == margins(checkerboard_matrix)


def test_initial_state_generation_rejects_duplicate_seeds(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    from switch_chain import generate_initial_states

    with pytest.raises(ValueError, match="distinct integers"):
        generate_initial_states(
            checkerboard_matrix,
            seeds=(7, 7),
            proposal_count=100,
            minimum_hamming_fraction=0.05,
        )


def test_pairwise_profile_distance_rejects_different_column_margins() -> None:
    from switch_chain import pairwise_cooccurrence_l1_distance

    with pytest.raises(ValueError, match="column margins"):
        pairwise_cooccurrence_l1_distance(
            ((1, 1, 0), (0, 0, 1)),
            ((1, 1, 0), (0, 1, 0)),
        )


def test_exact_toy_chain_total_variation_distance_decreases() -> None:
    from switch_chain import (
        distribution_after_steps,
        total_variation_from_uniform,
    )

    states = enumerate_fixed_margin_states(3, 3, 2, (2, 2, 2))
    transition = exact_transition_matrix(states)
    distances = tuple(
        total_variation_from_uniform(
            distribution_after_steps(
                transition,
                initial_index=0,
                steps=steps,
            )
        )
        for steps in (0, 1, 2, 5, 10, 25, 50)
    )

    assert distances[0] == pytest.approx(1 - 1 / len(states))
    assert all(
        later <= earlier + 1e-12
        for earlier, later in zip(distances, distances[1:], strict=False)
    )
    assert distances[-1] < distances[0]


def test_exact_distribution_rejects_invalid_transition_matrix() -> None:
    from switch_chain import distribution_after_steps

    with pytest.raises(ValueError, match="row-stochastic"):
        distribution_after_steps(
            ((0.2, 0.2), (0.5, 0.5)),
            initial_index=0,
            steps=1,
        )


def test_total_variation_rejects_non_probability_distribution() -> None:
    from switch_chain import total_variation_from_uniform

    with pytest.raises(ValueError, match="sum to one"):
        total_variation_from_uniform((0.2, 0.2))


def test_simulated_chain_is_reproducible_and_preserves_margins(
    checkerboard_matrix: tuple[tuple[int, ...], ...],
) -> None:
    from switch_chain import simulate_chain

    first_samples, first_accepted = simulate_chain(
        checkerboard_matrix,
        seed=20261209,
        burn_in_proposals=100,
        sample_count=250,
        thinning=2,
    )
    second_samples, second_accepted = simulate_chain(
        checkerboard_matrix,
        seed=20261209,
        burn_in_proposals=100,
        sample_count=250,
        thinning=2,
    )

    assert first_samples == second_samples
    assert first_accepted == second_accepted
    assert len(first_samples) == 250
    assert all(
        margins(sample) == margins(checkerboard_matrix) for sample in first_samples
    )
    assert 0 <= first_accepted <= 600


def test_empirical_chain_distribution_is_close_to_exact_uniform() -> None:
    from switch_chain import (
        empirical_state_distribution,
        simulate_chain,
        total_variation_from_uniform,
    )

    states = enumerate_fixed_margin_states(3, 3, 2, (2, 2, 2))
    samples, _ = simulate_chain(
        states[0],
        seed=41027,
        burn_in_proposals=2_000,
        sample_count=30_000,
        thinning=2,
    )
    empirical = empirical_state_distribution(samples, states)

    assert sum(empirical) == pytest.approx(1.0)
    assert total_variation_from_uniform(empirical) < 0.08


def test_empirical_distribution_is_robust_to_toy_initial_state_choice() -> None:
    from switch_chain import (
        empirical_state_distribution,
        simulate_chain,
        total_variation_from_uniform,
    )

    states = enumerate_fixed_margin_states(3, 3, 2, (2, 2, 2))
    for initial_state, seed in ((states[0], 991), (states[-1], 992)):
        samples, _ = simulate_chain(
            initial_state,
            seed=seed,
            burn_in_proposals=2_000,
            sample_count=30_000,
            thinning=2,
        )
        empirical = empirical_state_distribution(samples, states)
        assert total_variation_from_uniform(empirical) < 0.08


def test_empirical_distribution_rejects_samples_outside_state_space() -> None:
    from switch_chain import empirical_state_distribution

    states = enumerate_fixed_margin_states(3, 3, 2, (2, 2, 2))
    invalid_sample = ((1, 1, 0), (1, 0, 1), (0, 1, 0))

    with pytest.raises(ValueError, match="belong to state_space"):
        empirical_state_distribution((invalid_sample,), states)
