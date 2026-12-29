"""Expose standard Setuptools hooks and the owned-source sdist hook.

The self-contained archive carries the same bridge as the checkout, so the
shim does not add the workspace to Python's import path.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path
from runpy import run_path
from typing import TYPE_CHECKING, cast

# These untyped third-party hooks are the standard Setuptools PEP 517/660 API.
from setuptools.build_meta import (  # type: ignore[import-untyped]
    build_editable as build_editable,
)
from setuptools.build_meta import (
    build_wheel as build_wheel,
)
from setuptools.build_meta import (
    get_requires_for_build_editable as get_requires_for_build_editable,
)
from setuptools.build_meta import (
    get_requires_for_build_sdist as get_requires_for_build_sdist,
)
from setuptools.build_meta import (
    get_requires_for_build_wheel as get_requires_for_build_wheel,
)
from setuptools.build_meta import (
    prepare_metadata_for_build_editable as prepare_metadata_for_build_editable,
)
from setuptools.build_meta import (
    prepare_metadata_for_build_wheel as prepare_metadata_for_build_wheel,
)

if TYPE_CHECKING:
    from _owned_namespace_build import OwnedNamespaceBackend

_RECIPE: Path = Path(__file__).resolve().parent
_WORKSPACE_LAYOUT: bool = (
    _RECIPE.parent.parts[-2:] == ("python", "distributions")
    and (_RECIPE.parents[2] / "uv.lock").is_file()
)
_HELPER: Path = (
    _RECIPE.parent if _WORKSPACE_LAYOUT else _RECIPE
) / "_owned_namespace_build.py"
if not _HELPER.is_file() or _HELPER.is_symlink():
    raise FileNotFoundError("Expected a regular owned-namespace build bridge")

# This is the repository-owned bridge (or its exact bundled copy), not an
# extensible plugin interface or a configurable module import.
_EXPORT: object = run_path(path_name=str(_HELPER))["OwnedNamespaceBackend"]
if not isinstance(_EXPORT, type):
    raise TypeError("The build bridge must expose its backend class")
BuildBackend: type[OwnedNamespaceBackend] = cast(
    "type[OwnedNamespaceBackend]", _EXPORT
)
build_sdist: Callable[[str, Mapping[str, str | list[str]] | None], str] = (
    BuildBackend(recipe=_RECIPE).build_sdist
)
