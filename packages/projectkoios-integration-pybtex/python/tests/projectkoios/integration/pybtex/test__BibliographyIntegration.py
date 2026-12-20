"""Conformance tests for the bounded Pybtex integration."""

from __future__ import annotations

from pathlib import Path

import pytest

from projectkoios.integration.pybtex.errors import (
    BibliographyReadError,
    BibtexParseError,
)
from projectkoios.integration.pybtex.parser import PybtexParser
from projectkoios.integration.pybtex.reader import PybtexReader
from projectkoios.integration.pybtex.renderer import PybtexRenderer
from projectkoios.integration.pybtex.writer import PybtexWriter

_SOURCE = """@article{Higham1950,
  author = {Higham, Nicholas J.},
  title = {A Matrix Result},
  year = {1950},
  doi = {10.1000/example}
}
"""


def test__parser__returns_immutable_vendor_neutral_records() -> None:
    bibliography = PybtexParser().parse(_SOURCE)

    assert tuple(bibliography) == ("Higham1950",)
    entry = bibliography["Higham1950"]
    assert entry.entry_type == "article"
    assert entry.fields_by_name()["title"] == "A Matrix Result"
    assert entry.persons_by_role()["author"] == ("Higham, Nicholas J.",)


def test__renderer__round_trips_semantic_bibliography() -> None:
    parser = PybtexParser()
    bibliography = parser.parse(_SOURCE)

    rendered = PybtexRenderer().render(bibliography)

    assert parser.parse(rendered) == bibliography


def test__reader_and_writer__compose_pure_boundaries(
    tmp_path: Path,
) -> None:
    source = tmp_path / "source.bib"
    destination = tmp_path / "destination.bib"
    source.write_text(_SOURCE, encoding="utf-8")

    bibliography = PybtexReader().read(source)
    PybtexWriter().write(bibliography, destination)

    assert PybtexReader().read(destination) == bibliography


def test__parser__rejects_invalid_source() -> None:
    with pytest.raises(BibtexParseError):
        PybtexParser().parse("@article{")


def test__reader__rejects_symlink(tmp_path: Path) -> None:
    source = tmp_path / "source.bib"
    link = tmp_path / "link.bib"
    source.write_text(_SOURCE, encoding="utf-8")
    link.symlink_to(source)

    with pytest.raises(BibliographyReadError, match="non-symlink"):
        PybtexReader().read(link)
