"""Stage self-contained Rendering sdists; delegate to Setuptools otherwise."""

from collections.abc import Mapping
from contextlib import chdir
from pathlib import Path
from shutil import copy2, copytree
from tempfile import TemporaryDirectory

from setuptools import build_meta

build_wheel = build_meta.build_wheel
build_editable = build_meta.build_editable
get_requires_for_build_wheel = build_meta.get_requires_for_build_wheel
get_requires_for_build_editable = build_meta.get_requires_for_build_editable
get_requires_for_build_sdist = build_meta.get_requires_for_build_sdist
prepare_metadata_for_build_wheel = build_meta.prepare_metadata_for_build_wheel
prepare_metadata_for_build_editable = (
    build_meta.prepare_metadata_for_build_editable
)

NAMESPACE = "projectkoios.rendering"
_SOURCE = Path("src/python/projectkoios/rendering")
_RECIPE = Path("python/distributions/rendering")
_BUILD_FILES = (
    "pyproject.toml",
    "README.md",
    "LICENSE",
    "setup.py",
    "MANIFEST.in",
    "_build_backend.py",
)


def source_directory(*, recipe: Path) -> Path:
    """Select the unpacked archive source or the exact workspace source."""
    archive_source = recipe / _SOURCE
    source = archive_source
    if recipe.parts[-len(_RECIPE.parts) :] == _RECIPE.parts:
        workspace = recipe.parents[len(_RECIPE.parts) - 1]
        if (workspace / "uv.lock").is_file():
            if archive_source.exists() or archive_source.is_symlink():
                raise ValueError("Rendering recipe must not shadow its source")
            source = workspace / _SOURCE
    if not source.is_dir() or source.resolve(strict=True) != source:
        raise FileNotFoundError("Invalid Rendering source directory")
    return source


def _exclude_generated(directory: str, names: list[str]) -> set[str]:
    """Exclude bytecode and refuse to copy non-regular source entries."""
    ignored: set[str] = set()
    for name in names:
        child = Path(directory) / name
        if name == "__pycache__" or child.suffix in (".pyc", ".pyo"):
            ignored.add(name)
        elif child.is_symlink() or not (child.is_file() or child.is_dir()):
            raise ValueError("Rendering source contains a non-regular entry")
    return ignored


def build_sdist(
    sdist_directory: str,
    config_settings: Mapping[str, str | list[str]] | None = None,
) -> str:
    """Archive only build inputs and owned source, without modifying either."""
    recipe = Path(__file__).resolve().parent
    destination = str(Path(sdist_directory).resolve())
    source = source_directory(recipe=recipe)
    if source == recipe / _SOURCE:
        return build_meta.build_sdist(destination, config_settings)

    with TemporaryDirectory(prefix="koios-rendering-sdist-") as directory:
        stage = Path(directory)
        for name in _BUILD_FILES:
            copy2(src=recipe / name, dst=stage / name)
        copytree(src=source, dst=stage / _SOURCE, ignore=_exclude_generated)
        with chdir(stage):
            return build_meta.build_sdist(destination, config_settings)
