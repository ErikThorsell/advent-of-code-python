"""Solution module for Day 2, 2026"""

from collections import Counter
import copy
import time

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """obbvb"""
    expected_answer = 16
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """rybryb"""
    expected_answer = 32
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


PATTERN = "roygbv"


def solution_1(input):
    dist = 0
    cp = 0

    for instr in input:
        i = 1
        while PATTERN[(cp + i) % len(PATTERN)] != instr:
            i += 1
        dist += i
        cp = dist % len(PATTERN)

    return dist


def solution_2(input):
    pos = PATTERN[0]
    best_to_worst = PATTERN[0] + PATTERN[:0:-1]
    occs = Counter(input)

    dist = 0

    for colour in best_to_worst:
        if colour not in occs:
            continue
        dist += (PATTERN.index(colour) - PATTERN.index(pos) - 1) % len(PATTERN) + 1
        dist += 6 * (occs[colour] - 1)
        pos = colour

    return dist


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
