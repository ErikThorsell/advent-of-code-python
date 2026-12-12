"""Solution module for Day 12, 2026"""

from collections import deque
import copy
from functools import cache
import heapq
import re
import time

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""
    expected_answer = 19472200
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def parse(input):
    """{name: (recursive grid, mundane grid)}, both grids as {(r, c): char}."""

    def to_grid(text):
        return {
            (r, c): ch
            for r, row in enumerate(text.splitlines())
            for c, ch in enumerate(row)
        }

    chunks = re.split(r"\n\s*\n", input.strip())

    rooms = {}
    for header, recursive, mundane in zip(chunks[0::3], chunks[1::3], chunks[2::3]):
        name = header[6]
        rooms[name] = (to_grid(recursive), to_grid(mundane))

    return rooms


def size_of(grid):
    """Side length of a square {(r, c): char} grid."""
    return max(grid)[0] + 1


def door_pos(size):
    """Where each door sits in a size x size room (always mid-wall)."""
    mid, last = size // 2, size - 1
    return {"W": (mid, 0), "N": (0, mid), "E": (mid, last), "S": (last, mid)}


def bfs(grid, start):
    """{cell: steps from start} for every floor cell reachable inside one room."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if (nr, nc) not in grid or grid[(nr, nc)] == "#" or (nr, nc) in dist:
                continue
            dist[(nr, nc)] = dist[(r, c)] + 1
            queue.append((nr, nc))
    return dist


def door_table(grid):
    """{(door, door): steps} inside one mundane room (inf = no path)."""
    pos = door_pos(size_of(grid))
    table = {}
    for a, start in pos.items():
        dist = bfs(grid, start)
        for b, end in pos.items():
            table[(a, b)] = dist.get(end, float("inf"))
    return table


DOORS = "WNES"
# Moving out through a door: (row delta, col delta, door we arrive at in the neighbour)
STEP = {
    "W": (0, -1, "E"),
    "E": (0, 1, "W"),
    "N": (-1, 0, "S"),
    "S": (1, 0, "N"),
}


def dijkstra(rec, kids, seeds):
    """Shortest paths over the doors of a block's children (one per cell of `rec`).

    Nodes are (r, c, door): a door of the child at (r, c). Edges are either a walk
    inside a child (cost from that child's table) or a single step through a door
    into the neighbouring child (cost 1).

    Returns ({node: distance}, distance to anywhere on the block's right edge).
    """
    last_col = size_of(rec) - 1
    dist = {}
    best_r = float("inf")
    heap = list(seeds)  # [(cost, (r, c, door)), ...]
    heapq.heapify(heap)
    while heap:
        d, node = heapq.heappop(heap)
        if node in dist:
            continue  # already settled more cheaply
        dist[node] = d
        r, c, door = node
        kid = kids[(r, c)]

        # Right-column child: we may finish by walking out its right edge
        if c == last_col:
            best_r = min(best_r, d + kid[(door, "R")])

        # Walk inside this child to one of its other doors
        for b in DOORS:
            cost = kid[(door, b)]
            if b != door and cost != float("inf"):
                heapq.heappush(heap, (d + cost, (r, c, b)))

        # Step through this door into the neighbouring child, if there is one
        dr, dc, opposite = STEP[door]
        if (r + dr, c + dc) in rec:
            heapq.heappush(heap, (d + 1, (r + dr, c + dc, opposite)))
    return dist, best_r


def solution_1(input):
    """Every expanded room is a box with 4 doors, so describe each (room, level) by a
    table of door-to-door distances and build level k from the level k-1 tables of
    its children.

    Tables also hold two virtual nodes: L (enter anywhere on the left edge) and
    R (leave anywhere on the right edge). The answer is L -> R for T at level 9.
    """
    rooms = parse(input)

    @cache
    def table(name, level):
        """Distance table for room `name` expanded to `level` (0 = one mundane room).

        Keys are (from, to) with from in L/W/N/E/S and to in W/N/E/S/R.
        """
        if level == 0:
            t = door_table(rooms[name][1])
            # The only opening on a mundane room's left/right wall is its W/E door
            for d in DOORS:
                t[("L", d)] = t[("W", d)]
                t[(d, "R")] = t[(d, "E")]
            t[("L", "R")] = t[("W", "E")]
            return t

        rec = rooms[name][0]
        size = size_of(rec)
        pos = door_pos(size)
        kids = {p: table(child, level - 1) for p, child in rec.items()}

        # A block's own doors are the outer doors of its middle edge children, and
        # those children sit at the same (r, c) as the doors in a mundane room.
        # So the block's W door is node (mid, 0, "W"), its N door is (0, mid, "N"), etc.
        sources = {d: [(0, (*pos[d], d))] for d in DOORS}
        # L: enter any left-column child anywhere on its left edge
        sources["L"] = [
            (kids[(r, 0)][("L", d)], (r, 0, d)) for r in range(size) for d in DOORS
        ]

        t = {}
        for a, seeds in sources.items():
            dist, best_r = dijkstra(rec, kids, seeds)
            for b in DOORS:
                t[(a, b)] = dist.get((*pos[b], b), float("inf"))
            t[(a, "R")] = best_r
        return t

    # 8 expansions of T's recursive grid, plus the final mundane deployment
    return table("T", 9)[("L", "R")]


def solution_2(input):
    return 0


def run(year: int, day: int):
    print(f"\n🌟 Fetching input for {year}/{day} 🌟")

    input = fetch(year, day)

    test_1()
    print("Test 1 was successful!")
    tic = time.perf_counter()
    s1 = solution_1(copy.deepcopy(input))
    toc = time.perf_counter()
    print(f"Solution for problem 1: {s1}, acquired in: {toc - tic:0.4f} seconds")
