"""Solution module for Day 11, 2026"""

import copy
import operator
import re
import time
from functools import partial

from advent_of_code.utils.fetch import fetch


def test_1():
    input = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""
    expected_answer = 3545
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def test_2():
    input = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""
    expected_answer = 40
    actual_answer = solution_2(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op>[<>]) (?P<limit>-?\d+))?"
)

OPS = {"<": operator.lt, ">": operator.gt}


def parse(input):
    """Parse each line into (fn, condition), where condition may be None."""
    program = []
    for line in input.splitlines():
        m = INSTRUCTION.fullmatch(line.strip())
        if m["add"] is not None:
            fn = partial(operator.add, int(m["add"]))
        else:
            fn = partial(operator.sub, int(m["sub"]))
        cond = (OPS[m["op"]], int(m["limit"])) if m["op"] else None
        program.append((fn, cond))
    return program


def execute(program, acc):
    for fn, cond in program:
        if cond is None or cond[0](acc, cond[1]):
            acc = fn(acc)
    return acc


def solution_1(input):
    return execute(parse(input), 2026)


def undo(fn, lo, hi):
    """Undo fn on the whole range [lo, hi]."""
    x = fn.args[0]
    if fn.func is operator.add:
        return lo - x, hi - x
    return x - hi, x - lo


def split(cond, lo, hi):
    """Split [lo, hi] into the parts where cond is true and false."""
    op, limit = cond
    if op is operator.lt:
        return (lo, min(hi, limit - 1)), (max(lo, limit), hi)
    return (max(lo, limit + 1), hi), (lo, min(hi, limit))


def preimages(fn, cond, lo, hi):
    """Ranges of accumulator values that this instruction could turn into [lo, hi]."""
    if cond is None:
        return [undo(fn, lo, hi)]

    _, skipped = split(cond, lo, hi)
    ran, _ = split(cond, *undo(fn, lo, hi))
    return [r for r in (skipped, ran) if r[0] <= r[1]]


def merge(ranges):
    """Join ranges that touch, so the list stays short."""
    merged = []
    for lo, hi in sorted(ranges):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def solution_2(input):
    # Run the program backwards from 2026. Each instruction can map up to two
    # earlier values onto one later value, so the set of earlier values roughly
    # doubles per step and cannot be held as single values.
    # The values do form long consecutive runs, though, so we store them as
    # (lo, hi) ranges and merge touching ones after every step.
    ranges = [(2026, 2026)]
    for fn, cond in reversed(parse(input)):
        ranges = merge(r for lo, hi in ranges for r in preimages(fn, cond, lo, hi))
    return sum(hi - lo + 1 for lo, hi in ranges)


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
