"""Standalone prototype for fixed-margin binary-matrix switch chains.

This module is exploratory research code, not part of the SAE runtime package.
"""

from __future__ import annotations

import random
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
    "exact_transition_matrix",
    "margins",
    "random_step",
    "switch_at",
    "transition_diagnostics",
    "transition_is_connected",
    "validate_matrix",
]
