"""Solution module for Day 9, 2026"""

import copy
import time

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """...#..
......
F...F.
L..7..
......
...#.."""
    #    input = """..........
    # .|.F..|...
    # ..|....-..
    # ...L.F-..J
    # L...#...-.
    # .....-...|
    # ..7#L..|..
    # |.........
    # ..||..-.-.
    # .........."""
    #    expected_answer = 1853455
    expected_answer = 290521
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""
    #    input = """..........
    # .|.F..|...
    # ..|....-..
    # ...L.F-..J
    # L...#...-.
    # .....-...|
    # ..7#L..|..
    # |.........
    # ..||..-.-.
    # .........."""
    #    expected_answer = 2663193
    expected_answer = 662985
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


# The directions (dx, dy) each tile connects to. Obstructions connect nowhere.
CONNECTIONS = {
    "|": {(0, -1), (0, 1)},
    "-": {(-1, 0), (1, 0)},
    "F": {(0, 1), (1, 0)},
    "7": {(0, 1), (-1, 0)},
    "L": {(0, -1), (1, 0)},
    "J": {(0, -1), (-1, 0)},
    "#": set(),
}

TRACES = {"|", "-", "F", "7", "L", "J"}

DIRECTIONS = [(0, -1), (0, 1), (-1, 0), (1, 0)]

COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def neighbour_options(possible, position):
    """Return the possible shapes at position. Off-board counts as an obstruction."""
    return possible.get(position, {"#"})


def fits_neighbour(shape, direction, neighbour_shapes):
    """Check whether shape can sit next to a neighbour in the given direction.

    Two adjacent tiles must agree: either both connect towards each other, or
    neither does. The shape fits if at least one of the neighbour's remaining
    shapes agrees with it.
    """
    shape_connects = direction in CONNECTIONS[shape]
    back_direction = (-direction[0], -direction[1])
    return any(
        (back_direction in CONNECTIONS[neighbour_shape]) == shape_connects
        for neighbour_shape in neighbour_shapes
    )


def parse(input):
    """Map each (x, y) position to the set of shapes it could be.

    Damaged tiles (.) could be any trace. Known tiles have exactly one option.
    """
    possible = {}
    for y, row in enumerate(input.splitlines()):
        for x, tile in enumerate(row):
            possible[(x, y)] = set(TRACES) if tile == "." else {tile}
    return possible


def propagate(board, todo=None):
    """Remove every shape that doesn't fit its neighbours, until nothing changes.

    Uses a worklist: only the cells in todo (default: all) are checked, and
    whenever a cell loses options its neighbours are queued for a re-check.

    Returns a narrowed copy of board, or None if some cell runs out of options.
    """
    # Sets are replaced, never modified in place, so a shallow copy is enough
    possible = dict(board)
    todo = set(possible) if todo is None else set(todo)
    while todo:
        cell = todo.pop()
        x, y = cell
        remaining_shapes = {
            shape
            for shape in possible[cell]
            if all(
                fits_neighbour(
                    shape, (dx, dy), neighbour_options(possible, (x + dx, y + dy))
                )
                for dx, dy in DIRECTIONS
            )
        }

        if not remaining_shapes:
            return None
        if remaining_shapes != possible[cell]:
            possible[cell] = remaining_shapes
            for dx, dy in DIRECTIONS:
                neighbour = (x + dx, y + dy)
                if neighbour in possible:
                    todo.add(neighbour)
    return possible


def score(possible):
    """Sum the print time of every trace whose shape is known."""
    total = 0
    for (x, y), shapes in possible.items():
        if len(shapes) == 1:
            (shape,) = shapes
            if shape in COST:
                total += COST[shape] * (1 + y + 1000 * x)
    return total


def solution_1(input):
    possible = propagate(parse(input))
    return score(possible)


def has_premature_loop(possible, n_traces, starts):
    """Check whether a closed loop smaller than the whole board passes through starts.

    From each decided start cell, follow its connections through decided
    cells. Reaching an undecided cell means an open chain, which is fine.
    Arriving back at the start means a closed loop, which is only allowed
    if it covers every trace.
    """
    seen = set()
    for start in starts:
        shapes = possible[start]
        if start in seen or len(shapes) != 1 or shapes == {"#"}:
            continue

        previous, current, length = None, start, 0
        while True:
            seen.add(current)
            length += 1
            (current_shape,) = possible[current]
            x, y = current
            # Each trace has two connections: take the one we didn't come from
            next_cell = [
                (x + dx, y + dy)
                for dx, dy in CONNECTIONS[current_shape]
                if (x + dx, y + dy) != previous
            ][0]
            if next_cell == start:
                if length < n_traces:
                    return True
                break
            if len(possible[next_cell]) != 1:
                break
            previous, current = current, next_cell
    return False


def solve(board, n_traces, todo=None):
    """Find a board where every trace forms one big loop (backtracking search).

    Propagate, reject boards with contradictions or small loops, then guess
    a shape for the most constrained undecided cell and recurse.

    Returns the fully decided board, or None if this branch has no solution.
    """
    possible = propagate(board, todo)
    if possible is None:
        return None

    # Any new loop must pass through a guessed cell or one propagate just changed
    if todo is None:
        starts = list(possible)
    else:
        starts = list(todo) + [c for c in possible if possible[c] is not board[c]]
    if has_premature_loop(possible, n_traces, starts):
        return None

    undecided = [cell for cell in possible if len(possible[cell]) > 1]
    if not undecided:
        return possible

    # Fewest options first: fewer branches, and contradictions show up sooner
    cell = min(undecided, key=lambda c: len(possible[c]))
    x, y = cell
    for shape in possible[cell]:
        trial = dict(possible)
        trial[cell] = {shape}
        # Only the guessed cell and its neighbours are affected directly
        affected = [cell] + [(x + dx, y + dy) for dx, dy in DIRECTIONS]
        result = solve(trial, n_traces, todo=[c for c in affected if c in trial])
        if result:
            return result
    return None


def solution_2(input):
    possible = parse(input)
    n_traces = sum(1 for shapes in possible.values() if shapes != {"#"})
    board = solve(possible, n_traces)
    return score(board)


def run(year: int, day: int):
    print(f"\n🌟 Fetching input for {year}/{day} 🌟")

    input = fetch(year, day)

    test_1()
    print("Test 1 was successful!")
    tic = time.perf_counter()
    s1 = solution_1(copy.deepcopy(input))
    toc = time.perf_counter()
    print(f"Solution for problem 1: {s1}, acquired in: {toc - tic:0.4f} seconds")

    test_2()
    print("Test 2 was successful!")
    tic = time.perf_counter()
    s2 = solution_2(copy.deepcopy(input))
    toc = time.perf_counter()
    print(f"Solution for problem 2: {s2}, acquired in: {toc - tic:0.4f} seconds")
