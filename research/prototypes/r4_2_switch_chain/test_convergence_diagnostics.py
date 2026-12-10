"""Tests for standalone rank-normalized convergence diagnostics."""

from __future__ import annotations

from statistics import NormalDist

import pytest

from convergence_diagnostics import (
    rank_normalize,
    rank_normalized_split_rhat,
    split_chains,
)


def test_rank_normalization_uses_average_ranks_for_ties() -> None:
    values = (10.0, 20.0, 20.0, 30.0)

    actual = rank_normalize(values)

    normal = NormalDist()
    ranks = (1.0, 2.5, 2.5, 4.0)
    expected = tuple(
        normal.inv_cdf((rank - 3 / 8) / (4 - 1 / 4)) for rank in ranks
    )
    assert actual == pytest.approx(expected)


def test_rank_normalization_is_invariant_to_strictly_increasing_transform() -> None:
    values = (4.0, 1.0, 3.0, 2.0, 5.0)

    original = rank_normalize(values)
    transformed = rank_normalize(tuple(value**3 + 7 for value in values))

    assert transformed == pytest.approx(original)


def test_split_chains_splits_even_length_in_half() -> None:
    chains = (
        (0.0, 1.0, 2.0, 3.0),
        (4.0, 5.0, 6.0, 7.0),
        (8.0, 9.0, 10.0, 11.0),
        (12.0, 13.0, 14.0, 15.0),
    )

    assert split_chains(chains) == (
        (0.0, 1.0),
        (2.0, 3.0),
        (4.0, 5.0),
        (6.0, 7.0),
        (8.0, 9.0),
        (10.0, 11.0),
        (12.0, 13.0),
        (14.0, 15.0),
    )


def test_split_chains_discards_central_draw_for_odd_length() -> None:
    chains = (
        (0.0, 1.0, 2.0, 3.0, 4.0),
        (5.0, 6.0, 7.0, 8.0, 9.0),
        (10.0, 11.0, 12.0, 13.0, 14.0),
        (15.0, 16.0, 17.0, 18.0, 19.0),
    )

    assert split_chains(chains) == (
        (0.0, 1.0),
        (3.0, 4.0),
        (5.0, 6.0),
        (8.0, 9.0),
        (10.0, 11.0),
        (13.0, 14.0),
        (15.0, 16.0),
        (18.0, 19.0),
    )


@pytest.mark.parametrize(
    "chains",
    [
        (),
        ((1.0, 2.0, 3.0, 4.0),) * 3,
        ((1.0, 2.0, 3.0),) * 4,
        ((1.0, 2.0, 3.0, 4.0),) * 3 + ((1.0, 2.0, 3.0, 4.0, 5.0),),
        ((1.0, 2.0, 3.0, True),) * 4,
        ((1.0, 2.0, 3.0, float("nan")),) * 4,
        ((1.0, 2.0, 3.0, float("inf")),) * 4,
        ((1.0, 2.0, 3.0, "4"),) * 4,
    ],
)
def test_split_chains_rejects_invalid_input(
    chains: tuple[tuple[object, ...], ...],
) -> None:
    with pytest.raises(ValueError):
        split_chains(chains)  # type: ignore[arg-type]


def test_rank_normalize_rejects_non_finite_and_boolean_values() -> None:
    for values in ((1.0, True, 2.0), (1.0, float("nan")), (1.0, float("inf"))):
        with pytest.raises(ValueError):
            rank_normalize(values)


def test_rank_normalized_split_rhat_is_near_one_for_similar_chains() -> None:
    chains = (
        (-1.2, 0.1, 0.8, -0.4, 1.1, -0.7, 0.3, 0.6),
        (0.2, -0.8, 1.0, 0.4, -1.1, 0.7, -0.2, 0.5),
        (0.9, -0.3, -0.9, 0.6, 0.1, 1.2, -0.5, -0.1),
        (-0.6, 0.5, 0.2, -1.0, 0.8, -0.4, 1.1, 0.0),
    )

    result = rank_normalized_split_rhat(chains)

    assert result is not None
    assert result < 1.1


def test_rank_normalized_split_rhat_detects_location_shift() -> None:
    base = (-1.0, 0.2, 0.8, -0.4, 1.1, -0.7, 0.3, 0.6)
    chains = (
        base,
        tuple(value + 0.1 for value in base),
        tuple(value + 4.0 for value in base),
        tuple(value + 4.1 for value in base),
    )

    result = rank_normalized_split_rhat(chains)

    assert result is not None
    assert result > 1.01


def test_rank_normalized_split_rhat_returns_none_for_constant_series() -> None:
    chains = ((2.0, 2.0, 2.0, 2.0),) * 4

    assert rank_normalized_split_rhat(chains) is None
