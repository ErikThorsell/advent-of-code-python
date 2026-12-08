"""Solution module for Day 8, 2026"""

import copy
from math import isqrt
import time
from sys import maxsize

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """Seed: abcde
Password start: 60
Password length: 8"""
    expected_answer = "dceacbed"
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """Seed: abcde
Password start: 60
Password length: 8"""
    expected_answer = "edebcaac"
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def solution_1(input):

    seed = input.splitlines()[0].split()[-1]
    start = int(input.splitlines()[1].split()[-1])
    length = int(input.splitlines()[2].split()[-1])

    raw_string = seed
    step = 0
    while len(raw_string) < (start + length):
        chunk = raw_string[step : (2 * step + 1)]
        raw_string = raw_string + chunk[::-1]
        step += 1

    return raw_string[start - 1 : start + length - 1]


def char_at(seed, p):
    L = len(seed)
    # p >= L means we are looking at the generated part
    while p >= L:
        # Find the step n whose block contains p: The largest n with S_n <= p.
        # Solve the inequality for n:
        #   L + (n-1)n/2 <= p
        #   n² - n - 2(p-L) <= 0
        #   n <= (1 + sqrt(1 + 8(p-L))) / 2
        n = (1 + isqrt(1 + 8 * (p - L))) // 2
        # o is the offset of p inside its block, from 0 to n-1.
        o = p - (L + (n - 1) * n // 2)
        # This is the jump backwards. The block holds s[n-1 .. 2n-2] in reverse order, so:
        #   offset 0 holds s[2n-2]
        #   offset o holds s[2n-2-o]
        p = 2 * n - 2 - o
    return seed[p]


def solution_2(input):
    seed = input.splitlines()[0].split()[-1]
    start = int(input.splitlines()[1].split()[-1]) + 100000000000000
    length = int(input.splitlines()[2].split()[-1])

    # The puzzle's start counts from 1, so start - 1 turns it into a 0-based index.
    # The function then looks up each of the length letters on its own.
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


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
