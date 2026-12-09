"""Standalone prototype for fixed-margin binary-matrix switch chains.

This module is exploratory research code, not part of the SAE runtime package.
"""

from __future__ import annotations

import random
from math import ceil
from itertools import combinations, product

BinaryMatrix = tuple[tuple[int, ...], ...]


def validate_matrix(matrix: BinaryMatrix) -> tuple[int, int]:
    """Validate an immutable, rectangular binary matrix and return its shape."""
    if not isinstance(matrix, tuple) or not matrix:
        raise ValueError("matrix must be a non-empty tuple of rows.")

    if any(not isinstance(row, tuple) for row in matrix):
        raise ValueError("matrix rows must be tuples.")

    column_count = len(matrix[0])
    if column_count == 0:
        raise ValueError("matrix rows must not be empty.")

    if any(len(row) != column_count for row in matrix):
        raise ValueError("matrix must be rectangular.")

    if any(
        type(value) is not int or value not in (0, 1)
        for row in matrix
        for value in row
    ):
        raise ValueError("matrix entries must be integer 0 or 1.")

    return len(matrix), column_count


def margins(matrix: BinaryMatrix) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Return row sums and column sums."""
    row_count, column_count = validate_matrix(matrix)
    row_sums = tuple(sum(row) for row in matrix)
    column_sums = tuple(
        sum(matrix[row][column] for row in range(row_count))
        for column in range(column_count)
    )
    return row_sums, column_sums


def switch_at(
    matrix: BinaryMatrix,
    row_a: int,
    row_b: int,
    column_a: int,
    column_b: int,
) -> tuple[BinaryMatrix, bool]:
    """Apply one specified 2×2 switch, returning (new_state, accepted)."""
    row_count, column_count = validate_matrix(matrix)

    if (
        type(row_a) is not int
        or type(row_b) is not int
        or row_a == row_b
        or not 0 <= row_a < row_count
        or not 0 <= row_b < row_count
    ):
        raise ValueError("row indices must be distinct valid integers.")

    if (
        type(column_a) is not int
        or type(column_b) is not int
        or column_a == column_b
        or not 0 <= column_a < column_count
        or not 0 <= column_b < column_count
    ):
        raise ValueError("column indices must be distinct valid integers.")

    top_left = matrix[row_a][column_a]
    top_right = matrix[row_a][column_b]
    bottom_left = matrix[row_b][column_a]
    bottom_right = matrix[row_b][column_b]

    checkerboard = (
        (top_left, top_right, bottom_left, bottom_right)
        in ((1, 0, 0, 1), (0, 1, 1, 0))
    )
    if not checkerboard:
        return matrix, False

    rows = [list(row) for row in matrix]
    rows[row_a][column_a], rows[row_a][column_b] = top_right, top_left
    rows[row_b][column_a], rows[row_b][column_b] = bottom_right, bottom_left
    switched = tuple(tuple(row) for row in rows)

    if margins(switched) != margins(matrix):
        raise AssertionError("2×2 switch changed fixed margins.")

    return switched, True


def random_step(
    matrix: BinaryMatrix,
    generator: random.Random,
) -> tuple[BinaryMatrix, bool]:
    """Perform one lazy random transition using the specified symmetric proposal."""
    row_count, column_count = validate_matrix(matrix)

    if not isinstance(generator, random.Random):
        raise TypeError("generator must be an instance of random.Random.")

    if generator.random() < 0.5 or row_count < 2 or column_count < 2:
        return matrix, False

    row_a, row_b = generator.sample(range(row_count), 2)
    column_a, column_b = generator.sample(range(column_count), 2)
    return switch_at(matrix, row_a, row_b, column_a, column_b)



def hamming_distance(left: BinaryMatrix, right: BinaryMatrix) -> int:
    """Count differing cells between two matrices with the same shape."""
    if validate_matrix(left) != validate_matrix(right):
        raise ValueError("matrices must have identical shapes.")

    return sum(
        left_value != right_value
        for left_row, right_row in zip(left, right, strict=True)
        for left_value, right_value in zip(left_row, right_row, strict=True)
    )


def pairwise_cooccurrence_counts(matrix: BinaryMatrix) -> tuple[int, ...]:
    """Return co-occurrence counts in lexicographic unordered-column-pair order."""
    _, column_count = validate_matrix(matrix)
    return tuple(
        sum(row[left] * row[right] for row in matrix)
        for left, right in combinations(range(column_count), 2)
    )


def pairwise_cooccurrence_l1_distance(
    left: BinaryMatrix,
    right: BinaryMatrix,
) -> int:
    """Return the L1 distance between the pairwise co-occurrence profiles."""
    if validate_matrix(left) != validate_matrix(right):
        raise ValueError("matrices must have identical shapes.")

    if margins(left) != margins(right):
        raise ValueError("matrices must have identical row and column margins.")

    left_counts = pairwise_cooccurrence_counts(left)
    right_counts = pairwise_cooccurrence_counts(right)
    return sum(abs(a - b) for a, b in zip(left_counts, right_counts, strict=True))


def perturb_state(
    matrix: BinaryMatrix,
    *,
    seed: int,
    proposal_count: int,
) -> tuple[BinaryMatrix, int]:
    """Run a deterministic number of lazy proposals from a valid initial state."""
    validate_matrix(matrix)
    if type(seed) is not int:
        raise ValueError("seed must be an integer.")
    if type(proposal_count) is not int or proposal_count < 0:
        raise ValueError("proposal_count must be a non-negative integer.")

    generator = random.Random(seed)
    state = matrix
    accepted_switches = 0
    for _ in range(proposal_count):
        state, accepted = random_step(state, generator)
        accepted_switches += accepted

    if margins(state) != margins(matrix):
        raise AssertionError("perturbation changed fixed margins.")

    return state, accepted_switches


def generate_initial_states(
    matrix: BinaryMatrix,
    *,
    seeds: tuple[int, ...],
    proposal_count: int,
    minimum_hamming_fraction: float,
) -> tuple[BinaryMatrix, ...]:
    """Generate distinct deterministic initial states meeting a dispersion floor.

    Every chain is independently replayed from the supplied base matrix with its
    own seed. This creates reproducible dispersed starts, not independent draws
    from the uniform fixed-margin distribution.
    """
    row_count, column_count = validate_matrix(matrix)
    if not isinstance(seeds, tuple) or not seeds:
        raise ValueError("seeds must be a non-empty tuple.")
    if any(type(seed) is not int for seed in seeds) or len(set(seeds)) != len(seeds):
        raise ValueError("seeds must contain distinct integers.")
    if type(proposal_count) is not int or proposal_count < 1:
        raise ValueError("proposal_count must be a positive integer.")
    if (
        isinstance(minimum_hamming_fraction, bool)
        or not isinstance(minimum_hamming_fraction, (int, float))
        or not 0 < minimum_hamming_fraction <= 1
    ):
        raise ValueError("minimum_hamming_fraction must be in (0, 1].")

    minimum_distance = ceil(
        row_count * column_count * minimum_hamming_fraction
    )
    states: list[BinaryMatrix] = []
    for seed in seeds:
        state, _ = perturb_state(
            matrix,
            seed=seed,
            proposal_count=proposal_count,
        )
        if hamming_distance(matrix, state) < minimum_distance:
            raise ValueError(
                f"seed {seed} did not reach the required Hamming distance "
                f"of {minimum_distance} cells from the base state."
            )
        if any(
            hamming_distance(state, previous) < minimum_distance
            for previous in states
        ):
            raise ValueError(
                f"seed {seed} did not reach the required distance from "
                "every previously generated initial state."
            )
        states.append(state)

    return tuple(states)


def enumerate_fixed_margin_states(
    row_count: int,
    column_count: int,
    row_sum: int,
    column_sums: tuple[int, ...],
) -> tuple[BinaryMatrix, ...]:
    """Enumerate a tiny fixed-margin state space for exact tests only."""
    integer_values = (row_count, column_count, row_sum, *column_sums)
    if any(type(value) is not int for value in integer_values):
        raise ValueError("dimensions and margins must be integers.")

    if row_count < 1 or column_count < 1 or not 0 <= row_sum <= column_count:
        raise ValueError("invalid matrix dimensions or row_sum.")

    if len(column_sums) != column_count:
        raise ValueError("column_sums length must equal column_count.")

    if any(not 0 <= value <= row_count for value in column_sums):
        raise ValueError("column sums must be between zero and row_count.")

    if sum(column_sums) != row_count * row_sum:
        raise ValueError("row and column margins are incompatible.")

    row_patterns = tuple(combinations(range(column_count), row_sum))
    states: list[BinaryMatrix] = []

    for selected_rows in product(row_patterns, repeat=row_count):
        actual_column_sums = tuple(
            sum(column in selected for selected in selected_rows)
            for column in range(column_count)
        )
        if actual_column_sums != column_sums:
            continue

        state = tuple(
            tuple(int(column in selected) for column in range(column_count))
            for selected in selected_rows
        )
        states.append(state)

    return tuple(states)


def exact_transition_matrix(
    states: tuple[BinaryMatrix, ...],
) -> tuple[tuple[float, ...], ...]:
    """Build the exact lazy transition matrix for a tiny enumerated state space."""
    if not states:
        raise ValueError("states must not be empty.")

    shape = validate_matrix(states[0])
    expected_margins = margins(states[0])
    if any(
        validate_matrix(state) != shape or margins(state) != expected_margins
        for state in states
    ):
        raise ValueError("all states must have identical shape and margins.")

    state_index = {state: index for index, state in enumerate(states)}
    if len(state_index) != len(states):
        raise ValueError("states must be unique.")

    row_count, column_count = shape
    row_pairs = tuple(combinations(range(row_count), 2))
    column_pairs = tuple(combinations(range(column_count), 2))
    transition = [
        [0.0 for _ in states]
        for _ in states
    ]

    if not row_pairs or not column_pairs:
        for index in range(len(states)):
            transition[index][index] = 1.0
    else:
        proposal_probability = 0.5 / (len(row_pairs) * len(column_pairs))
        for source_index, state in enumerate(states):
            transition[source_index][source_index] += 0.5
            for row_a, row_b in row_pairs:
                for column_a, column_b in column_pairs:
                    target, accepted = switch_at(
                        state, row_a, row_b, column_a, column_b
                    )
                    if accepted:
                        if target not in state_index:
                            raise AssertionError("switch left the fixed-margin space.")
                        target_index = state_index[target]
                        transition[source_index][target_index] += proposal_probability
                    else:
                        transition[source_index][source_index] += proposal_probability

    return tuple(tuple(row) for row in transition)


def transition_is_connected(
    transition: tuple[tuple[float, ...], ...],
) -> bool:
    """Return whether the positive-probability transition graph is connected."""
    if not transition or any(len(row) != len(transition) for row in transition):
        raise ValueError("transition matrix must be non-empty and square.")

    visited = {0}
    pending = [0]
    while pending:
        source = pending.pop()
        for target, probability in enumerate(transition[source]):
            if probability > 0 and target not in visited:
                visited.add(target)
                pending.append(target)

    return len(visited) == len(transition)



def distribution_after_steps(
    transition: tuple[tuple[float, ...], ...],
    *,
    initial_index: int,
    steps: int,
) -> tuple[float, ...]:
    """Propagate a point-mass initial distribution through an exact kernel."""
    if not transition or any(len(row) != len(transition) for row in transition):
        raise ValueError("transition matrix must be non-empty and square.")
    if type(initial_index) is not int or not 0 <= initial_index < len(transition):
        raise ValueError("initial_index must identify a transition state.")
    if type(steps) is not int or steps < 0:
        raise ValueError("steps must be a non-negative integer.")
    if any(
        not all(value >= 0 for value in row)
        or abs(sum(row) - 1.0) > 1e-12
        for row in transition
    ):
        raise ValueError("transition matrix must be row-stochastic.")

    distribution = tuple(
        1.0 if index == initial_index else 0.0
        for index in range(len(transition))
    )
    for _ in range(steps):
        distribution = tuple(
            sum(
                distribution[source] * transition[source][target]
                for source in range(len(transition))
            )
            for target in range(len(transition))
        )

    return distribution


def total_variation_from_uniform(
    distribution: tuple[float, ...],
) -> float:
    """Return total-variation distance from the uniform distribution."""
    if not distribution:
        raise ValueError("distribution must not be empty.")
    if any(value < 0 for value in distribution):
        raise ValueError("distribution probabilities must be non-negative.")
    if abs(sum(distribution) - 1.0) > 1e-12:
        raise ValueError("distribution probabilities must sum to one.")

    uniform_probability = 1.0 / len(distribution)
    return 0.5 * sum(
        abs(probability - uniform_probability)
        for probability in distribution
    )



def simulate_chain(
    initial_state: BinaryMatrix,
    *,
    seed: int,
    burn_in_proposals: int,
    sample_count: int,
    thinning: int,
) -> tuple[tuple[BinaryMatrix, ...], int]:
    """Run one reproducible chain and retain states at an explicit schedule.

    Returns retained states and the number of accepted switches. The acceptance
    count is not an acceptance probability: all lazy stays and invalid proposals
    remain in the denominator of the proposal count.
    """
    validate_matrix(initial_state)
    if type(seed) is not int:
        raise ValueError("seed must be an integer.")
    if type(burn_in_proposals) is not int or burn_in_proposals < 0:
        raise ValueError("burn_in_proposals must be a non-negative integer.")
    if type(sample_count) is not int or sample_count < 1:
        raise ValueError("sample_count must be a positive integer.")
    if type(thinning) is not int or thinning < 1:
        raise ValueError("thinning must be a positive integer.")

    generator = random.Random(seed)
    state = initial_state
    accepted_switches = 0

    for _ in range(burn_in_proposals):
        state, accepted = random_step(state, generator)
        accepted_switches += accepted

    retained: list[BinaryMatrix] = []
    for _ in range(sample_count):
        for _ in range(thinning):
            state, accepted = random_step(state, generator)
            accepted_switches += accepted
        retained.append(state)

    return tuple(retained), accepted_switches


def empirical_state_distribution(
    samples: tuple[BinaryMatrix, ...],
    state_space: tuple[BinaryMatrix, ...],
) -> tuple[float, ...]:
    """Return empirical probabilities in the supplied exact state-space order."""
    if not samples:
        raise ValueError("samples must not be empty.")
    if not state_space or len(set(state_space)) != len(state_space):
        raise ValueError("state_space must be non-empty and contain unique states.")

    shape = validate_matrix(state_space[0])
    expected_margins = margins(state_space[0])
    if any(
        validate_matrix(state) != shape or margins(state) != expected_margins
        for state in state_space
    ):
        raise ValueError("state_space matrices must share shape and margins.")

    state_indices = {state: index for index, state in enumerate(state_space)}
    counts = [0] * len(state_space)
    for sample in samples:
        if sample not in state_indices:
            raise ValueError("every sample must belong to state_space.")
        counts[state_indices[sample]] += 1

    sample_count = len(samples)
    return tuple(count / sample_count for count in counts)

def transition_diagnostics(
    transition: tuple[tuple[float, ...], ...],
) -> dict[str, float | bool]:
    """Summarize exact finite-state kernel properties."""
    if not transition or any(len(row) != len(transition) for row in transition):
        raise ValueError("transition matrix must be non-empty and square.")

    size = len(transition)
    row_sum_error = max(abs(sum(row) - 1.0) for row in transition)
    symmetry_error = max(
        abs(transition[row][column] - transition[column][row])
        for row in range(size)
        for column in range(size)
    )
    minimum_diagonal = min(
        transition[index][index] for index in range(size)
    )

    return {
        "row_sum_error": row_sum_error,
        "symmetry_error": symmetry_error,
        "minimum_diagonal": minimum_diagonal,
        "connected": transition_is_connected(transition),
    }


__all__ = [
    "BinaryMatrix",
    "enumerate_fixed_margin_states",
    "distribution_after_steps",
    "generate_initial_states",
    "hamming_distance",
    "exact_transition_matrix",
    "margins",
    "pairwise_cooccurrence_counts",
    "pairwise_cooccurrence_l1_distance",
    "perturb_state",
    "random_step",
    "switch_at",
    "total_variation_from_uniform",
    "transition_diagnostics",
    "transition_is_connected",
    "validate_matrix",
]
