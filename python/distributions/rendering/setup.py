"""Expose exactly the owned Rendering package in wheels and editable builds."""

from os.path import relpath
from pathlib import Path

from setuptools import find_namespace_packages, setup

from _build_backend import NAMESPACE, source_directory

recipe: Path = Path(__file__).resolve().parent
source: Path = source_directory(recipe=recipe)
setup(
    package_dir={NAMESPACE: relpath(path=source, start=recipe)},
    packages=find_namespace_packages(
        where=str(source.parent.parent),
        include=(NAMESPACE, f"{NAMESPACE}.*"),
        exclude=(f"{NAMESPACE}.__pycache__", f"{NAMESPACE}.*.__pycache__"),
    ),
)
