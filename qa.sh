#!/bin/bash -xe
uv run black --target-version py315 src/
uv run flake8 --max-line-length=120 src/
uv run mypy src/
