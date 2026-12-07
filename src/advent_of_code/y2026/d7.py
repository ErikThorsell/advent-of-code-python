"""Solution module for Day 7, 2026"""

import copy
import functools
import time
from sys import maxsize

from advent_of_code.utils.fetch import fetch

import numpy as np


def test_1():
    input = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
    expected_answer = (10185, 13797)
    actual_answer = solution_1(input)
    assert expected_answer == actual_answer, (
        f"Expected: {expected_answer}, got {actual_answer}"
    )


def parse(input):

    instructions = {}
    for instruction in input.splitlines():
        if "is at" in instruction:
            loc = instruction.split()[0]
            cor = (
                int(instruction.split()[3].split(",")[0]),
                int(instruction.split()[3].split(",")[1]),
            )
            instructions[loc] = ("pos", None, cor)

        elif "from" in instruction:
            loc = instruction.split()[0]
            cor = (
                int(instruction.split()[2].split(",")[0]),
                int(instruction.split()[2].split(",")[1]),
            )
            off = instruction.split()[-1]
            instructions[loc] = ("offset", off, cor)

        elif "between" in instruction:
            loc = instruction.split()[0]
            bet = (instruction.split()[3], instruction.split()[5])
            instructions[loc] = ("between", bet, None)

        else:
            raise

    return instructions


def locate(name, defs):
    kind, ref, vec = defs[name]

    if kind == "pos":
        x, y = vec
        return (x, y)

    if kind == "offset":
        x, y = locate(ref, defs)
        dx, dy = vec
        return (x + dx, y + dy)

    if kind == "between":
        a, b = ref
        ax, ay = locate(a, defs)
        bx, by = locate(b, defs)
        return ((ax + bx) // 2, (ay + by) // 2)


def solution_1(input):
    instructions = parse(input)
    return locate("SHOVEL", instructions)


def parse_2(input):
    instrs = []
    for line in input.splitlines():
        words = line.split()
        name = words[0]
        if "is at" in line:
            loc = line.split()[0]
            cor = (
                int(line.split()[3].split(",")[0]),
                int(line.split()[3].split(",")[1]),
            )
            instrs.append(("pos", name, None, cor))

        elif "from" in line:
            loc = line.split()[0]
            cor = (
                int(line.split()[2].split(",")[0]),
                int(line.split()[2].split(",")[1]),
            )
            off = line.split()[-1]
            instrs.append(("offset", name, off, cor))

        elif "between" in line:
            loc = line.split()[0]
            bet = (line.split()[3], line.split()[5])
            instrs.append(("between", name, bet, None))

        else:
            raise

    return instrs


def solution_2(input):
    instrs = parse_2(input)

    names = set()
    for kind, name, ref, vec in instrs:
        names.add(name)
        if isinstance(ref, str):
            names.add(ref)
        elif ref:
            names.update(ref)
    col = {n: i for i, n in enumerate(sorted(names))}

    A = np.zeros((len(instrs), len(col)))
    bx = np.zeros(len(instrs))
    by = np.zeros(len(instrs))

    for row, (kind, name, ref, vec) in enumerate(instrs):
        if kind == "pos":
            # x_name = c
            A[row, col[name]] = 1
            bx[row], by[row] = vec
        elif kind == "offset":
            # x_name - x_ref = d
            A[row, col[name]] += 1
            A[row, col[ref]] -= 1
            bx[row], by[row] = vec
        elif kind == "between":
            # 2*x_name - x_a - x_b = 0
            a, b = ref
            A[row, col[name]] += 2
            A[row, col[a]] -= 1
            A[row, col[b]] -= 1

    x = np.linalg.lstsq(A, bx)[0]
    y = np.linalg.lstsq(A, by)[0]
    i = col["X"]
    return (round(x[i]), round(y[i]))


def run(year: int, day: int):
    print(f"\n🌟 Fetching input for {year}/{day} 🌟")

    input = fetch(year, day)

    test_1()
    print("Test 1 was successful!")
    tic = time.perf_counter()
    s1 = solution_1(copy.deepcopy(input))
    toc = time.perf_counter()
    print(f"Solution for problem 1: {s1}, acquired in: {toc - tic:0.4f} seconds")

    tic = time.perf_counter()
    s2 = solution_2(copy.deepcopy(input))
    toc = time.perf_counter()
    print(f"Solution for problem 2: {s2}, acquired in: {toc - tic:0.4f} seconds")
