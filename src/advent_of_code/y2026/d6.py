"""Solution module for Day 6, 2026"""

from collections import defaultdict, deque
import copy
import time

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
    expected_answer = 6
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
    anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
    expected_answer = (12, 22)
    actual_answer = solution_2(input, anchors=anchors, target=7)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def parse(input):
    graph = defaultdict(set)
    for row in input.strip().split("\n"):
        f, ts = row.split("-")
        for t in ts.split(","):
            graph[int(f)].add(int(t))
            graph[int(t)].add(int(f))
    return graph


def bfs(graph, start):
    queue = deque()
    dist = {start: 0}
    queue.append(start)

    while queue:
        light = queue.popleft()
        for edge in graph[light]:
            if edge not in dist:
                dist[edge] = dist[light] + 1
                queue.append(edge)

    return dist


def orientations(v):
    x, y = v
    return [
        (x, y),
        (-y, x),
        (-x, -y),
        (y, -x),
        (y, x),
        (-x, y),
        (-y, -x),
        (x, -y),
    ]


def solution_1(input):
    """Since the grid is a square, the distance from "a corner" to "the middle"
    is the same for all corners. We can find the four corners by looking for the
    four lights which have exactly two neighbours.

    The solution becomes:

    1. Find the corners.
    2. Do a BFS from each corner over the whole graph.
    3. Check which light has "the same distance to all corners".
    """

    graph = parse(input)

    dists = []
    for corner in [n for n, nbrs in graph.items() if len(nbrs) == 2]:
        dists.append(bfs(graph, corner))

    for light in graph:
        num = set()
        for d in dists:
            num.add(d[light])
        if len(num) == 1:
            return light


def solution_2(input, anchors={1: (47, 30), 2: (29, 59), 3: (56, 35)}, target=2026):
    """The plan is quite simple, but implementing this was not as simple:

    1. Figure out the position of each light in the square.
    2. Flip/rotate the grid of lights so it matches the anchors.
    3. Translate the grid so it overlaps the anchors.

    We can reuse the BFS we implemented for solution 1. Running it from two
    adjacent corners gives two distances per light, which we can use to
    calculate each light's position.

    Once we have all positions we can find out how we need to rotate/flip and
    translate the grid by comparing the lights' positions to the three anchors.
    We do this by:

    1. Computing the vectors "light 1 -> light 2" and "light 1 -> light 3", both
       in the grid and between the anchors.
    2. Trying the eight possible rotations/flips until both grid vectors match
       the anchor vectors.
    3. Applying that transformation to the target's offset from light 1, and
       adding the result to anchor 1.
    """

    graph = parse(input)

    corners = [n for n, nbrs in graph.items() if len(nbrs) == 2]
    a = corners[0]
    dist_a = bfs(graph, a)

    side = min(dist_a[c] for c in corners[1:])
    b = next(c for c in corners[1:] if dist_a[c] == side)
    dist_b = bfs(graph, b)

    pos = {}
    for light in graph:
        dA = dist_a[light]
        dB = dist_b[light]
        row = (dA + dB - side) // 2
        col = (dA - dB + side) // 2
        pos[light] = (col, row)

    def vec(p, q):
        return (q[0] - p[0], q[1] - p[1])

    v2, v3 = vec(pos[1], pos[2]), vec(pos[1], pos[3])
    w2, w3 = vec(anchors[1], anchors[2]), vec(anchors[1], anchors[3])
    vt = vec(pos[1], pos[target])

    for o2, o3, (dx, dy) in zip(orientations(v2), orientations(v3), orientations(vt)):
        if o2 == w2 and o3 == w3:
            return (anchors[1][0] + dx, anchors[1][1] + dy)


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
