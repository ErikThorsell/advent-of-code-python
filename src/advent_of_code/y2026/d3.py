"""Solution module for Day 3, 2026"""

import copy
import time
from sys import maxsize

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """#####
#####
#####
#####
#####"""
    expected_answer = 30
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """#######
#######
#######
#######
#######
#######
#######"""
    expected_answer = 196
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def parse(input):
    trees = set()

    for y, row in enumerate(input.split("\n")):
        for x, col in enumerate(row):
            if col == "#":
                trees.add((x, y))

    return trees


def solution_1(input):
    d = len(input.split("\n"))
    trees = parse(input)

    squares = 0
    for tree in trees:
        x, y = tree[0], tree[1]

        for i in range(1, d):
            if (x, y + i) in trees and (x + i, y) in trees and (x + i, y + i) in trees:
                squares += 1

    return squares


def solution_2(input):
    d = len(input.split("\n"))
    trees = parse(input)

    squares = 0
    for tree in trees:
        x, y = tree[0], tree[1]

        # Starting both loops at 0 double counts grid-aligned squares (the ones we try
        # to find in part 1), since (d, 0) and (0, d) are 90° rotations of each other,
        # and it counts every tree as a square via (0, 0).
        # Starting dx at 1 drops one boundary axis of the quadrant, so exactly one of
        # each square's four side vectors is accepted.
        for dx in range(1, d):
            for dy in range(0, d):
                if (
                    (x + dx, y + dy) in trees
                    and (x + dx - dy, y + dy + dx) in trees
                    and (x - dy, y + dx) in trees
                ):
                    squares += 1

    return squares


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
