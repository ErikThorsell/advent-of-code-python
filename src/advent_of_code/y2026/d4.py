"""Solution module for Day 4, 2026"""

import copy
import time
from sys import maxsize

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""
    expected_answer = 16
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""
    expected_answer = 16
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def solution_1(input):

    total = 0

    for barcode in input.split("\n"):
        for p in range(1, len(barcode) + 1):
            if all(len(set(barcode[r::p]) - {"?"}) <= 1 for r in range(p)):
                total += p
                break

    return total


def solution_2(input):

    barcode = ""

    for partial in input.split("\n"):
        barcode += partial

    for p in range(1, len(barcode) + 1):
        if all(len(set(barcode[r::p]) - {"?"}) <= 1 for r in range(p)):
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
