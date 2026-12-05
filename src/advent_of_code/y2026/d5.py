"""Solution module for Day 5, 2026"""

import copy
from itertools import product
import time

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """[9] [*9] [/2] [1->9] [oct] [bksp]"""
    expected_answer = 4268
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """[9] [*9] [/2] [1->9] [oct] [bksp]"""
    expected_answer = 35332647
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def append(display, instr):
    return display + instr.strip("[]")


def multiply(display, instr):
    return str(int(display) * int(instr.strip("[]*")))


def divide(display, instr):
    return str(int(display) // int(instr.strip("[]/")))


def replace(display, instr):
    a, b = instr.strip("[]").split("->")
    return display.replace(a, b)


def octal(display):
    return format(int(display), "o")


def backspace(display):
    return display[:-1] or "0"


def action(display, instr, max_digits=None):

    if "bksp" in instr:
        new_display = backspace(display)
    elif "oct" in instr:
        new_display = octal(display)
    elif "->" in instr:
        new_display = replace(display, instr)
    elif "/" in instr:
        new_display = divide(display, instr)
    elif "*" in instr:
        new_display = multiply(display, instr)
    else:
        new_display = append(display, instr)

    # Handle leading zeroes
    new_display = str(int(new_display))

    # Handle 4 digit displays (if necessary)
    if max_digits and len(new_display) > max_digits:
        return display
    return new_display


def apply_seq(sequence):
    display = "0"
    for instr in sequence:
        display = action(display, instr)
    return display


def solution_1(input):
    buttons = input.split()

    numbers = set()

    for n in range(4):
        for seq in product(buttons, repeat=n):
            numbers.add(apply_seq(seq))

    return sum(int(n) for n in numbers)


def solution_2(input):
    buttons = input.split()

    numbers = {"0"}
    frontier = {"0"}

    while frontier:
        new_frontier = set()
        for display in frontier:
            for instr in buttons:
                res = action(display, instr, max_digits=4)
                if res not in numbers:
                    numbers.add(res)
                    new_frontier.add(res)
        frontier = new_frontier

    return sum(int(n) for n in numbers)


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
