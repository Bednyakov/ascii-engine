.PHONY: install run lint format

install:
	uv sync --locked --group dev

run:
	uv run --locked python 01-newyear-tree/render.py

lint:
	uv run --locked ruff check .

format:
	uv run --locked ruff format .
