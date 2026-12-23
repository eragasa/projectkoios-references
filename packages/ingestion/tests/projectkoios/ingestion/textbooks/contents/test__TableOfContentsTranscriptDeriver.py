"""Tests for textbook table-of-contents transcript derivation."""

from dataclasses import replace
from typing import cast

import pytest
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.inline_math import InlineMath
from projectkoios.docs.semantic.math_notation import MathNotation
from projectkoios.docs.semantic.source_reference import SourceReference
from projectkoios.docs.semantic.text import Text
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.ingestion.textbooks.contents.derivation import (
    TableOfContentsTranscriptDerivationError,
    TableOfContentsTranscriptDeriver,
)


def _transcript(*values: str) -> SemanticTranscript:
    references = tuple(
        SourceReference(source_identity="source:test", span_id=f"span:{index}")
        for index, _ in enumerate(values)
    )
    paragraphs = tuple(
        Paragraph(
            content=(Text(value=value),),
            source_references=(reference,),
        )
        for value, reference in zip(values, references, strict=True)
    )
    return SemanticTranscript(
        id="document:test",
        title="Test textbook",
        sections=(
            DocumentSection(
                id="section:test",
                title="Page stream",
                content=paragraphs,
            ),
        ),
        source_identity="source:test",
        transcript_identity="transcript:test",
        provenance=references,
        source_span_ids=tuple(reference.span_id for reference in references),
        complete=False,
        limitations=("Synthetic incomplete transcript.",),
    )


def _derive(
    transcript: SemanticTranscript,
    *,
    reviewed_title_corrections: dict[str, str] | None = None,
) -> SemanticTranscript:
    return TableOfContentsTranscriptDeriver(
        transcript=transcript,
        reviewed_title_corrections=reviewed_title_corrections or {},
    ).derive()


def test__table_of_contents_transcript_deriver__derives_nested_toc() -> None:
    source = _transcript(
        "Preface",
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section\n†1.2 Second section",
        "*Chapter 2 OPTIONAL TOPIC",
        "2.1\n2.2",
        "One title\nA title ending with and\ncontinuation",
        "UNIT II APPLICATIONS",
        "Chapter 3 THIRD TOPIC",
        "3.1 Final section",
        "Appendix A DATA",
        "Index",
    )

    result = _derive(
        transcript=source,
        reviewed_title_corrections={
            "FIRST TOPIC": "FIRST TOPIC REVIEWED",
        },
    )

    assert result.complete is False
    assert result.source_identity == source.source_identity
    assert result.transcript_identity.startswith(
        "textbook-table-of-contents-derived-semantic-transcript:sha256:"
    )
    assert result.id.startswith(
        "textbook-table-of-contents-derived-"
        "semantic-transcript-document:sha256:"
    )
    assert result.title == (
        "Test textbook — table-of-contents-derived semantic transcript"
    )
    assert tuple(section.title for section in result.sections) == (
        "Unit I FOUNDATIONS",
        "Unit II APPLICATIONS",
        "Supplemental material",
    )
    first_unit = result.sections[0]
    assert tuple(section.title for section in first_unit.content) == (
        "Chapter 1 FIRST TOPIC REVIEWED",
        "*Chapter 2 OPTIONAL TOPIC",
    )
    first_chapter = first_unit.content[0]
    assert type(first_chapter) is DocumentSection
    assert tuple(section.title for section in first_chapter.content) == (
        "1.1 First section",
        "†1.2 Second section",
    )
    second_chapter = first_unit.content[1]
    assert type(second_chapter) is DocumentSection
    assert tuple(section.title for section in second_chapter.content) == (
        "2.1 One title",
        "2.2 A title ending with and continuation",
    )
    assert any("rights clearance" in value for value in result.limitations)
    assert any("publication authority" in value for value in result.limitations)
    assert any(
        "structural acceptance" in value for value in result.limitations
    )
    assert all(
        section.id.startswith(
            "textbook-table-of-contents-derived-"
            "semantic-transcript-section:sha256:"
        )
        for unit in result.sections
        for section in (
            unit,
            *(item for item in unit.content if type(item) is DocumentSection),
        )
    )
    assert SemanticTranscript.from_json(result.to_json()) == result


def test__toc_transcript_deriver__binds_source_transcript() -> None:
    source = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index",
    )
    changed_source = replace(
        source,
        transcript_identity="transcript:changed",
    )

    first = _derive(transcript=source)
    replay = _derive(transcript=source)
    changed = _derive(transcript=changed_source)
    corrected = _derive(
        transcript=source,
        reviewed_title_corrections={"FIRST TOPIC": "Reviewed first topic"},
    )

    assert replay == first
    assert replay.to_json() == first.to_json()
    assert changed.transcript_identity != first.transcript_identity
    assert corrected.transcript_identity != first.transcript_identity


def test__table_of_contents_transcript_deriver__fails_closed() -> None:
    source = _transcript("No contents here")

    with pytest.raises(TypeError, match="SemanticTranscript"):
        TableOfContentsTranscriptDeriver(
            transcript=cast(SemanticTranscript, object()),
        )
    with pytest.raises(ValueError, match="nonempty text"):
        TableOfContentsTranscriptDeriver(
            transcript=source,
            reviewed_title_corrections={"": "correction"},
        )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="table-of-contents",
    ):
        _derive(transcript=source)
    valid = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index",
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="match exactly one observed title",
    ):
        _derive(
            transcript=valid,
            reviewed_title_corrections={"missing": "correction"},
        )


def test__structure_deriver__requires_toc_terminator_and_bound() -> None:
    missing_terminator = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
    )

    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="no supported closing boundary",
    ):
        _derive(
            transcript=missing_terminator,
        )

    multiline_terminator = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index\n123",
    )
    multiline_result = _derive(transcript=multiline_terminator)
    multiline_chapter = multiline_result.sections[0].content[0]
    assert type(multiline_chapter) is DocumentSection
    assert tuple(item.title for item in multiline_chapter.content) == (
        "1.1 First section",
    )

    invalid_multiline_terminator = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index\n123\nnot a page locator",
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="followed by at most one numeric page locator",
    ):
        _derive(transcript=invalid_multiline_terminator)

    multiple_locator_terminator = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index\n123\n456",
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="followed by at most one numeric page locator",
    ):
        _derive(transcript=multiple_locator_terminator)

    misplaced_terminator = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section\nIndex",
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="must be an Index segment",
    ):
        _derive(transcript=misplaced_terminator)

    oversized = _transcript(
        "CONTENTS",
        *(f"filler {index}" for index in range(2047)),
        "Index",
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="exceeds its bounded inventory",
    ):
        _derive(
            transcript=oversized,
        )


@pytest.mark.parametrize(
    ("values", "message"),
    (
        (
            (
                "CONTENTS",
                "UNIT I FOUNDATIONS",
                "Chapter 1 FIRST TOPIC",
                "1.1 Same section\n1.1 Same section",
                "Index",
            ),
            "section 1.1 is duplicated",
        ),
        (
            (
                "CONTENTS",
                "UNIT I FOUNDATIONS",
                "Chapter 1 FIRST TOPIC",
                "2.1 Wrong chapter",
                "Index",
            ),
            "differs from chapter 1",
        ),
        (
            (
                "CONTENTS",
                "UNIT I EMPTY",
                "UNIT II FOUNDATIONS",
                "Chapter 1 FIRST TOPIC",
                "1.1 First section",
                "Index",
            ),
            "unit I has no chapters",
        ),
        (
            (
                "CONTENTS",
                "UNIT I FOUNDATIONS",
                "Chapter 1 FIRST TOPIC",
                "1.1 First section",
                "UNIT I MORE",
                "Chapter 2 SECOND TOPIC",
                "2.1 Second section",
                "Index",
            ),
            "unit I is duplicated",
        ),
        (
            (
                "CONTENTS",
                "UNIT I FOUNDATIONS",
                "Chapter 1 FIRST TOPIC",
                "1.1 First section",
                "UNIT II MORE",
                "Chapter 1 FIRST TOPIC AGAIN",
                "1.2 Second section",
                "Index",
            ),
            "chapter 1 is duplicated",
        ),
        (
            (
                "CONTENTS",
                "UNIT I FOUNDATIONS",
                "Chapter 1 FIRST TOPIC",
                "1.1 First section",
                "Appendix A DATA",
                "Appendix A MORE DATA",
                "Index",
            ),
            "appendix A is duplicated",
        ),
    ),
)
def test__table_of_contents_transcript_deriver__rejects_malformed_hierarchy(
    values: tuple[str, ...],
    message: str,
) -> None:
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match=message,
    ):
        _derive(
            transcript=_transcript(*values),
        )


def test__table_of_contents_transcript_deriver__requires_exact_node_provenance(
) -> None:
    source = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index",
    )
    content = list(source.sections[0].content)
    unit = content[1]
    assert type(unit) is Paragraph
    content[1] = replace(unit, source_references=())
    missing = replace(
        source,
        sections=(replace(source.sections[0], content=tuple(content)),),
    )

    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="unit I has no source-span evidence",
    ):
        _derive(
            transcript=missing,
        )

    content[1] = replace(
        unit,
        source_references=(
            SourceReference(
                source_identity=source.source_identity,
                span_id="span:outside",
            ),
        ),
    )
    outside = replace(
        source,
        sections=(replace(source.sections[0], content=tuple(content)),),
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="outside transcript provenance",
    ):
        _derive(
            transcript=outside,
        )


def test__table_of_contents_transcript_deriver__rejects_unsupported_content(
) -> None:
    source = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index",
    )
    content = list(source.sections[0].content)
    content.insert(
        2,
        DocumentSection(id="nested:test", title="Unsupported nested section"),
    )
    unsupported_block = replace(
        source,
        sections=(replace(source.sections[0], content=tuple(content)),),
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="unsupported block",
    ):
        _derive(
            transcript=unsupported_block,
        )

    content = list(source.sections[0].content)
    chapter = content[2]
    assert type(chapter) is Paragraph
    content[2] = replace(
        chapter,
        content=(
            Text(value="Chapter 1 FIRST TOPIC"),
            InlineMath(
                expression="x",
                notation=MathNotation.LATEX,
                math_profile_id="test:math",
            ),
        ),
    )
    unsupported_inline = replace(
        source,
        sections=(replace(source.sections[0], content=tuple(content)),),
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="unsupported inline content",
    ):
        _derive(
            transcript=unsupported_inline,
        )


def test__table_of_contents_transcript_deriver__preserves_slashes_and_markers(
) -> None:
    source = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "Chapter 1 FIRST TOPIC",
        (
            "f1.1 First advanced section\n"
            "t1.2 Second advanced section\n"
            "$1.3 Third advanced section\n"
            "j-1.4 Fourth advanced section\n"
            ":*1.5 Input/Output"
        ),
        "Index",
    )

    result = _derive(
        transcript=source,
    )
    chapter = result.sections[0].content[0]
    assert type(chapter) is DocumentSection
    assert tuple(section.title for section in chapter.content) == (
        "†1.1 First advanced section",
        "†1.2 Second advanced section",
        "†1.3 Third advanced section",
        "†1.4 Fourth advanced section",
        "*1.5 Input/Output",
    )

    for unknown_marker in (
        "Note 1.1 Invented marker",
        "LongMarker 1.1 Invented marker",
    ):
        unknown = _transcript(
            "CONTENTS",
            "UNIT I FOUNDATIONS",
            "Chapter 1 FIRST TOPIC",
            unknown_marker,
            "Index",
        )
        with pytest.raises(
            TableOfContentsTranscriptDerivationError,
            match="unsupported marker prefix",
        ):
            _derive(
                transcript=unknown,
            )

    repeated_chapter_marker = _transcript(
        "CONTENTS",
        "UNIT I FOUNDATIONS",
        "''Chapter 1 FIRST TOPIC",
        "1.1 First section",
        "Index",
    )
    with pytest.raises(
        TableOfContentsTranscriptDerivationError,
        match="unsupported marker prefix",
    ):
        _derive(
            transcript=repeated_chapter_marker,
        )
