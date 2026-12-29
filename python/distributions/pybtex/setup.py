"""Setuptools entry point for the recipe or its staged archive."""

from __future__ import annotations

from pathlib import Path

from _build_backend import BuildBackend

if __name__ == "__main__":
    BuildBackend(recipe=Path(__file__).resolve().parent).configure_setup()
