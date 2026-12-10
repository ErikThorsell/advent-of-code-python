"""Solution module for Day 10, 2026"""

from collections import deque, defaultdict
import copy
from functools import reduce
import heapq
from itertools import combinations
from operator import mul
import time
from sys import maxsize

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""
    expected_answer = 48384
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""
    expected_answer = 11424
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def parse(input):
    """Per region: (walkable tiles, robot positions, shelter positions)."""
    regions = []
    for raw_region in input.strip().split("\n\n"):
        open_tiles, robots, shelters = set(), [], []
        for y, row in enumerate(raw_region.splitlines()):
            for x, tile in enumerate(row):
                if tile == "#":
                    continue
                open_tiles.add((x, y))
                if tile == "@":
                    robots.append((x, y))
                elif tile == "S":
                    shelters.append((x, y))
        regions.append((open_tiles, robots, shelters))
    return regions


DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]


def step(tiles, pos, d):
    """Move one tile in direction d, or stay put if blocked."""
    nxt = (pos[0] + d[0], pos[1] + d[1])
    return nxt if nxt in tiles else pos


def moves(tiles, pos):
    """Result of each of the 4 instructions, in DIRS order."""
    return [step(tiles, pos, d) for d in DIRS]


def flood(starts, neighbors):
    """Generic multi-source BFS. Returns {node: distance} for all reachable nodes."""
    dists = {s: 0 for s in starts}
    queue = deque(starts)
    while queue:
        cur = queue.popleft()
        for nxt in neighbors(cur):
            if nxt not in dists:
                dists[nxt] = dists[cur] + 1
                queue.append(nxt)
    return dists


def bfs(tiles, robot, shelters):
    """One row of the cost matrix: robot's distance to each shelter (maxsize = unreachable)."""
    dists = flood([robot], lambda p: moves(tiles, p))
    return [dists.get(s, maxsize) for s in shelters]


def min_assignment(dists):
    """Assignment problem via bitmask DP.

    dp[mask] = min cost of giving robots 0..popcount(mask)-1 the shelters in mask.
    """
    n_robots, n_shelters = len(dists), len(dists[0])
    dp = [maxsize] * (1 << n_shelters)
    dp[0] = 0

    for mask in range(1 << n_shelters):
        if dp[mask] == maxsize:
            continue
        k = mask.bit_count()  # next robot to place
        if k == n_robots:
            continue
        for j in range(n_shelters):
            if mask & (1 << j) or dists[k][j] == maxsize:
                continue
            new_mask = mask | (1 << j)
            dp[new_mask] = min(dp[new_mask], dp[mask] + dists[k][j])

    # More shelters than robots: any mask with all robots placed is a valid end state
    return min(dp[m] for m in range(1 << n_shelters) if m.bit_count() == n_robots)


def solution_1(input):
    """One robot moves at a time and robots are interchangeable, so collisions never
    cost extra: the answer is the min-cost robot -> shelter assignment over BFS distances."""

    regions = parse(input)

    best_instr = []
    for tiles, robots, shelters in regions:
        dists = [bfs(tiles, robot, shelters) for robot in robots]
        best_instr.append(min_assignment(dists))

    return reduce(mul, best_instr, 1)


def astar(tiles, robots, shelters, h):
    """A* over joint states (tuple of all robot positions); one edge per broadcast instruction."""
    start = tuple(robots)
    goal = set(shelters)
    best = {start: 0}
    pq = [(h(start), 0, start)]  # (f, g, state)
    while pq:
        _, g, state = heapq.heappop(pq)
        if g > best[state]:
            continue  # stale heap entry
        if all(p in goal for p in state):
            return g
        # zip transposes per-robot moves into one joint state per instruction
        for nxt in zip(*(moves(tiles, p) for p in state)):
            if g + 1 < best.get(nxt, maxsize):
                best[nxt] = g + 1
                heapq.heappush(pq, (g + 1 + h(nxt), g + 1, nxt))


def pair_table(tiles, cells_a, cells_b, shelters):
    """Exact remaining instructions for every joint state of a robot pair (pattern database).

    Built by BFS backwards from the goal states. Moves aren't invertible (a
    blocked robot stays put), so all forward edges are generated and flipped.
    """
    reverse = defaultdict(list)
    for a in cells_a:
        for b in cells_b:
            for nxt in zip(moves(tiles, a), moves(tiles, b)):
                reverse[nxt].append((a, b))
    goals = [
        (a, b)
        for a in cells_a
        for b in cells_b
        if a in shelters and b in shelters and a != b
    ]
    return flood(goals, lambda s: reverse[s])


def make_h(tiles, robots, shelters):
    """Admissible heuristic: max over all robot pairs of the pair's exact cost.

    Solving a subset of robots is a relaxation, so it never overestimates.
    """
    shelters = set(shelters)
    # Tiles each robot can reach; keeps the pair tables to compartment^2 states
    cells = [flood([r], lambda p: moves(tiles, p)).keys() for r in robots]
    tables = {
        (i, j): pair_table(tiles, cells[i], cells[j], shelters)
        for i, j in combinations(range(len(robots)), 2)
    }

    # Pair state missing from its table -> goal unreachable -> maxsize prunes it
    def h(state):
        return max(
            (t.get((state[i], state[j]), maxsize) for (i, j), t in tables.items()),
            default=0,
        )

    return h


def solution_2(input):
    """Broadcast mode couples all robots, so search the joint state space with A*."""

    regions = parse(input)

    answers = []
    for tiles, robots, shelters in regions:
        answers.append(astar(tiles, robots, shelters, make_h(tiles, robots, shelters)))

    return reduce(mul, answers, 1)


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
