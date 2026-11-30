# Advent of Code -- Python

Python and [uv][uv] are managed with [mise][mise], and dependencies with uv.

## Setup

```
$> mise install   # installs Python and uv, creates .venv and activates it in your shell
$> uv sync        # installs the project and its dependencies into .venv
```

## Development

```
$> advent_of_code --year $year --day $day   # or: uv run advent_of_code ...
```

The above will create a solution file, `src/advent_of_code/y${year}/d${day}.py`, with
`test_1`/`test_2` functions for the puzzle examples.
Write your solution in the solution file and re-run the `advent_of_code ...` command to run
your solution.
Run the example tests with `uv run pytest` (e.g. `uv run pytest src/advent_of_code/y2025`),
and lint/type-check with `./qa.sh`.

## Previous years

- I did [2020 in Golang](https://github.com/ErikThorsell/advent-of-code-go)
- I have done the first days of 2019 in the Golang repository and in this, but I really do not
  like the Intcode missions so I cannot motivate myself to continue past day 5...
- I have solved most of 2018, but not stored the code. I might redo the missions and store them here.


<!-- REFERENCES -->
[mise]: https://mise.jdx.dev/
[uv]: https://docs.astral.sh/uv/
