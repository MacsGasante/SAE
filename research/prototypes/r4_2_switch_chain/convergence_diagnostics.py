"""Rank-normalized convergence diagnostics for standalone R4.2 research.

This module is intentionally independent of the SAE runtime package.
"""

from __future__ import annotations

from math import isfinite, sqrt
from numbers import Real
from statistics import NormalDist
from typing import TypeAlias

ScalarSeries: TypeAlias = tuple[float, ...]
Chains: TypeAlias = tuple[ScalarSeries, ...]


def _validated_series(values: object, *, name: str) -> ScalarSeries:
    """Return a finite immutable real-valued series, rejecting booleans."""
    if not isinstance(values, (tuple, list)) or not values:
        raise ValueError(f"{name} must be a non-empty sequence.")

    normalized: list[float] = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError(f"{name} must contain real numbers, not booleans.")
        numeric = float(value)
        if not isfinite(numeric):
            raise ValueError(f"{name} must contain only finite values.")
        normalized.append(numeric)
    return tuple(normalized)


def _validated_chains(chains: object) -> Chains:
    """Validate a rectangular collection of at least four finite chains."""
    if not isinstance(chains, (tuple, list)) or len(chains) < 4:
        raise ValueError("chains must contain at least four chains.")

    normalized = tuple(
        _validated_series(chain, name=f"chain {index}")
        for index, chain in enumerate(chains)
    )
    lengths = {len(chain) for chain in normalized}
    if len(lengths) != 1:
        raise ValueError("chains must have equal retained draw counts.")
    if next(iter(lengths)) < 4:
        raise ValueError("each chain must contain at least four draws.")
    return normalized


def split_chains(chains: object) -> Chains:
    """Split each chain in half, discarding the middle draw when odd."""
    validated = _validated_chains(chains)
    split: list[ScalarSeries] = []
    for chain in validated:
        half = len(chain) // 2
        split.append(chain[:half])
        split.append(chain[-half:])
    return tuple(split)


def rank_normalize(values: object) -> ScalarSeries:
    """Apply average ranks for ties and Blom's normal-score transformation."""
    series = _validated_series(values, name="values")
    count = len(series)
    if count < 2:
        raise ValueError("at least two values are required for rank normalization.")

    ordered = sorted((value, index) for index, value in enumerate(series))
    ranks = [0.0] * count
    cursor = 0
    while cursor < count:
        end = cursor + 1
        while end < count and ordered[end][0] == ordered[cursor][0]:
            end += 1
        average_rank = ((cursor + 1) + end) / 2
        for position in range(cursor, end):
            ranks[ordered[position][1]] = average_rank
        cursor = end

    normal = NormalDist()
    denominator = count - 1 / 4
    return tuple(
        normal.inv_cdf((rank - 3 / 8) / denominator) for rank in ranks
    )


def _classical_rhat(chains: Chains) -> float | None:
    """Compute classical Gelman-Rubin R-hat for equal-length split chains."""
    chain_count = len(chains)
    draw_count = len(chains[0])
    if draw_count < 2:
        return None

    means = tuple(sum(chain) / draw_count for chain in chains)
    variances = tuple(
        sum((value - mean) ** 2 for value in chain) / (draw_count - 1)
        for chain, mean in zip(chains, means, strict=True)
    )
    within = sum(variances) / chain_count
    between = draw_count * sum(
        (mean - sum(means) / chain_count) ** 2 for mean in means
    ) / (chain_count - 1)

    if within == 0:
        if between == 0:
            return None
        return float("inf")

    variance_estimate = (
        (draw_count - 1) / draw_count * within + between / draw_count
    )
    return sqrt(variance_estimate / within)


def rank_normalized_split_rhat(chains: object) -> float | None:
    """Return rank-normalized folded split R-hat, or None if undefined.

    The reported value is the maximum of the rank-normalized and folded
    rank-normalized split R-hat estimates. A zero-within-chain-variance
    component is explicitly undefined rather than silently reported as 1.
    """
    split = split_chains(chains)
    pooled = tuple(value for chain in split for value in chain)

    rank_values = rank_normalize(pooled)
    rank_count = len(split[0])
    rank_chains: Chains = tuple(
        tuple(rank_values[index * rank_count : (index + 1) * rank_count])
        for index in range(len(split))
    )
    rank_rhat = _classical_rhat(rank_chains)

    ordered = sorted(pooled)
    middle = len(ordered) // 2
    median = (
        ordered[middle]
        if len(ordered) % 2
        else (ordered[middle - 1] + ordered[middle]) / 2
    )
    folded = tuple(abs(value - median) for value in pooled)
    folded_values = rank_normalize(folded)
    folded_chains: Chains = tuple(
        tuple(
            folded_values[index * rank_count : (index + 1) * rank_count]
        )
        for index in range(len(split))
    )
    folded_rhat = _classical_rhat(folded_chains)

    if rank_rhat is None or folded_rhat is None:
        return None
    return max(rank_rhat, folded_rhat)


__all__ = [
    "rank_normalize",
    "rank_normalized_split_rhat",
    "split_chains",
]
