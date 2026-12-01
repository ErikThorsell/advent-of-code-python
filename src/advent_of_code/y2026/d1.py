"""Solution module for Day 1, 2026"""

import copy
import time

from collections import Counter

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""
    expected_answer = 186276
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""
    expected_answer = 193050
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def parse(input): ...


def solution_1(input):
    most_common = Counter(input.split("\n")).most_common(3)
    p = 1
    for k, v in most_common:
        p *= int(k)
    return p


def solution_2(input):
    least_common = Counter(input.split("\n")).most_common()[: -3 - 1 : -1]
    p = 1
    for k, v in least_common:
        p *= int(k)
    return p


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
